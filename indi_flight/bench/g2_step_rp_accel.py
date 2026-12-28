#!/usr/bin/env python3
"""G2-STEP roll/pitch acceleration-step scorer, key 1 (GATES.md "Owner amendment Q55"; shaped mode: "Owner amendment 2026-12-12
G2.STEP_RP (post-result)", see the SHAPED MODE paragraph at the end of this docstring).

  python3 -I g2_step_rp_accel.py [--json-dir D] RUN_DIR [RUN_DIR ...]     (RUN_DIR holds flight.ulg)
  python3 -I g2_step_rp_accel.py --selftest
  python3 -I g2_step_rp_accel.py --shaped RUN_DIR ...      (force shaped mode; --raw forces raw; default: shaped iff RUN_DIR/steps.json has "jerk_m_s3")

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

SHAPED MODE (acceleration setpoint ramped 0 -> a_sp at constant jerk, then held 1.5 s after the ramp end; GATES D-OWNER-STEPRP-SHAPED).
Same truth signal, projection and 10 Hz zero-phase Butterworth (1 kHz resample). From the logged trajectory_setpoint: unit direction d and
a_sp = median |a| over the hold (samples from the first one at >= a_sp(1-1e-3) to the release edge = first later sample < 50 % a_sp);
t_re (ramp end) = first logged sample whose acceleration along d reaches a_sp within relative 1e-3; ramp start t_rs = last logged sample
with zero setpoint before t_re (+- one 20 ms setpoint period). It is reported only (ramp ms). The overshoot and tilt windows and the resample
grid still open at the sample before the log's FIRST non-zero setpoint (in flight logs ~54 s earlier: the reported tilt mean is diluted by it).
a_f = mean of the filtered truth over [t_re+1.0, t_re+1.5]; overshoot % = (max filtered truth over [t_rs, t_re+1.5] - a_sp)/a_sp (>= 0);
settle = time from t_re after which the filtered truth stays inside a_f +- 2 % |a_f| until t_re+1.5 (0 if inside from t_re, None = not
inside at the end -> FAIL). Pass: overshoot <= 5 % and settle <= 450 ms. Reported only: steady gap % = (a_f - a_sp)/a_sp (negative = shortfall),
the same metrics on the unfiltered truth (a_f = unfiltered mean over the same window), tilt peak / mean over that window up to t_re+1.5, logged jerk
(least-squares slope of the setpoint ramp, 10-90 % of a_sp) and, if steps.json is present, the scheduled jerk / ramp start / ramp end.

MEASURED POINT (both modes): the logged truth is the model origin. --cg-offset X Y Z (body FRD, m; default 0 0 -0.065, the quad5in_base
centre of gravity, 65 mm above the origin) moves it to p_truth + R(q_truth) r: the second time derivative of R r (vehicle_attitude_groundtruth,
interpolated to the truth timestamps) is added to the truth acceleration before resampling and filtering. It is a backward second difference
stamped at the newest sample, as GZBridge forms ax/ay, so there is no relative lag. --cg-offset 0 0 0 scores the origin.
"""
import argparse, json, math, os, sys
import numpy as np

FS = 1000.0
FC_HZ = 10.0
OS_LIM, SETTLE_LIM_MS, BAND = 5.0, 450.0, 0.02
LAST_S = 0.5
CG_OFFSET = (0.0, 0.0, -0.065)  # body FRD, m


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


def lever_accel(t_gt, t_att, q, r):
    """NED x, y acceleration of R(q) r at the truth timestamps t_gt (us). q: (N, 4) body FRD -> NED [w x y z] at t_att (us)."""
    q = np.asarray(q, float); q = q / np.linalg.norm(q, axis=1)[:, None]
    w, x, y, z = q.T
    rx, ry, rz = r
    cn = (1 - 2 * (y * y + z * z)) * rx + 2 * (x * y - w * z) * ry + 2 * (x * z + w * y) * rz
    ce = 2 * (x * y + w * z) * rx + (1 - 2 * (x * x + z * z)) * ry + 2 * (y * z - w * x) * rz
    t_u, back = np.unique(np.asarray(t_gt, float), return_inverse=True)   # a few logged truth timestamps repeat
    ta = np.asarray(t_att, float)
    h = np.diff(t_u) * 1e-6
    out = []
    for c in (cn, ce):
        v = np.diff(np.interp(t_u, ta, c)) / h
        acc = np.zeros_like(t_u)
        acc[2:] = np.diff(v) / (0.5 * (h[1:] + h[:-1]))   # mean interval: stays correct across logger dropouts
        out.append(acc[back])
    return out


def _truth_at(gt, q, r):
    """Truth NED x, y acceleration of the point r (body FRD, m) from the model origin."""
    gx, gy = np.asarray(gt["ax"], float), np.asarray(gt["ay"], float)
    if not any(r):
        return gx, gy
    lx, ly = lever_accel(gt["timestamp"], q["timestamp"], np.column_stack([q[f"q[{i}]"] for i in range(4)]), r)
    return gx + lx, gy + ly


def score_run(path, cg=CG_OFFSET):
    from pyulog import ULog
    ul = ULog(os.path.join(path, "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth"])
    sp = ul.get_dataset("trajectory_setpoint").data
    gt = ul.get_dataset("vehicle_local_position_groundtruth").data
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    qx, qy = q["q[1]"], q["q[2]"]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (qx ** 2 + qy ** 2), -1, 1)))
    gx, gy = _truth_at(gt, q, cg)
    r = score_arrays(sp["timestamp"], sp["acceleration[0]"], sp["acceleration[1]"], gt["timestamp"], gx, gy, q["timestamp"], tilt)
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


# ---------------------------------------------------------------- shaped mode
REACH_TOL = 1e-3
HOLD_AFTER_S = 1.5
FINAL_FROM_S = 1.0


def _settle_band(tg, y, ref, t_from, t_to):
    """Time (ms) from t_from after which y stays inside ref +- BAND |ref| until t_to; 0 if inside from t_from; None if outside at the end."""
    m = (tg >= t_from) & (tg < t_to)
    te, e = tg[m], y[m]
    bad = np.nonzero(np.abs(e - ref) > BAND * abs(ref))[0]
    if len(bad) == 0:
        return 0.0
    if bad[-1] == len(e) - 1:
        return None
    return float(te[bad[-1] + 1] - t_from) / 1e3


def _shaped_metrics(tg, y, a_sp, t_rs, t_re):
    t_end = t_re + HOLD_AFTER_S * 1e6
    fin = (tg >= t_re + FINAL_FROM_S * 1e6) & (tg < t_end)
    a_f = float(np.mean(y[fin]))
    w = (tg >= t_rs) & (tg < t_end)
    os_pct = max(0.0, (float(np.max(y[w])) - a_sp) / a_sp * 100.0)
    return a_f, os_pct, _settle_band(tg, y, a_f, t_re, t_end)


def score_arrays_shaped(t_sp, ax_sp, ay_sp, t_gt, gx, gy, t_att=None, tilt_deg=None):
    """Shaped (ramped) acceleration step. t_* in us; setpoint accel (NED x, y) and ground-truth accel (NED x, y)."""
    t_sp = np.asarray(t_sp, float)
    sx = np.nan_to_num(np.asarray(ax_sp, float)); sy = np.nan_to_num(np.asarray(ay_sp, float))
    mag = np.hypot(sx, sy)
    top = float(np.max(mag)) if len(mag) else 0.0
    if top <= 0.1:
        raise ValueError("no acceleration step in the setpoint")
    # hold level / release edge first (the ramp samples are below the level) to get a_sp and the direction
    i_hi = int(np.nonzero(mag >= (1.0 - REACH_TOL) * top)[0][0])
    after = np.nonzero(mag[i_hi:] < 0.5 * top)[0]
    if len(after) == 0:
        raise ValueError("no release edge in the setpoint")
    i_rel = i_hi + int(after[0])
    a_sp = float(np.median(mag[i_hi:i_rel]))
    d = np.array([np.median(sx[i_hi:i_rel]), np.median(sy[i_hi:i_rel])]) / a_sp
    along = sx * d[0] + sy * d[1]
    i_re = int(np.nonzero(along >= (1.0 - REACH_TOL) * a_sp)[0][0])
    t_re, t_rel = float(t_sp[i_re]), float(t_sp[i_rel])
    nz = np.nonzero(mag[:i_re + 1] > 1e-9)[0]
    i_first = int(nz[0]) if len(nz) else i_re
    t_rs = float(t_sp[max(i_first - 1, 0)])   # analysis anchor (grid, overshoot and tilt windows): may be an earlier non-zero setpoint
    zero = np.nonzero(mag[:i_re] <= 1e-9)[0]
    t_ramp = float(t_sp[zero[-1] if len(zero) else 0])   # reported ramp start: last zero before the ramp end
    # logged jerk: LS slope of the staircase between 10 % and 90 % of a_sp (a held staircase has the true slope)
    rr = (along[:i_re] > 0.1 * a_sp) & (along[:i_re] < 0.9 * a_sp)
    jerk = float(np.polyfit(t_sp[:i_re][rr] * 1e-6, along[:i_re][rr], 1)[0]) if np.count_nonzero(rr) >= 3 else float("nan")
    t_end = t_re + HOLD_AFTER_S * 1e6
    t_gt = np.asarray(t_gt, float)
    proj = np.asarray(gx, float) * d[0] + np.asarray(gy, float) * d[1]
    tg, y_raw = _uniform(t_gt, proj, t_rs - 1e6, t_end + 1e6)
    b, a = _butter2(FC_HZ, FS)
    y_f = filtfilt(b, a, y_raw)
    a_f, os_f, st_f = _shaped_metrics(tg, y_f, a_sp, t_rs, t_re)
    a_fu, os_u, st_u = _shaped_metrics(tg, y_raw, a_sp, t_rs, t_re)
    out = dict(mode="shaped", t_rs_us=int(t_ramp), t_re_us=int(t_re), t_release_us=int(t_rel), ramp_ms=(t_re - t_ramp) / 1e3,
               hold_after_ramp_ms=(t_rel - t_re) / 1e3, a_sp=a_sp, dir_ned=[float(d[0]), float(d[1])], jerk_logged=jerk,
               a_f=a_f, os_filt_pct=os_f, settle_filt_ms=st_f, steady_gap_pct=(a_f - a_sp) / a_sp * 100.0,
               a_f_unfilt=a_fu, os_unfilt_pct=os_u, settle_unfilt_ms=st_u, steady_gap_unfilt_pct=(a_fu - a_sp) / a_sp * 100.0,
               peak_filt=float(np.max(y_f[(tg >= t_rs) & (tg < t_end)])))
    if t_att is not None:
        ta = np.asarray(t_att, float); th = np.asarray(tilt_deg, float)
        mm = (ta >= t_rs) & (ta < t_end)
        out.update(tilt_peak_deg=float(np.max(th[mm])), tilt_mean_deg=float(np.mean(th[mm])))
    out["pass"] = bool(os_f <= OS_LIM and st_f is not None and st_f <= SETTLE_LIM_MS)
    return out


def _steps_json(path):
    p = os.path.join(path, "steps.json")
    return json.load(open(p)) if os.path.exists(p) else None


def score_run_shaped(path, cg=CG_OFFSET):
    from pyulog import ULog
    ul = ULog(os.path.join(path, "flight.ulg"), ["trajectory_setpoint", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth"])
    sp = ul.get_dataset("trajectory_setpoint").data
    gt = ul.get_dataset("vehicle_local_position_groundtruth").data
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    qx, qy = q["q[1]"], q["q[2]"]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (qx ** 2 + qy ** 2), -1, 1)))
    gx, gy = _truth_at(gt, q, cg)
    r = score_arrays_shaped(sp["timestamp"], sp["acceleration[0]"], sp["acceleration[1]"], gt["timestamp"], gx, gy, q["timestamp"], tilt)
    r["run"] = os.path.basename(os.path.normpath(path))
    sj = _steps_json(path)
    if sj and "jerk_m_s3" in sj:
        r["sched_jerk_m_s3"] = sj["jerk_m_s3"]; r["sched_ramp_start_s"] = sj.get("t_ramp_start_sched_s"); r["sched_ramp_end_s"] = sj.get("t_ramp_end_sched_s")
    return r


def table_shaped(rows):
    print("run | a_sp | jerk | ramp ms | a_f | OS%f | settle_f ms | gap % (a_f-a_sp)/a_sp | OS%u | settle_u ms | gap_u % | tilt pk/mean deg | PASS")
    for r in rows:
        print(f"{r['run']} | {r['a_sp']:.3f} | {r['jerk_logged']:.2f} | {r['ramp_ms']:.0f} | {r['a_f']:.3f} | {r['os_filt_pct']:.2f} | {_fmt(r['settle_filt_ms'])} | "
              f"{r['steady_gap_pct']:.2f} | {r['os_unfilt_pct']:.2f} | {_fmt(r['settle_unfilt_ms'])} | {r['steady_gap_unfilt_pct']:.2f} | "
              f"{r.get('tilt_peak_deg', float('nan')):.1f}/{r.get('tilt_mean_deg', float('nan')):.1f} | {'PASS' if r['pass'] else 'FAIL'}")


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


def _synth_shaped(resp, t_ramp=0.65, noise=0.0, seed=0):
    """Shaped step: setpoint along NED -x, 0 until 10 s, ramp 0 -> A over t_ramp (constant jerk A/t_ramp, 5 ms setpoint samples, the ramp end
    on a sample), hold A until t_re + 1.5 s, release. resp(t, J, Tr) = ideal truth acceleration for t since the ramp start (m/s2, before release);
    after the release the truth decays (tau 50 ms). Irregular ~800 Hz truth with dropouts. Returns arrays + (A, t_re_s)."""
    A = 9.80665 * math.tan(math.radians(15)); J = A / t_ramp
    rng = np.random.default_rng(seed)
    ts = np.round(np.arange(5.0, 15.0, 0.005), 3)
    t_re = 10.0 + t_ramp; t_rel = t_re + 1.5
    sp = np.where(ts < 10.0, 0.0, np.where(ts < t_re - 1e-9, J * (ts - 10.0), np.where(ts < t_rel - 1e-9, A, 0.0)))
    tg = np.arange(5.0, 15.0, 0.00125)
    tg = tg[rng.random(len(tg)) > 0.05]
    y = np.where(tg >= 10.0, resp(np.clip(tg - 10.0, 0, None), J, t_ramp), 0.0)
    y = np.where(tg >= t_rel + 0.05, y * np.exp(-(tg - t_rel - 0.05) * 20), y) + noise * rng.standard_normal(len(tg))
    return ts * 1e6, -sp, 0 * sp, tg * 1e6, -y, 0 * y, A, t_re


def _lag_ramp(tau, gain=1.0):
    """First-order lag response to ramp (constant jerk J up to Tr) then hold at J*Tr."""
    def f(t, J, Tr):
        r1 = J * (t - tau * (1 - np.exp(-t / tau)))
        yr = J * (Tr - tau * (1 - math.exp(-Tr / tau)))
        r2 = J * Tr - (J * Tr - yr) * np.exp(-(t - Tr) / tau)
        return gain * np.where(t < Tr, r1, r2)
    return f


def _second_ramp(zeta, wn):
    """Second-order response to ramp then hold = J (R(t) - R(t - Tr)), R = integral of the unit step response (fine-grid cumulative sum)."""
    step = _second(zeta, wn)
    def f(t, J, Tr):
        tf = np.arange(0.0, 15.0, 1e-4)
        R = np.concatenate([[0.0], np.cumsum(0.5 * (step(tf[1:]) + step(tf[:-1])) * 1e-4)])
        Rt = lambda x: np.interp(x, tf, R, left=0.0)
        return J * (Rt(t) - Rt(t - Tr))
    return f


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
    # ---- shaped mode (D-OWNER-STEPRP-SHAPED). Known answers: lag tau 50 ms, ramp 0.65 s, J = A/0.65 -> deficit at ramp end Jtau(1-e^(-Tr/tau)),
    # settle (vs the final value, which equals A) = tau ln(deficit / (0.02 A)).
    tau, Tr = 0.05, 0.65
    A0 = 9.80665 * math.tan(math.radians(15)); J0 = A0 / Tr
    st_true = tau * math.log(J0 * tau * (1 - math.exp(-Tr / tau)) / (0.02 * A0)) * 1e3
    sy = _synth_shaped(_lag_ramp(tau), Tr)
    r = score_arrays_shaped(*sy[:6])
    chk("sh_clean", r["pass"] and abs(r["t_re_us"] - sy[7] * 1e6) < 1 and abs(r["a_sp"] - sy[6]) < 1e-4 and abs(r["jerk_logged"] - J0) < 0.02 and r["os_unfilt_pct"] == 0.0
        and abs(r["settle_unfilt_ms"] - st_true) < 3 and 0 <= r["settle_filt_ms"] - st_true < 25 and abs(r["steady_gap_pct"]) < 0.05,
        f"t_re {(r['t_re_us'] - sy[7] * 1e6):+.0f} us, jerk {r['jerk_logged']:.3f} (true {J0:.3f}), settle_u {_fmt(r['settle_unfilt_ms'])} (true {st_true:.1f}), settle_f {_fmt(r['settle_filt_ms'])}, "
        f"OS_f {r['os_filt_pct']:.2f}, gap {r['steady_gap_pct']:.3f}")
    # overshoot: 2nd order zeta 0.2, wn 25 driven by a 0.33 s ramp (jerk 8); known overshoot = fine-grid max of the analytic ramp response vs A
    resp = _second_ramp(0.2, 25.0); Tr2 = 0.33
    tf = np.arange(0.0, Tr2 + 1.5, 1e-4)
    os_true = max(0.0, (float(np.max(resp(tf, A0 / Tr2, Tr2))) - A0) / A0 * 100.0)
    r = score_arrays_shaped(*_synth_shaped(resp, Tr2)[:6])
    chk("sh_os", (not r["pass"]) and abs(r["os_unfilt_pct"] - os_true) < 0.3 and r["os_filt_pct"] > 5.0 and os_true > 8.0,
        f"OS_u {r['os_unfilt_pct']:.2f} (true {os_true:.2f}) OS_f {r['os_filt_pct']:.2f} settle_f {_fmt(r['settle_filt_ms'])} FAIL expected")
    # drag-like steady gap: truth settles at 94 % of A. Against a_f (the gate) it settles at the same time as the clean case and passes;
    # against a_sp it would never settle.
    sy = _synth_shaped(_lag_ramp(tau, 0.94), Tr)
    r = score_arrays_shaped(*sy[:6])
    chk("sh_gap", r["pass"] and abs(r["steady_gap_pct"] + 6.0) < 0.1 and r["os_filt_pct"] == 0.0 and abs(r["settle_unfilt_ms"] - st_true) < 3
        and r["settle_filt_ms"] is not None and r["settle_filt_ms"] < 450 and abs(r["a_f"] - 0.94 * A0) < 1e-3,
        f"gap {r['steady_gap_pct']:.2f} a_f {r['a_f']:.4f} (0.94A {0.94 * A0:.4f}) settle_u {_fmt(r['settle_unfilt_ms'])} (true {st_true:.1f}) settle_f {_fmt(r['settle_filt_ms'])} PASS expected")
    # slow response (tau 250 ms): analytic response, known settle = last fine-grid instant outside a_f +- 2 % (a_f = analytic mean over [Tr+1, Tr+1.5]) -> FAIL by settle only
    f2 = _lag_ramp(0.25); tf = np.arange(Tr, Tr + 1.5, 1e-4); yy = f2(tf, J0, Tr)
    a_f2 = float(np.mean(yy[tf >= Tr + 1.0])); st2 = (tf[np.nonzero(np.abs(yy - a_f2) > 0.02 * a_f2)[0][-1]] + 1e-4 - Tr) * 1e3
    r = score_arrays_shaped(*_synth_shaped(f2, Tr)[:6])
    chk("sh_slow", (not r["pass"]) and r["os_unfilt_pct"] == 0.0 and abs(r["settle_unfilt_ms"] - st2) < 5 and r["settle_filt_ms"] > 450,
        f"settle_u {_fmt(r['settle_unfilt_ms'])} (true {st2:.0f}) settle_f {_fmt(r['settle_filt_ms'])} FAIL expected")
    # jerk 8 ramp (0.328 s, ramp end on a sample grid: 0.33 s) and noise: filtered passes, t_re / a_sp unchanged
    r = score_arrays_shaped(*_synth_shaped(_lag_ramp(tau), 0.33, noise=0.08, seed=3)[:6])
    chk("sh_noise", r["pass"] and abs(r["jerk_logged"] - A0 / 0.33) < 0.05 and abs(r["ramp_ms"] - 330) < 10.1, f"jerk {r['jerk_logged']:.2f} ramp {r['ramp_ms']:.0f} ms OS_f {r['os_filt_pct']:.2f} settle_f {_fmt(r['settle_filt_ms'])}")
    # centre of gravity: CG motion = known shaped response along NED -x, body pitching with it, truth given at the origin 65 mm below the CG
    dt, r_cg, Tr = 0.00125, CG_OFFSET, 0.65
    tf = np.arange(5.0, 15.0, dt)
    a_cg = _second_ramp(0.1, 18.0)(np.clip(tf - 10.0, 0, None), A0 / Tr, Tr) * (tf >= 10.0)
    th = np.arctan(a_cg / 9.80665)                                  # nose up accelerates toward -x
    p_cg = -np.cumsum(np.cumsum(a_cg) * dt) * dt
    p_org = p_cg - np.sin(th) * r_cg[2]                             # origin = CG - R_y(th) r, x component
    diff2 = lambda p: np.concatenate([[0, 0], np.diff(p, 2) / dt ** 2])   # backward differences, as GZBridge
    keep = np.nonzero(np.random.default_rng(1).random(len(tf)) > 0.05)[0]   # logger dropouts
    keep = np.sort(np.concatenate([keep, keep[::500]]))             # and repeated timestamps
    q = np.column_stack([np.cos(th / 2), 0 * th, np.sin(th / 2), 0 * th])
    gt = dict(timestamp=tf[keep] * 1e6, ax=diff2(p_org)[keep], ay=0 * tf[keep])
    qd = {"timestamp": tf * 1e6, **{f"q[{i}]": q[:, i] for i in range(4)}}
    sp = _synth_shaped(_lag_ramp(tau), Tr)[:3]
    ref = score_arrays_shaped(*sp, gt["timestamp"], diff2(p_cg)[keep], 0 * tf[keep])
    at_cg = score_arrays_shaped(*sp, gt["timestamp"], *_truth_at(gt, qd, r_cg))
    at_org = score_arrays_shaped(*sp, gt["timestamp"], *_truth_at(gt, qd, (0, 0, 0)))
    chk("cg", ref["os_filt_pct"] > OS_LIM and abs(at_cg["os_filt_pct"] - ref["os_filt_pct"]) < 0.1 and abs(at_org["os_filt_pct"] - ref["os_filt_pct"]) > 2.0,
        f"OS_f CG truth {ref['os_filt_pct']:.2f}, with offset {at_cg['os_filt_pct']:.2f}, origin {at_org['os_filt_pct']:.2f}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json-dir", default=None, help="also write <run>.json here (default: <run_dir>/step_score.json only)")
    ap.add_argument("--shaped", action="store_true", help="score as a shaped (jerk-limited ramp) acceleration step")
    ap.add_argument("--raw", action="store_true", help="score as a raw step (default unless steps.json has jerk_m_s3)")
    ap.add_argument("--cg-offset", nargs=3, type=float, default=list(CG_OFFSET), metavar=("X", "Y", "Z"),
                    help="scored point relative to the model origin, body FRD, m (default: centre of gravity 0 0 -0.065)")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    rows, srows = [], []
    for p in a.runs:
        sj = _steps_json(p)
        shaped = a.shaped or (not a.raw and bool(sj) and "jerk_m_s3" in sj)
        r = score_run_shaped(p, a.cg_offset) if shaped else score_run(p, a.cg_offset)
        if any(a.cg_offset):
            r["cg_offset_frd_m"] = a.cg_offset
        (srows if shaped else rows).append(r)
        json.dump(r, open(os.path.join(p, "step_score.json"), "w"), indent=1)
        if a.json_dir:
            os.makedirs(a.json_dir, exist_ok=True)
            json.dump(r, open(os.path.join(a.json_dir, r["run"] + ".json"), "w"), indent=1)
    print(f"scored point: {'centre of gravity / offset point' if any(a.cg_offset) else 'model origin'}, r = {tuple(a.cg_offset)} m body FRD from the model origin")
    if rows:
        table(rows)
    if srows:
        table_shaped(srows)
