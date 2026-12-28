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
          g2_step_rp_accel_key2.py --shaped flight.ulg [...]   (shaped ramp step, GATES.md "Owner amendment
                                   2026-12-12 G2.STEP_RP"; see the second docstring block below)
          g2_step_rp_accel_key2.py --selftest                 (raw, shaped, then point-transfer self-test)
          g2_step_rp_accel_key2.py --selftest --shaped         (shaped self-test only)
          g2_step_rp_accel_key2.py --selftest --shaped --break settle-ref|shift-tre   (break-check, must FAIL)
Point   : --cg-offset X Y Z (body FRD, m; default 0 0 -0.065, the centre of gravity of quad5in_base relative to the
          model origin, where the truth is logged). a_cg = a_truth + R(q) [alpha x r + w x (w x r)], q from
          vehicle_attitude_groundtruth, w = body rates from sim_ground_truth, alpha = central difference of w on the
          same 1 kHz grid; the sum is then filtered, so both terms see the same zero-phase filter. 0 0 0 scores the
          logged origin acceleration. The point used is printed to stderr.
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
CG_OFFSET = (0.0, 0.0, -0.065)   # body FRD, m, from the model origin to the centre of gravity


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


# ---------------------------------------------------------------- transfer of the truth to another point
def rot_body_to_ned(q):
    """q (n,4) w x y z, body FRD to NED -> (n,3,3)."""
    w, x, y, z = (q / np.linalg.norm(q, axis=1)[:, None]).T
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]).transpose(2, 0, 1)


def point_correction(tu, att, rates, r):
    """NED acceleration of the body point r relative to the origin, on the uniform grid tu. (n,3).
    att = (t, q (n,4)), rates = (t, w (n,3) body FRD)."""
    tq, q = att
    q = q.copy()
    q[1:] *= np.cumprod(np.where(np.sum(q[1:] * q[:-1], axis=1) < 0, -1.0, 1.0))[:, None]   # sign continuity
    qu = np.stack([np.interp(tu, tq, q[:, i]) for i in range(4)], 1)
    w = np.stack([np.interp(tu, rates[0], rates[1][:, i]) for i in range(3)], 1)
    alpha = np.gradient(w, 1.0 / FS, axis=0)
    body = np.cross(alpha, r) + np.cross(w, np.cross(w, r))
    return np.einsum("nij,nj->ni", rot_body_to_ned(qu), body)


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


def score(t_gt, ax, ay, t_sp, spx, spy, guard_ms=0.0, corr=None):
    i_edge, i_end, a_sp, d = find_hold(t_sp, spx, spy)
    t_edge = float(t_sp[i_edge])
    t_end = float(t_sp[i_end]) - guard_ms * 1e-3
    # Uniform resample over [edge - 3 s, hold end]. The record is cut at the hold end BEFORE filtering: a zero-phase
    # filter looks ahead, so data after the release (brake transient) would leak into the last samples of the hold.
    t0 = max(t_gt[0], t_edge - 3.0)
    t1 = min(t_gt[-1], t_end)
    tu = np.arange(t0, t1 + 0.5 / FS, 1.0 / FS)
    proj = d[0] * np.interp(tu, t_gt, ax) + d[1] * np.interp(tu, t_gt, ay)
    if corr is not None:
        c = corr(tu)
        proj = proj + d[0] * c[:, 0] + d[1] * c[:, 1]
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


def load_correction(path, offset):
    """callable(tu) for score() / score_shaped(), or None for the origin (offset 0 0 0)."""
    r = np.asarray(offset, float)
    if not r.any():
        return None
    from pyulog import ULog
    u = ULog(path, ["vehicle_attitude_groundtruth", "sim_ground_truth"])
    q = u.get_dataset("vehicle_attitude_groundtruth").data
    g = u.get_dataset("sim_ground_truth").data
    att = (q["timestamp"] / 1e6, np.stack([q["q[%d]" % i].astype(float) for i in range(4)], 1))
    rates = (g["timestamp"] / 1e6, np.stack([g["angular_velocity[%d]" % i].astype(float) for i in range(3)], 1))
    return lambda tu: point_correction(tu, att, rates, r)


def print_point(offset):
    print("scored point: %s, offset from model origin (body FRD) = (%g, %g, %g) m" % (
        ("model origin (logged truth)" if not any(offset) else
         "centre of gravity" if tuple(offset) == CG_OFFSET else "user point"), *offset), file=sys.stderr)


def fmt(v, f="%.2f"):
    return "never" if (isinstance(v, float) and math.isnan(v)) else f % v


def run_logs(paths, guard_ms, offset):
    print("%-44s %6s | %8s %8s %8s | %8s %8s %8s | %s" % (
        "log", "a_sp", "os%", "settle", "gap%", "os% raw", "settle r", "gap% raw", "verdict"))
    for p in paths:
        t, ax, ay, ts, sx, sy = load(p)
        r = score(t, ax, ay, ts, sx, sy, guard_ms, load_correction(p, offset))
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


# ================================================================ shaped mode (2026-12-12 amendment)
# Setpoint: acceleration ramps 0 -> a_sp at constant jerk, holds a_sp for 1.5 s after the ramp end t_re.
#   direction d   = unit mean of the logged horizontal setpoint over the contiguous stretch with magnitude >= 50 % of the peak
#   a_sp          = median magnitude of the samples within 1e-3 (relative) of the peak
#   t_re          = first logged sample with (setpoint . d) >= a_sp (1 - 1e-3)
#   ramp start    = last logged sample before t_re with (setpoint . d) <= 1e-3 a_sp
#   jerk (report) = least-squares slope of (setpoint . d) over the ramp samples between 10 % and 90 % of a_sp
# Truth: ground-truth horizontal acceleration projected on d, record cut at t_end = t_re + 1.5 s (or the release, if
#   earlier) BEFORE the zero-phase filter (as raw mode), 2nd-order Butterworth 10 Hz.
# a_f = mean of the filtered truth over [t_re + 1.0, t_end];  overshoot = (max over [ramp start, t_end] - a_sp) / a_sp
# settle = time from t_re after which the filtered truth stays in a_f +- 2 % |a_f| until t_end (0 if inside from t_re;
#   never inside at t_end: nan, FAIL).  PASS = overshoot <= 5 % and settle <= 450 ms.
# Reported only: steady gap (a_f - a_sp)/a_sp, unfiltered overshoot / settle / a_f, filtered settle against a_sp.
HOLD_S = 1.5
FINAL_FROM_S = 1.0
TRE_RTOL = 1e-3
_BREAK = None   # self-test only: "settle-ref" (settle against a_sp instead of a_f), "shift-tre" (t_re + 0.3 s)


def find_ramp(t_sp, spx, spy):
    """Returns dict(d, a_sp, i_re, t_re, i_rs, t_rs, t_rel, jerk)."""
    x, y = np.nan_to_num(spx), np.nan_to_num(spy)
    mag = np.hypot(x, y)
    peak = float(np.max(mag))
    if peak <= 0:
        raise ValueError("no horizontal acceleration setpoint in the log")
    hi = np.where(mag >= 0.5 * peak)[0]
    i0 = int(hi[0])
    below = np.where(mag[i0:] < 0.5 * peak)[0]
    i1 = i0 + int(below[0]) if len(below) else len(mag)      # first sample after the release (exclusive end)
    d = np.array([np.mean(x[i0:i1]), np.mean(y[i0:i1])])
    d /= np.hypot(*d)
    a_sp = float(np.median(mag[mag >= peak * (1 - TRE_RTOL)]))
    comp = d[0] * x + d[1] * y
    i_re = int(np.argmax(comp >= a_sp * (1 - TRE_RTOL)))
    zero = np.where(comp[:i_re] <= TRE_RTOL * a_sp)[0]
    i_rs = int(zero[-1]) if len(zero) else 0
    m = np.arange(i_rs, i_re + 1)
    m = m[(comp[m] >= 0.1 * a_sp) & (comp[m] <= 0.9 * a_sp)]
    jerk = float(np.polyfit(t_sp[m], comp[m], 1)[0]) if len(m) >= 2 else float("nan")
    t_rel = float(t_sp[i1]) if i1 < len(t_sp) else float("nan")
    return dict(d=d, a_sp=a_sp, i_re=i_re, t_re=float(t_sp[i_re]), i_rs=i_rs, t_rs=float(t_sp[i_rs]), t_rel=t_rel,
                jerk=jerk)


def settle_ms(t, y, t_from, ref, band_pct=BAND):
    """Time from t_from after which y stays within ref +- band_pct % |ref| until the last sample; nan = never."""
    m = t >= t_from
    tt, yy = t[m], y[m]
    out = np.abs(yy - ref) > band_pct / 100.0 * abs(ref)
    if out[-1]:
        return float("nan")
    if not out.any():
        return 0.0
    return (tt[int(np.where(out)[0][-1]) + 1] - t_from) * 1e3


def shaped_metrics(t, y, rp, t_end, ref_final=None):
    """t uniform s, y truth projected. Returns dict of the amendment metrics for this (filtered or unfiltered) signal."""
    a_sp, t_re = rp["a_sp"], rp["t_re"]
    mw = (t >= t_re + FINAL_FROM_S) & (t <= t_end)
    a_f = float(np.mean(y[mw]))
    ms = (t >= rp["t_rs"]) & (t <= t_end)
    os_pct = (float(np.max(y[ms])) - a_sp) / a_sp * 100.0
    st = settle_ms(t[t <= t_end], y[t <= t_end], t_re, a_sp if _BREAK == "settle-ref" else a_f)
    st_sp = settle_ms(t[t <= t_end], y[t <= t_end], t_re, a_sp)
    return dict(a_f=a_f, overshoot=os_pct, settle=st, settle_vs_asp=st_sp, gap=(a_f - a_sp) / a_sp * 100.0)


def shaped_verdict(mf):
    return mf["overshoot"] <= OS_LIM and not math.isnan(mf["settle"]) and mf["settle"] <= SETTLE_LIM


def score_shaped(t_gt, ax, ay, t_sp, spx, spy, corr=None):
    rp = find_ramp(t_sp, spx, spy)
    if _BREAK == "shift-tre":
        rp["t_re"] += 0.3
    t_end = rp["t_re"] + HOLD_S
    if not math.isnan(rp["t_rel"]):
        t_end = min(t_end, rp["t_rel"])
    t0 = max(t_gt[0], rp["t_rs"] - 3.0)
    t1 = min(t_gt[-1], t_end)
    tu = np.arange(t0, t1 + 0.5 / FS, 1.0 / FS)
    proj = rp["d"][0] * np.interp(tu, t_gt, ax) + rp["d"][1] * np.interp(tu, t_gt, ay)
    if corr is not None:
        c = corr(tu)
        proj = proj + rp["d"][0] * c[:, 0] + rp["d"][1] * c[:, 1]
    filt = filtfilt(proj)
    mf = shaped_metrics(tu, filt, rp, t_end)
    mu = shaped_metrics(tu, proj, rp, t_end)
    return dict(rp=rp, t_end=t_end, filt=mf, raw=mu, ok=shaped_verdict(mf))


def run_logs_shaped(paths, offset):
    print("a_f in m/s^2; os, settle, gap are filtered (verdict); 'raw' = unfiltered; settle@sp = filtered settle vs a_sp")
    print("%-40s %6s %8s %8s %6s | %6s %7s %7s | %7s %7s %7s | %8s %8s | %s" % (
        "log", "a_sp", "t_rs", "t_re", "jerk", "a_f", "os%", "settle", "gap%", "os% raw", "st raw", "st@sp", "hold ms",
        "verdict"))
    for p in paths:
        t, ax, ay, ts, sx, sy = load(p)
        r = score_shaped(t, ax, ay, ts, sx, sy, load_correction(p, offset))
        rp, f, u = r["rp"], r["filt"], r["raw"]
        print("%-40s %6.4f %8.3f %8.3f %6.2f | %6.4f %7s %7s | %7s %7s %7s | %8s %8.0f | %s   dir=(%.3f,%.3f)" % (
            p.split("work/")[-1].replace("/flight.ulg", "")[-40:], rp["a_sp"], rp["t_rs"], rp["t_re"], rp["jerk"],
            f["a_f"], fmt(f["overshoot"]), fmt(f["settle"], "%.0f"), fmt(f["gap"]), fmt(u["overshoot"]),
            fmt(u["settle"], "%.0f"), fmt(f["settle_vs_asp"], "%.0f"), (r["t_end"] - rp["t_re"]) * 1e3,
            "PASS" if r["ok"] else "FAIL", rp["d"][0], rp["d"][1]))


# ---------------------------------------------------------------- shaped self-test
def _sim_lti(t_dense, u, num_den):
    """RK4 simulation of a transfer function in controllable form: wn^2/(s^2+2 zeta wn s+wn^2) (num_den=(zeta, wn)) or
    first order 1/(tau s+1) (num_den=(tau,)). u sampled on t_dense (dt constant); zero order hold between steps."""
    dt = t_dense[1] - t_dense[0]
    y = np.zeros_like(u)
    if len(num_den) == 1:
        tau = num_den[0]
        f = lambda x, uu: np.array([(uu - x[0]) / tau])
        x = np.zeros(1)
        out = lambda x: x[0]
    else:
        zeta, wn = num_den
        f = lambda x, uu: np.array([x[1], wn * wn * (uu - x[0]) - 2 * zeta * wn * x[1]])
        x = np.zeros(2)
        out = lambda x: x[0]
    for i in range(len(u) - 1):
        u0, u1 = u[i], u[i + 1]
        um = 0.5 * (u0 + u1)
        k1 = f(x, u0)
        k2 = f(x + 0.5 * dt * k1, um)
        k3 = f(x + 0.5 * dt * k2, um)
        k4 = f(x + dt * k3, u1)
        y[i] = out(x)
        x = x + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
    y[-1] = out(x)
    return y


def selftest_shaped():
    ok = True

    def check(name, cond, info=""):
        nonlocal ok
        ok &= bool(cond)
        print("  %-60s %s %s" % (name, "ok" if cond else "FAILED", info))

    print("shaped self-test" + ("  [BREAK: %s]" % _BREAK if _BREAK else ""))
    a_sp, jerk = 2.6277, 4.0
    T = a_sp / jerk                                    # ramp length 0.657 s
    dirv = np.array([-0.6, 0.8])                       # not along an axis
    ts0 = 4.003                                         # ramp start, deliberately off the 250 Hz grid
    dt = 1e-4
    td = np.arange(0.0, 9.0, dt)                        # dense 10 kHz truth grid
    ramp = np.clip((td - ts0) * jerk, 0.0, a_sp)
    t_rel_true = ts0 + T + HOLD_S + 0.004
    cmd = np.where(td < t_rel_true, ramp, 0.0)         # command released shortly after the hold
    t_gt = td[::12]                                     # ~833 Hz truth log
    t_sp = np.arange(0.0, 9.0, 1 / 250.0)               # 250 Hz setpoint log
    sp = np.clip((t_sp - ts0) * jerk, 0.0, a_sp)
    sp[t_sp >= t_rel_true] = 0.0

    def brute(y):
        """Independent brute-force metrics on the dense unfiltered signal (no resample, no filter)."""
        tre = ts0 + T
        k = (td >= tre + FINAL_FROM_S) & (td <= tre + HOLD_S)
        af = float(np.mean(y[k]))
        win = (td >= ts0) & (td <= tre + HOLD_S)
        os_ = (y[win].max() - a_sp) / a_sp * 100.0
        sw = (td >= tre) & (td <= tre + HOLD_S)
        bad = np.where(np.abs(y[sw] - af) > 0.02 * abs(af))[0]
        st = float("nan") if (len(bad) and bad[-1] == sw.sum() - 1) else (0.0 if not len(bad) else (td[sw][bad[-1] + 1] - tre) * 1e3)
        sbad = np.where(np.abs(y[sw] - a_sp) > 0.02 * a_sp)[0]
        st_sp = float("nan") if (len(sbad) and sbad[-1] == sw.sum() - 1) else (0.0 if not len(sbad) else (td[sw][sbad[-1] + 1] - tre) * 1e3)
        return af, os_, st, st_sp

    # (name, plant on the ramp command, gain, expected filtered verdict, expected reason)
    cases = [
        ("pass (zeta 0.9, wn 40)", (0.9, 40.0), 1.0, True),
        ("overshoot case (8 % gaussian bump, no lag)", ("bump",), 1.0, False),
        ("settle case (first order tau 0.25)", (0.25,), 1.0, False),
        ("drag gap (first order tau 0.08, gain 0.94)", (0.08,), 0.94, True),
    ]
    res = {}
    for name, plant, gain, want in cases:
        if plant == ("bump",):   # truth follows the ramp exactly, then a bump of 8 % a_sp centred 0.15 s after t_re
            env = cmd + 0.08 * a_sp * np.exp(-(((td - ts0 - T - 0.15) / 0.12) ** 2)) * (td < t_rel_true)
        else:
            env = gain * _sim_lti(td, cmd, plant)
        post = td >= t_rel_true                       # after the release the truth decays (must not leak in)
        i_rel = int(np.argmax(post))
        env[post] = env[i_rel] * np.exp(-(td[post] - t_rel_true) * 12.0)
        ax_, ay_ = env[::12] * dirv[0], env[::12] * dirv[1]
        r = score_shaped(t_gt, ax_, ay_, t_sp, sp * dirv[0], sp * dirv[1])
        rp, u, f = r["rp"], r["raw"], r["filt"]
        res[name] = r
        af, os_, st, st_sp = brute(env)
        if name.startswith("pass") or name.startswith("overshoot"):  # no settle comparison (nan/short)
            check(name + ": raw signal vs brute force", abs(u["a_f"] - af) < 2e-3 and abs(u["overshoot"] - os_) < 0.1,
                  "a_f %.4f/%.4f os %.2f/%.2f" % (u["a_f"], af, u["overshoot"], os_))
        else:
            same = (math.isnan(u["settle"]) and math.isnan(st)) or abs(u["settle"] - st) < 8.0
            check(name + ": raw signal vs brute force", abs(u["a_f"] - af) < 2e-3 and abs(u["overshoot"] - os_) < 0.1 and same,
                  "a_f %.4f/%.4f os %.2f/%.2f settle %s/%s" % (u["a_f"], af, u["overshoot"], os_, fmt(u["settle"], "%.0f"), fmt(st, "%.0f")))
        check(name + ": filtered verdict %s" % ("PASS" if want else "FAIL"), r["ok"] == want,
              "os %.2f settle %s a_f %.4f gap %.2f settle@sp %s" % (f["overshoot"], fmt(f["settle"], "%.0f"), f["a_f"],
                                                                     f["gap"], fmt(f["settle_vs_asp"], "%.0f")))
        # extraction from the setpoint log
        check(name + ": t_re, ramp start, jerk, a_sp, direction",
              abs(rp["t_re"] - (ts0 + T)) <= 0.004 + 1e-9 and abs(rp["t_rs"] - ts0) <= 0.004 + 1e-9
              and abs(rp["jerk"] - jerk) < 0.02 and abs(rp["a_sp"] - a_sp) < 1e-9 and np.allclose(rp["d"], dirv),
              "t_re %.3f (true %.3f) t_rs %.3f jerk %.3f" % (rp["t_re"], ts0 + T, rp["t_rs"], rp["jerk"]))

    # known answers on the designed cases
    o = res["overshoot case (8 % gaussian bump, no lag)"]["filt"]
    check("overshoot case: os ~8 % unfiltered (7.9-8.1) and filtered > 5 %, settle within limit (only os fails)",
          7.9 < res["overshoot case (8 % gaussian bump, no lag)"]["raw"]["overshoot"] < 8.1 and o["overshoot"] > 5.0
          and o["settle"] <= SETTLE_LIM, "os raw %.2f filt %.2f settle %s" % (
              res["overshoot case (8 % gaussian bump, no lag)"]["raw"]["overshoot"], o["overshoot"], fmt(o["settle"], "%.0f")))
    s = res["settle case (first order tau 0.25)"]["filt"]
    # analytic first-order ramp response (closed form on a dense grid, independent of the scorer):
    # y = j (t - tau + tau e^(-t/tau)) during the ramp, y = a_sp - j tau (1 - e^(-T/tau)) e^(-(t-T)/tau) after it
    tau = 0.25
    e0 = jerk * tau * (1 - math.exp(-T / tau))
    tq = np.arange(0.0, HOLD_S, 1e-4)                  # time since t_re
    yq = a_sp - e0 * np.exp(-tq / tau)
    af_an = float(np.mean(yq[tq >= FINAL_FROM_S]))
    bad = np.where(np.abs(yq - af_an) > 0.02 * af_an)[0]
    st_an = tq[bad[-1] + 1] * 1e3
    check("settle case: only settle fails (os <= 5, settle > 450), analytic %.0f ms" % st_an,
          s["overshoot"] <= 5.0 and (math.isnan(s["settle"]) or s["settle"] > SETTLE_LIM) and abs(res["settle case (first order tau 0.25)"]["raw"]["settle"] - st_an) < 15.0,
          "filtered settle %s raw settle %s" % (fmt(s["settle"], "%.0f"), fmt(res["settle case (first order tau 0.25)"]["raw"]["settle"], "%.0f")))
    g = res["drag gap (first order tau 0.08, gain 0.94)"]["filt"]
    check("drag gap: a_f = 0.94 a_sp, gap -6 %, settles vs a_f, never vs a_sp",
          abs(g["a_f"] / a_sp - 0.94) < 2e-3 and abs(g["gap"] + 6.0) < 0.2 and g["settle"] <= SETTLE_LIM and math.isnan(g["settle_vs_asp"]),
          "a_f/a_sp %.4f gap %.2f settle %s settle@sp %s" % (g["a_f"] / a_sp, g["gap"], fmt(g["settle"], "%.0f"), fmt(g["settle_vs_asp"], "%.0f")))
    print("SHAPED SELFTEST " + ("PASS" if ok else "FAIL") + ("  [BREAK: %s]" % _BREAK if _BREAK else ""))
    return ok


# ---------------------------------------------------------------- point-transfer self-test
def selftest_cg():
    """Known CG motion, body pitching with it (heading 2.2 rad), truth handed to the scorer at the origin 65 mm below
    the CG. The origin is built by differentiating positions, not with alpha x r, so the sign is checked independently."""
    ok = True

    def check(name, cond, info=""):
        nonlocal ok
        ok &= bool(cond)
        print("  %-60s %s %s" % (name, "ok" if cond else "FAILED", info))

    print("point-transfer self-test")
    a_sp, jerk, psi, dt = 2.6277, 4.0, 2.2, 1e-4
    td = np.arange(0.0, 7.5, dt)
    cmd = np.clip((td - 4.0) * jerk, 0.0, a_sp)
    a_cg = _sim_lti(td, cmd, (0.6, 20.0))
    th = -np.arctan(a_cg / 9.80665)                    # nose down for forward acceleration
    dirv = np.array([math.cos(psi), math.sin(psi)])
    cz, sz, cy, sy = math.cos(psi / 2), math.sin(psi / 2), np.cos(th / 2), np.sin(th / 2)
    q = np.stack([cz * cy, -sz * sy, cz * sy, sz * cy], 1)          # yaw psi then pitch th
    r = np.array(CG_OFFSET)
    arm = np.einsum("nij,j->ni", rot_body_to_ned(q), r)              # origin -> CG in NED
    d2 = np.gradient(np.gradient(arm, dt, axis=0), dt, axis=0)
    a_o = a_cg[:, None] * dirv - d2[:, :2]                           # p_o = p_cg - R r
    w = np.stack([0 * th, np.gradient(th, dt), 0 * th], 1)
    s = slice(None, None, 12)
    t_sp = np.arange(0.0, 7.5, 1 / 250.0)
    sp = np.clip((t_sp - 4.0) * jerk, 0.0, a_sp)

    def run(a, offset):
        corr = None
        if offset is not None:
            corr = lambda tu: point_correction(tu, (td[s], q[s]), (td[s], w[s]), np.array(offset))
        return score_shaped(td[s], a[s, 0], a[s, 1], t_sp, sp * dirv[0], sp * dirv[1], corr)

    true = run(a_cg[:, None] * dirv, None)["filt"]
    org = run(a_o, None)["filt"]
    cg = run(a_o, CG_OFFSET)["filt"]
    wrong = run(a_o, tuple(-r))["filt"]
    info = "true %.2f, origin %.2f, at CG %.2f, wrong sign %.2f" % (
        true["overshoot"], org["overshoot"], cg["overshoot"], wrong["overshoot"])
    check("with the offset: CG overshoot and settle recovered",
          abs(cg["overshoot"] - true["overshoot"]) < 0.1 and abs(cg["settle"] - true["settle"]) < 5.0,
          info + "; settle true %s at CG %s" % (fmt(true["settle"], "%.0f"), fmt(cg["settle"], "%.0f")))
    check("without the offset: clearly different (> 2 %-points)", abs(org["overshoot"] - true["overshoot"]) > 2.0,
          "origin %.2f" % org["overshoot"])
    check("wrong sign: further from truth than the origin",
          abs(wrong["overshoot"] - true["overshoot"]) > abs(org["overshoot"] - true["overshoot"]))
    print("POINT-TRANSFER SELFTEST " + ("PASS" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--break" in args:
        i = args.index("--break")
        _BREAK = args[i + 1]
        del args[i:i + 2]
    if "--selftest" in args:
        if "--shaped" in args:
            sys.exit(0 if selftest_shaped() else 1)
        ok_raw = selftest()
        ok_shaped = selftest_shaped()
        ok_cg = selftest_cg()
        sys.exit(0 if (ok_raw and ok_shaped and ok_cg) else 1)
    shaped_mode = "--shaped" in args
    if shaped_mode:
        args.remove("--shaped")
    guard = 0.0
    if "--guard-ms" in args:
        i = args.index("--guard-ms")
        guard = float(args[i + 1])
        del args[i:i + 2]
    offset = CG_OFFSET
    if "--cg-offset" in args:
        i = args.index("--cg-offset")
        vals = args[i + 1:i + 4]
        if len(vals) == 1:                      # quoted form "X Y Z"
            vals, n = vals[0].split(), 1
        else:
            n = 3
        offset = tuple(float(v) for v in vals)
        if len(offset) != 3:
            sys.exit("--cg-offset needs X Y Z")
        del args[i:i + 1 + n]
    if not args:
        print(__doc__)
        sys.exit(2)
    print_point(offset)
    if shaped_mode:
        run_logs_shaped(args, offset)
    else:
        run_logs(args, guard, offset)
