#!/usr/bin/env python3
"""G2-STEP roll/pitch acceleration-step scorer, second (independent) key.

Written from the spec only (indi_flight/GATES.md, "Owner amendment Q55").

Signal  : simulator ground-truth horizontal acceleration (vehicle_local_position_groundtruth ax, ay, NED),
          projected on the unit vector of the horizontal acceleration setpoint (trajectory_setpoint
          acceleration[0..1]) during the hold.
Setpoint: edge = first logged trajectory_setpoint sample whose horizontal acceleration magnitude is >= 50 % of
          the plateau; hold end = first later sample below 50 % (release). a_sp = median magnitude in the hold.
Filter  : uniform 1 kHz resample (linear) of [edge - 3 s, hold end] (cut before filtering), zero-phase (forward-backward) 2nd-order Butterworth, 10 Hz.
Scoring : window = [edge, hold end]
          overshoot % = (max - a_sp) / a_sp * 100           (<= 5)
          settle ms   = time from the edge after which the signal stays in a_sp +- 2 % until the hold end
                        (never inside at the end: no settle time, FAIL)           (<= 450)
          steady gap % = |mean over the last 0.5 s of the hold - a_sp| / a_sp * 100 (reported; a gap above the
                        2 % band cannot settle, so it fails through the settle test; limit used here: 2 %)
          Filtered values decide the verdict; unfiltered values are reported alongside.
Usage   : g2_step_rp_accel_key2.py flight.ulg [flight2.ulg ...] [--guard-ms N]
          g2_step_rp_accel_key2.py --selftest
numpy and pyulog only (no scipy on the host): the Butterworth section and the filtfilt are implemented here.
"""
import math
import sys

import numpy as np

FS = 1000.0          # uniform resample rate, Hz
FC = 10.0            # low-pass corner, Hz
OS_LIM = 5.0         # %
SETTLE_LIM = 450.0   # ms
BAND = 2.0           # % of a_sp
GAP_LIM = 2.0        # % (the settle band)
GAP_WIN = 0.5        # s


# ---------------------------------------------------------------- filter
def butter2_lowpass(fc, fs):
    """2nd-order Butterworth low-pass via the bilinear transform (frequency prewarped). Returns b, a (a[0] = 1)."""
    k = math.tan(math.pi * fc / fs)
    q = math.sqrt(2.0)
    n = 1.0 / (1.0 + q * k + k * k)
    b = np.array([k * k * n, 2 * k * k * n, k * k * n])
    a = np.array([1.0, 2 * (k * k - 1) * n, (1.0 - q * k + k * k) * n])
    return b, a


def _lfilter(b, a, x, zi):
    """Direct form II transposed, a[0] = 1; zi scaled by x[0] by the caller."""
    z1, z2 = zi
    y = np.empty_like(x)
    b0, b1, b2 = b
    a1, a2 = a[1], a[2]
    for i, xi in enumerate(x):
        yi = b0 * xi + z1
        z1 = b1 * xi - a1 * yi + z2
        z2 = b2 * xi - a2 * yi
        y[i] = yi
    return y


def _zi(b, a):
    """Steady-state initial condition for a unit step (same construction as scipy.signal.lfilter_zi)."""
    # solve (I - A) zi = B - a[1:] b0 with A = [[-a1, 1], [-a2, 0]]
    A = np.array([[-a[1], 1.0], [-a[2], 0.0]])
    B = np.array([b[1] - a[1] * b[0], b[2] - a[2] * b[0]])
    return np.linalg.solve(np.eye(2) - A, B)


def filtfilt(x, fc=FC, fs=FS):
    """Zero-phase forward-backward filter with odd-symmetric edge padding and steady-state initial conditions."""
    b, a = butter2_lowpass(fc, fs)
    zi = _zi(b, a)
    pad = min(3 * int(fs / fc), len(x) - 1)
    ext = np.concatenate([2 * x[0] - x[pad:0:-1], x, 2 * x[-1] - x[-2:-pad - 2:-1]])
    y = _lfilter(b, a, ext, zi * ext[0])
    y = _lfilter(b, a, y[::-1], zi * y[-1])[::-1]
    return y[pad:len(y) - pad]


# ---------------------------------------------------------------- scoring
def find_hold(t_sp, spx, spy):
    """Edge and release from the logged setpoint. Returns (i_edge, i_end, a_sp, unit direction)."""
    mag = np.hypot(np.nan_to_num(spx), np.nan_to_num(spy))
    peak = np.max(mag)
    if peak <= 0:
        raise ValueError("no horizontal acceleration setpoint in the log")
    hi = mag >= 0.5 * peak
    i_edge = int(np.argmax(hi))
    plateau = float(np.median(mag[hi]))
    after = np.where(mag[i_edge:] < 0.5 * plateau)[0]
    i_end = i_edge + int(after[0]) if len(after) else len(mag) - 1
    sl = slice(i_edge, i_end)
    a_sp = float(np.median(mag[sl]))
    d = np.array([np.mean(np.nan_to_num(spx)[sl]), np.mean(np.nan_to_num(spy)[sl])])
    d /= np.hypot(*d)
    return i_edge, i_end, a_sp, d


def metrics(t, y, t_edge, t_end, a_sp):
    """t uniform seconds, y signal along the setpoint direction. Returns dict."""
    m = (t >= t_edge) & (t <= t_end)
    tt, yy = t[m], y[m]
    os_pct = (np.max(yy) - a_sp) / a_sp * 100.0
    out = np.abs(yy - a_sp) > BAND / 100.0 * a_sp
    if out[-1]:
        settle_ms = float("nan")
    elif not out.any():
        settle_ms = 0.0
    else:
        last_out = int(np.where(out)[0][-1])
        settle_ms = (tt[last_out + 1] - t_edge) * 1e3
    g = tt >= t_end - GAP_WIN
    gap = abs(np.mean(yy[g]) - a_sp) / a_sp * 100.0
    gap_signed = (np.mean(yy[g]) - a_sp) / a_sp * 100.0
    return dict(overshoot=os_pct, settle=settle_ms, gap=gap, gap_signed=gap_signed)


def verdict(mf):
    return (mf["overshoot"] <= OS_LIM and not math.isnan(mf["settle"]) and mf["settle"] <= SETTLE_LIM
            and mf["gap"] <= GAP_LIM)


def score(t_gt, ax, ay, t_sp, spx, spy, guard_ms=0.0):
    i_edge, i_end, a_sp, d = find_hold(t_sp, spx, spy)
    t_edge = float(t_sp[i_edge])
    t_end = float(t_sp[i_end]) - guard_ms * 1e-3
    # Uniform resample over [edge - 3 s, hold end]. The record is cut at the hold end BEFORE filtering: a zero-phase
    # filter looks ahead, so data after the release (brake transient) would leak into the last samples of the hold.
    t0 = max(t_gt[0], t_edge - 3.0)
    t1 = min(t_gt[-1], t_end)
    tu = np.arange(t0, t1 + 0.5 / FS, 1.0 / FS)
    proj = d[0] * np.interp(tu, t_gt, ax) + d[1] * np.interp(tu, t_gt, ay)
    filt = filtfilt(proj)
    mu = metrics(tu, proj, t_edge, t_end, a_sp)
    mf = metrics(tu, filt, t_edge, t_end, a_sp)
    return dict(a_sp=a_sp, direction=d, t_edge=t_edge, t_end=t_end, filt=mf, raw=mu, ok=verdict(mf))


def load(path):
    from pyulog import ULog
    u = ULog(path)
    g = [x for x in u.data_list if x.name == "vehicle_local_position_groundtruth"][0].data
    s = [x for x in u.data_list if x.name == "trajectory_setpoint"][0].data
    return (g["timestamp"] / 1e6, g["ax"].astype(float), g["ay"].astype(float),
            s["timestamp"] / 1e6, s["acceleration[0]"].astype(float), s["acceleration[1]"].astype(float))


def fmt(v, f="%.2f"):
    return "never" if (isinstance(v, float) and math.isnan(v)) else f % v


def run_logs(paths, guard_ms):
    print("%-44s %6s | %8s %8s %8s | %8s %8s %8s | %s" % (
        "log", "a_sp", "os%", "settle", "gap%", "os% raw", "settle r", "gap% raw", "verdict"))
    for p in paths:
        t, ax, ay, ts, sx, sy = load(p)
        r = score(t, ax, ay, ts, sx, sy, guard_ms)
        f, u = r["filt"], r["raw"]
        print("%-44s %6.4f | %8s %8s %8s | %8s %8s %8s | %s   dir=(%.3f,%.3f) edge=%.4f hold=%.0f ms" % (
            p.split("work/")[-1].replace("/flight.ulg", ""), r["a_sp"],
            fmt(f["overshoot"]), fmt(f["settle"], "%.0f"), fmt(f["gap"]),
            fmt(u["overshoot"]), fmt(u["settle"], "%.0f"), fmt(u["gap"]),
            "PASS" if r["ok"] else "FAIL", r["direction"][0], r["direction"][1], r["t_edge"],
            (r["t_end"] - r["t_edge"]) * 1e3))


# ---------------------------------------------------------------- self-test
def _second_order(tt, zeta, wn, gain=1.0):
    """Unit step response of wn^2/(s^2 + 2 zeta wn s + wn^2) (acceleration reaching gain * a_sp)."""
    if zeta < 1.0:
        wd = wn * math.sqrt(1 - zeta ** 2)
        phi = math.acos(zeta)
        y = 1 - np.exp(-zeta * wn * tt) / math.sqrt(1 - zeta ** 2) * np.sin(wd * tt + phi)
    else:  # critically damped
        y = 1 - (1 + wn * tt) * np.exp(-wn * tt)
    return gain * y


def selftest():
    ok = True

    def check(name, cond, info=""):
        nonlocal ok
        ok &= bool(cond)
        print("  %-52s %s %s" % (name, "ok" if cond else "FAILED", info))

    # 1. filter: DC gain 1, forward-backward magnitude at the corner is (1/sqrt2)^2 = 0.5, zero phase, step settles
    tt = np.arange(0, 6, 1 / FS)
    for f, expect in ((0.5, 1.0), (10.0, 0.5), (40.0, 0.0)):
        y = filtfilt(np.sin(2 * math.pi * f * tt))
        mid = slice(2000, 4000)
        amp = np.sqrt(2 * np.mean(y[mid] ** 2))
        ph = np.sum(y[mid] * np.sin(2 * math.pi * f * tt[mid])) / np.sum(np.sin(2 * math.pi * f * tt[mid]) ** 2)
        check("filtfilt gain at %.1f Hz" % f, abs(amp - expect) < 0.03 * max(expect, 0.2),
              "amp %.3f (expect ~%.2f), in-phase gain %.3f" % (amp, expect, ph))
    check("filtfilt keeps DC", abs(filtfilt(np.full(3000, 2.0))[1500] - 2.0) < 1e-9)

    # 2. scoring on synthetic flights, setpoint direction deliberately not along an axis
    dirv = np.array([0.6, -0.8])
    a_sp = 2.6277
    t_gt = np.arange(0, 12, 1 / 800.0)
    t_sp = np.arange(0, 12, 1 / 250.0)
    t_edge, t_rel = 4.0, 5.5
    sp = np.where((t_sp >= t_edge) & (t_sp < t_rel), a_sp, 0.0)
    cases = [
        ("pass (zeta 0.9, wn 40)", dict(zeta=0.9, wn=40.0, gain=1.0), True),
        ("overshoot fail (zeta 0.4, wn 40)", dict(zeta=0.4, wn=40.0, gain=1.0), False),
        ("slow settle fail (zeta 1, wn 8)", dict(zeta=1.0, wn=8.0, gain=1.0), False),
        ("steady gap fail (gain 0.95)", dict(zeta=0.9, wn=40.0, gain=0.95), False),
        ("steady gap fail high (gain 1.04, no overshoot)", dict(zeta=1.0, wn=30.0, gain=1.04), False),
    ]
    for name, par, want in cases:
        env = np.zeros_like(t_gt)
        m = (t_gt >= t_edge) & (t_gt < t_rel)
        env[m] = a_sp * _second_order(t_gt[m] - t_edge, **par)
        # after the release the truth decays (release transient must not enter the score)
        post = t_gt >= t_rel
        env[post] = env[m][-1] * np.exp(-(t_gt[post] - t_rel) * 15.0)
        ax_, ay_ = env * dirv[0], env * dirv[1]
        r = score(t_gt, ax_, ay_, t_sp, sp * dirv[0], sp * dirv[1])
        # analytic values from a dense brute-force on the exact response
        td = np.arange(0, t_rel - t_edge, 1e-4)
        yd = _second_order(td, **par)
        os_an = (yd.max() - 1.0) * 100.0
        out = np.abs(yd - 1.0) > BAND / 100.0
        st_an = float("nan") if out[-1] else (td[np.where(out)[0][-1] + 1] * 1e3 if out.any() else 0.0)
        gap_an = abs(np.mean(yd[td >= td[-1] - GAP_WIN]) - 1.0) * 100.0
        u = r["raw"]
        os_ok = abs(u["overshoot"] - os_an) < 0.05
        st_ok = (math.isnan(st_an) and math.isnan(u["settle"])) or abs(u["settle"] - st_an) < 8.0  # 1 kHz grid + interp
        gap_ok = abs(u["gap"] - gap_an) < 0.05
        check(name + ": unfiltered vs analytic", os_ok and st_ok and gap_ok,
              "os %.2f/%.2f settle %s/%s gap %.2f/%.2f" % (u["overshoot"], os_an, fmt(u["settle"], "%.0f"),
                                                          fmt(st_an, "%.0f"), u["gap"], gap_an))
        check(name + ": filtered verdict %s" % ("PASS" if want else "FAIL"), r["ok"] == want,
              "filtered os %.2f settle %s gap %.2f" % (r["filt"]["overshoot"], fmt(r["filt"]["settle"], "%.0f"),
                                                      r["filt"]["gap"]))
        check(name + ": a_sp and direction recovered",
              abs(r["a_sp"] - a_sp) < 1e-9 and np.allclose(r["direction"], dirv), "")
    print("SELFTEST " + ("PASS" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(0 if selftest() else 1)
    guard = 0.0
    if "--guard-ms" in args:
        i = args.index("--guard-ms")
        guard = float(args[i + 1])
        del args[i:i + 2]
    if not args:
        print(__doc__)
        sys.exit(2)
    run_logs(args, guard)
