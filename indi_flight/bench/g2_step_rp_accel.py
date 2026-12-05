#!/usr/bin/env python3
"""G2-STEP roll/pitch acceleration-step scorer, key 1 (GATES.md "Owner amendment Q55").

  python3 -I g2_step_rp_accel.py [--json-dir D] RUN_DIR [RUN_DIR ...]     (RUN_DIR holds flight.ulg)
  python3 -I g2_step_rp_accel.py --selftest

Signal: simulator ground-truth horizontal acceleration (vehicle_local_position_groundtruth ax, ay, NED, logged at ~800 Hz with
dropouts; verified equal to d(vx,vy)/dt, correlation 0.99997, so the field is populated and is used directly). It is projected
on the setpoint direction. Setpoint: logged trajectory_setpoint acceleration[0:2] (NaN counts as 0). t_on = first logged
setpoint sample with |a_sp| >= 50 % of its hold level (up to one setpoint period after the scheduled row), hold end t_rel = first
later sample with |a_sp| < 50 % (the release edge). a_sp = median |a_sp| over the hold.
Metric (GATES): zero-phase 2nd-order Butterworth 10 Hz (filtfilt) on a uniform 1 kHz resample of [t_on-1 s, t_rel+1 s];
overshoot % = (max - a_sp)/a_sp over [t_on, t_rel); settle = time from t_on after which the signal stays inside a_sp +- 2 %
until t_rel (null = never inside at the end of the hold -> FAIL). Pass: overshoot <= 5 % and settle <= 450 ms.
Reported: filtered (verdict) and unfiltered overshoot / settle, mean of the unfiltered accel over the last 0.5 s of the hold,
steady gap % = (a_sp - mean)/a_sp (positive = shortfall), tilt (acos(1-2(qx^2+qy^2)) of the truth attitude) peak / mean over the hold.
"""
import argparse, json, math, os, sys
import numpy as np

FS = 1000.0
FC_HZ = 10.0
OS_LIM, SETTLE_LIM_MS, BAND = 5.0, 450.0, 0.02
LAST_S = 0.5


def _butter2(fc, fs):
    """2nd-order Butterworth low-pass via bilinear transform (numpy only; scipy is not on the host). Returns (b, a)."""
    k = math.tan(math.pi * fc / fs); q = math.sqrt(2.0); n = 1.0 / (1.0 + q * k + k * k)
    return np.array([k * k * n, 2 * k * k * n, k * k * n]), np.array([1.0, 2 * (k * k - 1) * n, (1 - q * k + k * k) * n])


def _lfilter(b, a, x):
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = float(x[0])
    for i, xi in enumerate(x):
        yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        y[i] = yi; x2, x1, y2, y1 = x1, xi, y1, yi
    return y


def filtfilt(b, a, x, pad=500):
    """Zero-phase forward-backward filter, odd-extension padding, state initialised at the first padded value (DC steady state)."""
    x = np.asarray(x, float)
    xp = np.concatenate([2 * x[0] - x[pad:0:-1], x, 2 * x[-1] - x[-2:-pad - 2:-1]])
    y = _lfilter(b, a, xp)[::-1]
    y = _lfilter(b, a, y)[::-1]
    return y[pad:-pad]


def _uniform(t_us, x, t0, t1):
    tg = np.arange(t0, t1, 1e6 / FS)
    return tg, np.interp(tg, t_us, x)


def _metrics(tg, y, a_sp, t_on, t_rel):
    m = (tg >= t_on) & (tg < t_rel)
    te, e = tg[m], y[m]
    os_pct = max(0.0, (float(np.max(e)) - a_sp) / a_sp * 100.0)
    bad = np.nonzero(np.abs(e - a_sp) > BAND * a_sp)[0]
    if len(bad) == 0:
        settle = 0.0
    elif bad[-1] == len(e) - 1:
        settle = None
    else:
        settle = float(te[bad[-1] + 1] - t_on) / 1e3
    return os_pct, settle


def score_arrays(t_sp, ax_sp, ay_sp, t_gt, gx, gy, t_att=None, tilt_deg=None):
    """t_* in us; setpoint accel (NED x, y) and ground-truth accel (NED x, y)."""
    t_sp = np.asarray(t_sp, float)
    sx = np.nan_to_num(np.asarray(ax_sp, float)); sy = np.nan_to_num(np.asarray(ay_sp, float))
    mag = np.hypot(sx, sy)
    top = float(np.max(mag)) if len(mag) else 0.0
    if top <= 0.1:
        raise ValueError("no acceleration step in the setpoint")
    hi = np.nonzero(mag >= 0.5 * top)[0]
    i_on = int(hi[0])
    after = np.nonzero(mag[i_on:] < 0.5 * top)[0]
    if len(after) == 0:
        raise ValueError("no release edge in the setpoint")
    i_rel = i_on + int(after[0])
    t_on, t_rel = float(t_sp[i_on]), float(t_sp[i_rel])
    hold = slice(i_on, i_rel)
    a_sp = float(np.median(mag[hold]))
    d = np.array([np.median(sx[hold]), np.median(sy[hold])]) / a_sp   # unit direction (NED)
    t_gt = np.asarray(t_gt, float)
    proj = np.asarray(gx, float) * d[0] + np.asarray(gy, float) * d[1]
    tg, y_raw = _uniform(t_gt, proj, t_on - 1e6, t_rel + 1e6)
    b, a = _butter2(FC_HZ, FS)
    y_f = filtfilt(b, a, y_raw)
    os_f, st_f = _metrics(tg, y_f, a_sp, t_on, t_rel)
    os_u, st_u = _metrics(tg, y_raw, a_sp, t_on, t_rel)
    last = (tg >= t_rel - LAST_S * 1e6) & (tg < t_rel)
    mean_last = float(np.mean(y_raw[last]))
    out = dict(t_on_us=int(t_on), t_release_us=int(t_rel), hold_ms=(t_rel - t_on) / 1e3, a_sp=a_sp, dir_ned=[float(d[0]), float(d[1])],
               os_filt_pct=os_f, settle_filt_ms=st_f, os_unfilt_pct=os_u, settle_unfilt_ms=st_u,
               mean_last_0p5s=mean_last, steady_gap_pct=(a_sp - mean_last) / a_sp * 100.0,
               peak_filt=float(np.max(y_f[(tg >= t_on) & (tg < t_rel)])))
    if t_att is not None:
        ta = np.asarray(t_att, float); th = np.asarray(tilt_deg, float)
        mm = (ta >= t_on) & (ta < t_rel)
        out.update(tilt_peak_deg=float(np.max(th[mm])), tilt_mean_deg=float(np.mean(th[mm])))
    out["pass"] = bool(os_f <= OS_LIM and st_f is not None and st_f <= SETTLE_LIM_MS)
    return out


def score_run(path):
    from pyulog import ULog
    ul = ULog(os.path.join(path, "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth"])
    sp = ul.get_dataset("trajectory_setpoint").data
    gt = ul.get_dataset("vehicle_local_position_groundtruth").data
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    qx, qy = q["q[1]"], q["q[2]"]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (qx ** 2 + qy ** 2), -1, 1)))
    r = score_arrays(sp["timestamp"], sp["acceleration[0]"], sp["acceleration[1]"], gt["timestamp"], gt["ax"], gt["ay"], q["timestamp"], tilt)
    r["run"] = os.path.basename(os.path.normpath(path))
    return r


def _fmt(v):
    return "never" if v is None else f"{v:.0f}"


def table(rows):
    print("run | a_sp | OS%f | settle_f ms | OS%u | settle_u ms | mean last0.5s | gap % | tilt pk/mean deg | PASS")
    for r in rows:
        print(f"{r['run']} | {r['a_sp']:.3f} | {r['os_filt_pct']:.2f} | {_fmt(r['settle_filt_ms'])} | {r['os_unfilt_pct']:.2f} | {_fmt(r['settle_unfilt_ms'])} | "
              f"{r['mean_last_0p5s']:.3f} | {r['steady_gap_pct']:.2f} | {r.get('tilt_peak_deg', float('nan')):.1f}/{r.get('tilt_mean_deg', float('nan')):.1f} | "
              f"{'PASS' if r['pass'] else 'FAIL'}")


# ---------------------------------------------------------------- self-test
def _synth(resp, noise=0.0, seed=0):
    """Setpoint 2.6277 m/s2 along NED -x at t=10 s, release at 11.5 s; truth accel = resp(tau)*a (tau since 10 s) + noise; irregular 800 Hz."""
    A = 9.80665 * math.tan(math.radians(15))
    rng = np.random.default_rng(seed)
    ts = np.round(np.arange(5.0, 14.0, 0.005), 3)
    sp = np.where((ts >= 10.0) & (ts < 11.5), A, 0.0)
    t_sp = ts * 1e6
    tg = np.arange(5.0, 14.0, 0.00125)
    tg = tg[rng.random(len(tg)) > 0.05]   # dropouts
    tau = np.clip(tg - 10.0, 0, None)
    y = np.where(tg >= 10.0, resp(tau), 0.0) * A
    y = np.where(tg >= 11.55, y * np.exp(-(tg - 11.55) * 20), y) + noise * rng.standard_normal(len(tg))
    return t_sp, -sp, 0 * sp, tg * 1e6, -y, 0 * y, A


def _second(zeta, wn):
    wd = wn * math.sqrt(1 - zeta ** 2)
    return lambda t: 1 - np.exp(-zeta * wn * t) * (np.cos(wd * t) + zeta * wn / wd * np.sin(wd * t))


def selftest():
    ok = True
    def chk(name, cond, msg):
        nonlocal ok
        ok &= bool(cond); print(f"{'ok  ' if cond else 'FAIL'} {name}: {msg}")
    tt = np.arange(0, 1.5, 1e-5)
    # 1. passing 2nd order
    z, wn = 0.8, 22.0
    r = score_arrays(*_synth(_second(z, wn))[:6])
    os_true = math.exp(-math.pi * z / math.sqrt(1 - z ** 2)) * 100
    yy = _second(z, wn)(tt); st_true = tt[np.nonzero(np.abs(yy - 1) > 0.02)[0][-1]] * 1e3
    chk("pass", r["pass"] and abs(r["os_unfilt_pct"] - os_true) < 0.3 and -1 < r["settle_unfilt_ms"] - st_true < 6,
        f"OS_u {r['os_unfilt_pct']:.2f} (true {os_true:.2f}) settle_u {_fmt(r["settle_unfilt_ms"])} (true {st_true:.0f}) OS_f {r['os_filt_pct']:.2f} settle_f {_fmt(r['settle_filt_ms'])} gap {r['steady_gap_pct']:.2f}")
    # 2. 8 % overshoot
    z = -math.log(0.08) / math.sqrt(math.pi ** 2 + math.log(0.08) ** 2)
    r = score_arrays(*_synth(_second(z, 22.0))[:6])
    chk("os8", (not r["pass"]) and abs(r["os_unfilt_pct"] - 8.0) < 0.3 and r["os_filt_pct"] > 5.0, f"OS_u {r['os_unfilt_pct']:.2f} OS_f {r['os_filt_pct']:.2f} FAIL expected")
    # 3. settles at 520 ms (zeta 0.9, wn bisected)
    z = 0.9
    lo, hi = 3.0, 30.0
    for _ in range(60):
        mid = 0.5 * (lo + hi); yy = _second(z, mid)(tt)
        s = tt[np.nonzero(np.abs(yy - 1) > 0.02)[0][-1]]
        lo, hi = (mid, hi) if s > 0.520 else (lo, mid)
    r = score_arrays(*_synth(_second(z, hi))[:6])
    chk("settle520", (not r["pass"]) and abs(r["settle_unfilt_ms"] - 520) < 6 and r["settle_filt_ms"] > 450, f"settle_u {_fmt(r['settle_unfilt_ms'])} settle_f {_fmt(r['settle_filt_ms'])} OS_u {r['os_unfilt_pct']:.2f}")
    # 4. steady 6 % gap: good dynamics, settles at 94 % -> never inside the band
    r = score_arrays(*_synth(lambda t: 0.94 * _second(0.8, 22.0)(t))[:6])
    chk("gap6", (not r["pass"]) and r["settle_filt_ms"] is None and r["settle_unfilt_ms"] is None and abs(r["steady_gap_pct"] - 6.0) < 0.3 and r["os_filt_pct"] == 0.0,
        f"gap {r['steady_gap_pct']:.2f} settle_f {_fmt(r['settle_filt_ms'])} OS_f {r['os_filt_pct']:.2f}")
    # 5. noise: white 0.08 m/s2 on a passing response; unfiltered fails, filtered passes
    r = score_arrays(*_synth(_second(0.8, 22.0), noise=0.08, seed=3)[:6])
    chk("noise", r["pass"] and r["os_unfilt_pct"] > 5.0 and (r["settle_unfilt_ms"] is None or r["settle_unfilt_ms"] > 450),
        f"OS_f {r['os_filt_pct']:.2f} settle_f {_fmt(r['settle_filt_ms'])} | OS_u {r['os_unfilt_pct']:.2f} settle_u {_fmt(r['settle_unfilt_ms'])}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json-dir", default=None, help="also write <run>.json here (default: <run_dir>/step_score.json only)")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    rows = []
    for p in a.runs:
        r = score_run(p); rows.append(r)
        json.dump(r, open(os.path.join(p, "step_score.json"), "w"), indent=1)
        if a.json_dir:
            os.makedirs(a.json_dir, exist_ok=True)
            json.dump(r, open(os.path.join(a.json_dir, r["run"] + ".json"), "w"), indent=1)
    table(rows)
