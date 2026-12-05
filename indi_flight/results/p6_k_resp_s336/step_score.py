#!/usr/bin/env python3
"""S336 G2.STEP_RP scorer (INDI mode acceleration step). PRE-TEST: not yet second-keyed.

  python3 -I step_score.py FLIGHT_DIR [FLIGHT_DIR ...]      (flight.ulg + steps.json)   |   python3 -I step_score.py --selftest

Definitions follow GATES.md G2-STEP (S63 text), adapted to an acceleration-setpoint step (MODE_GATE_AMENDMENTS.md l.21):
  * t_on  = first logged trajectory_setpoint sample whose step-axis command angle atan(a/g) moved >= 50 % of the step from its
            median over the 1 s before (g2_step_metrics.find_crossing, imported unchanged); t_next = next crossing found the
            same way from t_on + 1 s (return); window [t_on, t_next - 50 ms) (g2_step_metrics MARGIN_US).
  * signal = simulator ground-truth tilt about the step axis (vehicle_attitude_groundtruth, ZYX Euler roll or pitch, deg),
            relative to its median over the 1 s before t_on, sign so that the step is positive.
  * final value = mean over the last FINAL_S (0.4 s) of the window (v1 took the setpoint level; here the command is an
            acceleration, so the final tilt is measured).
  * overshoot % = max(0, (max e - final) / final * 100) over the window; 2 % settle = time from t_on after which |e - final|
            stays <= 0.02 final to the window end (g2_step_metrics._settle_ms, imported unchanged); rise 10-90 % reported.
  * pass = overshoot <= 5 % and settle <= 450 ms (roll, pitch).
Extras reported: peak tilt, the tilt implied by the command (atan(a/g)), final tilt, heading at t_on, window length.
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import g2_step_metrics as g2   # read only

G = 9.80665
FINAL_S = 0.4
EARLY_FIN_S, EARLY_END_S = 0.6, 0.8
OS_LIM, SETTLE_LIM_MS = 5.0, 450.0


def score(t_sp, a_sp, t_tr, tr_deg, nominal_deg=15.0, t_from_us=0.0):
    """t_sp [us], a_sp [m/s2] step-axis acceleration command; t_tr [us], tr_deg truth tilt about the axis [deg]."""
    cmd = np.degrees(np.arctan(np.asarray(a_sp, float) / G))
    s = g2.find_steps(t_sp, cmd, nominal_deg, t_from_us)
    t_on, t_next = s["t_on"], s["t_next"]
    t_end = (t_next - g2.MARGIN_US) if t_next is not None else float(t_tr[-1])
    t_tr = np.asarray(t_tr, float); tr = np.asarray(tr_deg, float)
    pre = (t_tr >= t_on - g2.PRE_US) & (t_tr < t_on)
    base = float(np.median(tr[pre]))
    sign = 1.0 if s["step"] >= 0 else -1.0
    m = (t_tr >= t_on) & (t_tr < t_end)
    te, e = t_tr[m], sign * (tr[m] - base)
    fin = (te >= t_end - FINAL_S * 1e6)
    final = float(np.mean(e[fin]))
    out = dict(t_on_us=int(t_on), window_ms=(t_end - t_on) / 1e3, cmd_deg=abs(s["step"]), peak_deg=float(np.max(e)), final_deg=final,
               pre_base_deg=base, os_pct=g2._os_pct(e, final), settle_ms=g2._settle_ms(te, e, final, t_on), rise_ms=g2._rise_ms(te, e, final))
    # REPORTED ONLY (not the gate): early-plateau variant. The tilt keeps creeping up during a 1.5 s acceleration hold (outer accel loop
    # integrating the shortfall caused by drag), so the last-0.4 s final value is not a settled value. Here final = mean tilt over
    # [t_on + 0.6, t_on + 0.8) s and the window is [t_on, t_on + 0.8 s).
    m2 = (t_tr >= t_on) & (t_tr < t_on + EARLY_END_S * 1e6)
    te2, e2 = t_tr[m2], sign * (tr[m2] - base)
    f2 = float(np.mean(e2[te2 >= t_on + EARLY_FIN_S * 1e6]))
    out.update(early_final_deg=f2, early_peak_deg=float(np.max(e2)), early_os_pct=g2._os_pct(e2, f2), early_settle_ms=g2._settle_ms(te2, e2, f2, t_on))
    out["pass"] = bool(out["os_pct"] <= OS_LIM and not math.isnan(out["settle_ms"]) and out["settle_ms"] <= SETTLE_LIM_MS)
    return out


def score_flight(path):
    from pyulog import ULog
    st = json.load(open(os.path.join(path, "steps.json")))
    ax = st["axis"]
    ul = ULog(os.path.join(path, "flight.ulg"), ["trajectory_setpoint", "vehicle_attitude_groundtruth"])
    d = ul.get_dataset("trajectory_setpoint").data
    ned = np.array(st["a_ned_xy"]); ia = int(np.argmax(np.abs(ned)))   # NED axis carrying the step
    a = d["acceleration[%d]" % ia] * np.sign(ned[ia])   # command along the step direction, positive
    ok = np.isfinite(a)
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    qq = np.stack([q["q[%d]" % k] for k in range(4)], 1)
    r, p, y = g2.euler_zyx_deg(qq)
    tr = r if ax == "roll" else -p   # nose-down (forward acceleration) is negative Euler pitch
    t0 = st["window"][0] * 1e6
    res = score(d["timestamp"][ok], a[ok], q["timestamp"], tr, t_from_us=t0)
    res["heading_at_on_deg"] = float(np.interp(res["t_on_us"], q["timestamp"], y)); res["heading_assumed_deg"] = st["heading_deg_assumed"]
    res["t_on_minus_sched_ms"] = (res["t_on_us"] - st["t_on_sched_s"] * 1e6) / 1e3
    res.update(axis=ax, flight=path, tune=st["tune"], edges_logged_as_applied=st["edges_logged_as_applied"])
    return res


def selftest():
    """Known 2nd order: unit step response of wn^2/(s^2+2 z wn s+wn^2) scaled to 15 deg, step at t=3 s, return at 4.5 s."""
    ok = True
    for zeta, wn in ((0.7, 20.0), (0.5, 20.0), (1.0, 12.0), (0.9, 14.0)):
        t = np.arange(0, 8.0, 0.0015)
        ts = np.arange(0, 8.0, 0.02)
        t_on_true, hold = 3.0, 1.5
        a_sp = np.where((ts >= t_on_true) & (ts < t_on_true + hold), G * math.tan(math.radians(15)), 0.0)
        tau = np.clip(t - t_on_true, 0, None)
        wd = wn * math.sqrt(max(1 - zeta ** 2, 0)) if zeta < 1 else 0
        if zeta < 1:
            y = 1 - np.exp(-zeta * wn * tau) * (np.cos(wd * tau) + zeta * wn / wd * np.sin(wd * tau))
        else:
            y = 1 - np.exp(-wn * tau) * (1 + wn * tau)
        y = np.where(t >= t_on_true, y, 0.0) * 15.0 + 2.0   # 2 deg pre-step offset must be removed
        y = np.where(t >= t_on_true + hold, 2.0, y)           # return (not scored)
        r = score(ts * 1e6, a_sp, t * 1e6, y, t_from_us=1e6)
        os_true = math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2)) * 100 if zeta < 1 else 0.0
        tt = np.arange(0, 1.45, 1e-5)   # independent brute-force 2 % settle on a fine grid of the analytic response
        yy = (1 - np.exp(-zeta * wn * tt) * (np.cos(wd * tt) + zeta * wn / wd * np.sin(wd * tt))) if zeta < 1 else 1 - np.exp(-wn * tt) * (1 + wn * tt)
        bad = np.nonzero(np.abs(yy - 1) > 0.02)[0]
        st_true = tt[bad[-1]] * 1e3
        # onset convention: t_on is the first setpoint sample at/after the step, up to one 20 ms sample late, so the settle is
        # short by up to 20 ms against the true-time value; overshoot reads the 1.5 ms grid (up to ~0.1 % low)
        good = abs(r["os_pct"] - os_true) < 0.3 and (-1.5 < (st_true - r["settle_ms"]) < 21.5) and abs(r["final_deg"] - 15) < 0.05
        ok &= good
        print(f"zeta {zeta} wn {wn}: OS {r['os_pct']:.2f} (true {os_true:.2f}), settle {r['settle_ms']:.1f} ms (true {st_true:.1f}), "
              f"final {r['final_deg']:.3f}, peak {r['peak_deg']:.2f} -> {'ok' if good else 'MISMATCH'}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        sys.exit(selftest())
    rows = [score_flight(p) for p in sys.argv[1:]]
    for r in rows:
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
        json.dump(r, open(os.path.join(r["flight"], "step_score.json"), "w"), indent=1)
