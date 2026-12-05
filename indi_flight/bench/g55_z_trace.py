#!/usr/bin/env python3
"""S315 z-sine trace for the G5.5 o5/o6 runs. usage: g55_z_trace.py RUN_DIR [RUN_DIR ...] [--csv OUT.csv]
Compares over the 'traj' segment: analytic reference (rs.traj_pos from run.json), logged trajectory_setpoint z/vz/az, setpoint the
position loop passes on (vehicle_local_position_setpoint), estimated z, truth z, INDI commanded/measured vertical acceleration,
collective thrust and saturation flags. Prints RMS of each pair and a least-squares sine fit (gain, phase lag) at the reference
frequency, and the thrust / saturation statistics. Truth = vehicle_local_position_groundtruth (as metrics.truth_local_position)."""
import json, sys, math
import numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import run_scenario as rs
from pyulog import ULog


def load(d):
    run = json.load(open(d + "/run.json")); u = ULog(d + "/flight.ulg")
    ds = lambda n: next((x.data for x in u.data_list if x.name == n and len(x.data["timestamp"])), None)
    return run, ds


def fit(t, y, w):
    """y ~ c + a sin(wt) + b cos(wt) -> (offset, amplitude, phase of sine as y = A sin(wt + ph))"""
    M = np.c_[np.ones_like(t), np.sin(w * t), np.cos(w * t)]
    c, a, b = np.linalg.lstsq(M, y, rcond=None)[0]
    return c, math.hypot(a, b), math.atan2(b, a)


def rms(x): return float(np.sqrt(np.mean(np.square(x))))


def analyse(d):
    run, ds = load(d)
    tr = run["trajectory"]; t0 = tr["t0_us"] * 1e-6; dur = tr["dur_s"]; hold = run["hold_pos_ned"]
    # cruise window: skip the ramp-in/out (ramp_s each), whole laps only
    w = tr["w"]; rp = tr["ramp_s"]
    t_cr = (t0 + rp + 1.0, t0 + rp + 13.0)   # 12 s = 3 sine periods at w = pi/2 (only valid for whole periods)
    out = {"run": d.rstrip("/").split("/")[-1], "w": w, "amp": tr["amps"][0] if "amps" in tr else tr.get("z_amp")}
    # traj_phase of rs advances w*(t - rp) + w*rp/2 -> the sine has a constant phase lag vs w*t; compute reference analytically instead
    gt = ds("vehicle_local_position_groundtruth"); est = ds("vehicle_local_position"); sp = ds("trajectory_setpoint")
    lsp = ds("vehicle_local_position_setpoint"); ics = ds("indi_control_status")
    T = lambda x: x["timestamp"] * 1e-6
    tg = T(gt); m = (tg >= t0) & (tg <= t0 + dur)
    grid = np.arange(t0 + 0.0, t0 + dur, 0.01)
    ref = np.array([hold[2] + rs.traj_pos(tr, rs.traj_phase(tr, t - t0))[2] for t in grid])
    ref_v = np.array([rs.traj_pva(tr, t - t0)[1][2] for t in grid]); ref_a = np.array([rs.traj_pva(tr, t - t0)[2][2] for t in grid])
    I = lambda x, k: np.interp(grid, T(x), x[k])
    z_gt, z_est = I(gt, "z"), I(est, "z")
    z_sp, vz_sp, az_sp = I(sp, "position[2]"), I(sp, "velocity[2]"), I(sp, "acceleration[2]")
    cr = (grid >= t_cr[0]) & (grid <= t_cr[1])
    out["rms_all"] = {"truth-ref": rms(z_gt - ref), "est-ref": rms(z_est - ref), "sp-ref": rms(z_sp - ref), "truth-est": rms(z_gt - z_est)}
    out["rms_cruise"] = {"truth-ref": rms((z_gt - ref)[cr]), "est-ref": rms((z_est - ref)[cr]), "sp-ref": rms((z_sp - ref)[cr]),
                          "truth-est": rms((z_gt - z_est)[cr]), "ref(no offset)": rms((ref - hold[2])[cr])}
    # sine fits in the cruise window about hold
    tt = grid[cr] - t0
    out["fit"] = {}
    for n, y in (("ref", ref), ("sp", z_sp), ("truth", z_gt), ("est", z_est)):
        c, A, ph = fit(tt, y[cr] - hold[2], w); out["fit"][n] = {"offset": c, "amp": A, "phase_rad": ph}
    out["fit_truth_vs_ref"] = {"gain": out["fit"]["truth"]["amp"] / out["fit"]["ref"]["amp"],
                                "lag_s": (out["fit"]["ref"]["phase_rad"] - out["fit"]["truth"]["phase_rad"]) / w}
    if lsp is not None:
        tl = T(lsp); ml = (tl >= t_cr[0]) & (tl <= t_cr[1])
        out["local_sp_z_minus_traj_sp_rms"] = rms(np.interp(tl[ml], T(sp), sp["position[2]"]) - lsp["z"][ml])
        out["local_sp_vz_minus_traj_sp_rms"] = rms(np.interp(tl[ml], T(sp), sp["velocity[2]"]) - lsp["vz"][ml])
    if ics is not None:
        ti = T(ics); mi = (ti >= t_cr[0]) & (ti <= t_cr[1])
        a_c = ics["acceleration_setpoint[2]"][mi]
        gz = np.interp(ti[mi], grid, ref_a)
        out["a_cmd_z"] = {"min": float(a_c.min()), "max": float(a_c.max()), "ref_a_min": float(ref_a[cr].min()), "ref_a_max": float(ref_a[cr].max())}
        out["thrust_measured"] = {"min": float(ics["thrust_measured"][mi].min()), "max": float(ics["thrust_measured"][mi].max())}
        out["saturated_frac"] = float(np.mean(ics["saturated"][mi] != 0)); out["thrust_unachieved_frac"] = float(np.mean(np.abs(ics["thrust_unachieved"][mi]) > 1e-3))
        mc = np.array([ics["motor_command[%d]" % i][mi] for i in range(4)])
        out["motor_command"] = {"min": float(mc.min()), "max": float(mc.max()), "frac_at_ge_0.98": float(np.mean(mc >= 0.98)), "frac_at_le_0.02": float(np.mean(mc <= 0.02))}
    # error split (cruise): error = offset + sine part (gain/phase) + residual; shares of the mean-square error
    e = (z_gt - ref)[cr]; tt = grid[cr] - t0
    c, A, ph = fit(tt, e, w); fe = c + A * np.sin(w * tt + ph)
    out["err_split_cruise"] = {"ms_total": float(np.mean(e ** 2)), "ms_offset": float(c ** 2), "ms_sine_at_w": float(np.mean((fe - c) ** 2)),
                               "ms_other": float(np.mean((e - fe) ** 2)), "offset_m": float(c), "sine_err_amp_m": float(A)}
    # vertical acceleration the thrust floor leaves downward: g (1 - thr_min / thr_hover); thr_hover = MPC_THR_HOVER / hover_thrust_estimate median
    par = ULog(d + "/flight.ulg").initial_parameters
    he = ds("hover_thrust_estimate"); thr_h = float(np.nanmedian(he["hover_thrust"])) if he is not None else float(par.get("MPC_THR_HOVER", float("nan")))
    thr_min = float(par.get("MC_INDI_THR_MIN", par.get("MPC_THR_MIN", float("nan")))) if run["controller"] == "indi" else float(par.get("MPC_THR_MIN", float("nan")))
    out["floor"] = {"hover_thrust_est_median": thr_h, "thr_min": thr_min, "a_down_avail_m_s2": 9.80665 * (1 - thr_min / thr_h),
                    "ref_a_down_peak_m_s2": float(ref_a[cr].max())}
    if ics is not None:
        thm = ics["thrust_measured"][mi]
        out["floor"]["frac_cruise_thrust_measured_at_floor"] = float(np.mean(thm <= thr_min + 0.002))
        # time the ref demands more downward accel than the floor leaves
        out["floor"]["frac_cruise_ref_a_above_avail"] = float(np.mean(ref_a[cr] > out["floor"]["a_down_avail_m_s2"]))
    vts = ds("vehicle_thrust_setpoint")
    if vts is not None and run["controller"] != "indi":
        tv = T(vts); mv = (tv >= t_cr[0]) & (tv <= t_cr[1]); thz = -vts["xyz[2]"][mv]
        out["pid_thrust_sp"] = {"min": float(thz.min()), "max": float(thz.max())}
    return out, dict(grid=grid, ref=ref, z_sp=z_sp, vz_sp=vz_sp, az_sp=az_sp, z_est=z_est, z_gt=z_gt, ref_v=ref_v, ref_a=ref_a)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    csv = sys.argv[sys.argv.index("--csv") + 1] if "--csv" in sys.argv else None
    if csv: args = [a for a in args if a != csv]
    for d in args:
        o, tr = analyse(d)
        print(json.dumps(o, indent=1, default=float))
        if csv:
            np.savetxt(csv, np.c_[[tr[k] for k in tr]].T, delimiter=",", header=",".join(tr), comments="")
