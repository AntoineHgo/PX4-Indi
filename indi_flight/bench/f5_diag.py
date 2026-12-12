#!/usr/bin/env python3
"""F5 (xy velocity-error integral) log diagnosis for one G3 draw: f5_diag.py LOG.ulg RUN.json [--span A B] [--step S]

Reconstructs, on the ulog time base (s since start_timestamp), around the fault event t0 (run.json g3_timeline.event_t0_us):
  err_truth  horizontal |sim_ground_truth xy - trajectory_setpoint xy| (what the item-5 scorer uses)
  err_est    same with the EKF position (vehicle_local_position)
  I_est      integral inferred as a_c - a_P: a_c = indi_control_status.acceleration_setpoint (xy; accel-only demand, = P-loop demand + integral),
             a_P = Kv*(vsp - v) + a_ff, vsp = Kp*(p_sp - p_est) + v_ff, EKF p and v, Kp = MC_INDI_XY_P, Kv = MC_INDI_XY_VP, NaN feed-forward = 0.
             vehicle_local_position_setpoint is NOT the INDI loop's setpoint (stock mc_pos_control publishes it, ~0 in INDI hover): not used.
             The integral state itself is not logged. Approximation: P-loop filtering/delay (MC_INDI_POS_LPF/DLY) ignored.
  I_rec      the same integral rebuilt from the velocity error (vx_sp - v) * gain * dt with the freeze rules, for cross-checking
  freeze     fraction of samples in the step where a freeze condition holds (allocator saturated flag, tilt limit, thrust limit)
Pure functions (rebuild_integral, window_stats) are unit-tested in tests/test_f5_diag.py.
"""
import argparse
import json
import sys

import numpy as np

XY_P, XY_VP = 0.6, 2.4  # MC_INDI_XY_P, MC_INDI_XY_VP (log initial_parameters)
GAIN = 0.2 * 2.4  # MC_INDI_XY_VI_Z x MC_INDI_XY_VP, 1/s^2
CLAMP = 1.0       # m/s^2, magnitude
MARGIN = 0.05     # kLimitMargin in IndiPositionLoop (checked against the worktree source, value assumed 0.05)


def rebuild_integral(t, verr, frozen, gain=GAIN, clamp=CLAMP, i0=(0.0, 0.0)):
    """t (n,), verr (n,2) velocity error m/s, frozen (n,) bool. Returns (n,2) integral after each sample (state updated with dt = t[k]-t[k-1],
    skipped while frozen or when verr is not finite), magnitude clamped to `clamp` with direction kept."""
    out = np.zeros((len(t), 2))
    s = np.array(i0, float)
    for k in range(1, len(t)):
        if not frozen[k] and np.isfinite(verr[k]).all():
            s = s + verr[k] * gain * (t[k] - t[k - 1])
            n = np.hypot(*s)
            if n > clamp:
                s = s * (clamp / n)
        out[k] = s
    return out


def simulate_step(b, gain=GAIN, clamp=CLAMP, tau_a=0.15, kp=XY_P, kv=XY_VP, dt=0.002, t_end=15.0):
    """1-D model of the xy loop after a disturbance step of b (m/s^2, the demand needed to hold position, the offset the accel loop leaves):
    v' = a_act - b, e' = v; a_act follows the demand a_c = kv*(-kp*e - v) + I through a first-order lag tau_a; I' = gain*(-kp*e - v), |I| <= clamp
    (1-D, so the clamp is a plain limit). Returns (t, e), e = position error along the axis (sign: opposite to the compensating demand; use abs).
    Modelling assumption only (accel loop = first-order lag, no delay), validated against the logs in DIAG.md."""
    n = int(t_end / dt)
    e = v = I = a = 0.0
    out = np.zeros(n)
    for k in range(n):
        vsp = -kp * e
        ac = kv * (vsp - v) + I
        a += (ac - a) * dt / tau_a
        v += (a - b) * dt
        e += v * dt
        I = float(np.clip(I + gain * (vsp - v) * dt, -clamp, clamp))
        out[k] = e
    return np.arange(n) * dt, out


def time_in_band(t, e, band=0.3):
    """Last time |e| exceeds band (the vehicle stays inside after it); 0 if never outside; (peak, t_peak, t_last_out)."""
    a = np.abs(e)
    out = np.flatnonzero(a > band)
    return float(a.max()), float(t[int(a.argmax())]), (float(t[out[-1]]) if out.size else 0.0)


def line_series(t, x_deg, win=4.0, step=1.0, band=(2.0, 40.0), ratio=20.0):
    """Per 4 s window (step 1 s), same maths as g3_checks.line_detector (Hann periodogram, peak in band, peak/median > ratio, RMS over peak +-2 bins):
    returns [(w0, f_peak, peak_over_median, rms_deg_s)]. x_deg must be uniform in t (resample first)."""
    from scipy.signal import periodogram
    fs = 1.0 / np.median(np.diff(t))
    n, st = int(round(win * fs)), int(round(step * fs))
    rows = []
    for s0 in range(0, len(x_deg) - n + 1, st):
        f, P = periodogram(x_deg[s0:s0 + n], fs, window="hann", detrend="constant", scaling="density")
        b = (f >= band[0]) & (f <= band[1])
        Pb = P[b]
        k = int(np.argmax(Pb))
        kk = np.flatnonzero(b)[k]
        rms = float(np.sqrt(np.sum(P[max(kk - 2, 0):kk + 3]) * (f[1] - f[0])))
        rows.append((float(t[s0]), float(f[b][k]), float(Pb[k] / np.median(Pb)), rms))
    return rows


def window_stats(t, y, a, b):
    m = (t >= a) & (t <= b) & np.isfinite(y)
    if not m.any():
        return None
    return float(np.mean(y[m])), float(np.max(y[m])), float(y[m][-1])


def _tb(u, name, fields):
    d = u.get_dataset(name).data
    k = "timestamp_sample" if "timestamp_sample" in d and name in ("sim_ground_truth",) else "timestamp"
    t = (d[k].astype(np.int64) - u.start_timestamp) * 1e-6
    return t, {f: np.asarray(d[f], float) for f in fields}


def load(log, rj):
    from pyulog import ULog
    u = ULog(log)
    tl = rj["g3_timeline"]
    c = lambda us: us * 1e-6 - u.start_timestamp * 1e-6
    ev = {"t0": c(tl["event_t0_us"]), "gust": c(tl["gust_us"]), "fault_us": c(rj["motor_fault"]["event_us"]),
          "wind_onset": c(rj["disturbance"]["onset_us"])}
    tt, g = _tb(u, "sim_ground_truth", ["x", "y", "vx", "vy"])
    ts, sp = _tb(u, "trajectory_setpoint", ["position[0]", "position[1]", "velocity[0]", "velocity[1]", "acceleration[0]", "acceleration[1]"])
    te, e = _tb(u, "vehicle_local_position", ["x", "y", "vx", "vy"])
    ti, st = _tb(u, "indi_control_status", ["acceleration_setpoint[0]", "acceleration_setpoint[1]", "acceleration_setpoint[2]", "saturated",
                                              "thrust_unachieved", "thrust_measured", "motor_command[0]", "motor_command[1]", "motor_command[2]", "motor_command[3]"])
    tal, al = _tb(u, "control_allocator_status", ["unallocated_torque[0]", "unallocated_torque[1]", "unallocated_torque[2]", "unallocated_thrust[2]"]
                  + [f"actuator_saturation[{i}]" for i in range(4)] + ["torque_setpoint_achieved", "thrust_setpoint_achieved"])
    return dict(ev=ev, tt=tt, g=g, ts=ts, sp=sp, te=te, e=e, ti=ti, st=st, tal=tal, al=al)


def analyse(D, step=1.0, span=(-3.0, 15.0)):
    ev = D["ev"]
    t0 = ev["t0"]
    grid = np.arange(t0 + span[0], t0 + span[1] + 1e-9, 0.01)
    i = lambda tx, y: np.interp(grid, tx, y)
    spx, spy = i(D["ts"], D["sp"]["position[0]"]), i(D["ts"], D["sp"]["position[1]"])
    spvx, spvy = i(D["ts"], D["sp"]["velocity[0]"]), i(D["ts"], D["sp"]["velocity[1]"])
    out = {"t": grid - t0}
    out["err_truth"] = np.hypot(i(D["tt"], D["g"]["x"]) - spx, i(D["tt"], D["g"]["y"]) - spy)
    out["err_est"] = np.hypot(i(D["te"], D["e"]["x"]) - spx, i(D["te"], D["e"]["y"]) - spy)
    out["ex_truth"] = i(D["tt"], D["g"]["x"]) - spx
    out["ey_truth"] = i(D["tt"], D["g"]["y"]) - spy
    out["ex_est"] = i(D["te"], D["e"]["x"]) - spx
    out["ey_est"] = i(D["te"], D["e"]["y"]) - spy
    z = lambda v: np.nan_to_num(v, nan=0.0)
    ffv = [z(i(D["ts"], D["sp"][f"velocity[{k}]"])) for k in range(2)]  # NaN in the log -> interpolation NaN -> 0
    ffa = [z(i(D["ts"], D["sp"][f"acceleration[{k}]"])) for k in range(2)]
    ev_ = [i(D["te"], D["e"]["vx"]), i(D["te"], D["e"]["vy"])]
    pe = [out["ex_est"], out["ey_est"]]
    vsp = [-XY_P * pe[k] + ffv[k] for k in range(2)]
    out["verr_x"], out["verr_y"] = (vsp[k] - ev_[k] for k in range(2))
    ac = [i(D["ti"], D["st"][f"acceleration_setpoint[{k}]"]) for k in range(2)]
    out["acx"], out["acy"] = ac
    out["Ix"], out["Iy"] = (ac[k] - (XY_VP * (vsp[k] - ev_[k]) + ffa[k]) for k in range(2))
    ver = np.stack([out["verr_x"], out["verr_y"]], axis=1)
    out["I_rec"] = rebuild_integral(grid, ver, np.zeros(len(grid), bool))
    out["I_rec_frozen"] = None
    out["sat_flag"] = np.interp(grid, D["ti"], D["st"]["saturated"]) > 0.5
    out["alloc_sat"] = np.zeros(len(grid))
    for k in range(4):
        out["alloc_sat"] += np.interp(grid, D["tal"], D["al"][f"actuator_saturation[{k}]"]) != 0
    out["torque_ok"] = np.interp(grid, D["tal"], D["al"]["torque_setpoint_achieved"]) > 0.5
    out["thrust_ok"] = np.interp(grid, D["tal"], D["al"]["thrust_setpoint_achieved"]) > 0.5
    ax, ay, az = ac[0], ac[1], i(D["ti"], D["st"]["acceleration_setpoint[2]"])
    out["tilt_deg"] = np.degrees(np.arctan2(np.hypot(ax, ay), 9.80665 - az))  # demand tilt from the horizontal accel and g - a_z (a_c has no gravity term)
    out["thrust_meas"] = i(D["ti"], D["st"]["thrust_measured"])
    return out


def summary(out, clamp=CLAMP, window=(0.0, 12.0)):
    """Numbers for DIAG.md from analyse(): peak/time of the truth xy error, last time it is outside 0.3 m inside `window`, first time |I_est|
    reaches the clamp, max |I_est - I_rec| (the unfrozen rebuild) over the window, the held demand |a_c| and the predicted error floor
    (|a_c| - clamp)/(Kp*Kv) when the clamp binds, the frozen-flag fractions."""
    t = out["t"]
    w = (t >= window[0]) & (t <= window[1])
    e = out["err_truth"]
    imag = np.hypot(out["Ix"], out["Iy"])
    irec = np.hypot(out["I_rec"][:, 0], out["I_rec"][:, 1])
    dI = np.hypot(out["Ix"] - out["I_rec"][:, 0], out["Iy"] - out["I_rec"][:, 1])
    out_idx = np.flatnonzero(w & (e > 0.3))
    hit = np.flatnonzero((t >= 0) & (imag >= 0.99 * clamp))
    late = (t >= window[1] - 2.0) & (t <= window[1])
    ac_late = float(np.hypot(out["acx"][late], out["acy"][late]).mean())
    return {"peak_m": float(e[w].max()), "t_peak_s": float(t[w][np.argmax(e[w])]),
            "last_out_of_0p3_s": float(t[out_idx[-1]]) if out_idx.size else 0.0,
            "t_clamp_s": float(t[hit[0]]) if hit.size else None,
            "max_dI_est_vs_rebuild": float(dI[w].max()), "a_c_late": ac_late,
            "floor_pred_m": max(0.0, (ac_late - clamp) / (XY_P * XY_VP)), "err_late_m": float(e[late].mean()),
            "frac_sat_flag": float(out["sat_flag"][w].mean()), "frac_alloc_sat": float((out["alloc_sat"][w] > 0).mean()),
            "frac_torque_unach": float((~out["torque_ok"][w]).mean()), "frac_thrust_unach": float((~out["thrust_ok"][w]).mean()),
            "tilt_demand_max_deg": float(out["tilt_deg"][w].max()), "est_minus_truth_max_m": float(np.abs(out["err_est"][w] - e[w]).max())}


def table(out, step=1.0, tmax=15.0):
    rows = []
    for a in np.arange(-2.0, tmax, step):
        m = (out["t"] >= a) & (out["t"] < a + step)
        if not m.any():
            continue
        rows.append(dict(t=a, et=out["err_truth"][m].mean(), ee=out["err_est"][m].mean(), exT=out["ex_truth"][m].mean(), eyT=out["ey_truth"][m].mean(),
                         Ix=out["Ix"][m].mean(), Iy=out["Iy"][m].mean(), Imag=np.hypot(out["Ix"][m], out["Iy"][m]).mean(),
                         Irec=np.hypot(out["I_rec"][m, 0], out["I_rec"][m, 1]).mean(), acm=np.hypot(out["acx"][m], out["acy"][m]).mean(), vex=out["verr_x"][m].mean(), vey=out["verr_y"][m].mean(),
                         tilt=out["tilt_deg"][m].max(), sat=out["sat_flag"][m].mean(), asat=(out["alloc_sat"][m] > 0).mean(),
                         tq=(~out["torque_ok"][m]).mean(), th=(~out["thrust_ok"][m]).mean()))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("run_json")
    ap.add_argument("--step", type=float, default=1.0)
    ap.add_argument("--tmax", type=float, default=15.0)
    a = ap.parse_args()
    rj = json.load(open(a.run_json))
    D = load(a.log, rj)
    out = analyse(D)
    print("events (ulog s):", {k: round(v, 3) for k, v in D["ev"].items()})
    hdr = "t_rel  err_truth err_est  ex_T   ey_T  | Ix     Iy  |I_est| |I_rec| |a_c| | vErr_x vErr_y | tilt_max sat_flag alloc_sat torque_unach thrust_unach"
    print(hdr)
    for r in table(out, a.step, a.tmax):
        print(f"{r['t']:5.1f} {r['et']:8.3f} {r['ee']:8.3f} {r['exT']:6.2f} {r['eyT']:6.2f} | {r['Ix']:6.3f} {r['Iy']:6.3f} {r['Imag']:6.3f} {r['Irec']:6.3f} {r['acm']:6.3f} | {r['vex']:6.3f} {r['vey']:6.3f} | "
              f"{r['tilt']:6.1f} {r['sat']:6.2f} {r['asat']:6.2f} {r['tq']:6.2f} {r['th']:6.2f}")
    print("summary:", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in summary(out).items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
