#!/usr/bin/env python3
"""G2 acceleration-input cell scorer for the INDI flight mode (mc_indi_control), rows z and xy (S291).

Loop definition (MODE_GATE_AMENDMENTS.md rows 14-15, same convention as g2_key2_outer_s164.py / margins_est.py):
    d  = sim force disturbance / vehicle mass, NED, [m/s^2]   (disturbance.csv written by bench/disturbance.py)
    c  = commanded acceleration of the INDI position loop, NED, [m/s^2]
    x  = c + d (plant input as the loop sees it),  y = c,   L = -G_yd/G_xd = -c/(c+d)  per excited bin.

Sources of c (--c-source):
  status  indi_control_status.acceleration_setpoint[0..2]: NOT in IndiControlStatus.msg today (see G2ACC_KEY1.md);
          the scorer reads it as soon as the firmware publishes it and refuses cleanly until then.
  recon   offline replay of the stock PositionControl law that mc_indi_control runs (accel_only = true, I and D gains
          zero):  a_c = Kv (Kp (p_sp - p) + v_sp) - Kv v + a_sp, from vehicle_local_position (own timestamps) and a
          CONSTANT trajectory_setpoint. Gains from the MC_INDI_XY_P/XY_VP/Z_P/Z_VP values in the ulog parameters.
  auto    status if the field exists, else recon.

Frames: disturbance.csv force is the gz world frame (ENU, default.sdf world_frame_orientation ENU); NED = (fy, fx, -fz).
Times: d on disturbance.csv px4_time_s (= simulation time, CLOCK_OFFSET_S, --clock-offset), c on its own `timestamp`
[us] column; d is linearly interpolated onto the c timestamps (no zero-order hold of c; the ratio is formed on the c
sample times only).
Usage: g2_accel_cell.py run.ulg --axis z|x|y|auto|x,y [--dist-csv F --mass KG --Tp S --np 5 --rate-hz 800
       --latency-ms 0 --c-source auto --out-json F --out-md F]
"""
import argparse
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g2_key2_outer_s164 as K  # noqa: E402  (frf, margins, dft: reused unchanged)

AXES = {"x": 0, "y": 1, "z": 2}
GM_MIN_DB, PM_MIN_DEG = 6.0, 45.0
COH_NEAR = 0.9           # GATES G2 estimator: coherence >= 0.9 within one decade of each crossover
STATUS_FIELD = "acceleration_setpoint"


# ------------------------------------------------------------------ disturbance -> NED acceleration
def force_enu_to_ned(fx, fy, fz):
    """gz world (ENU: x East, y North, z Up) force -> NED (N = y, E = x, D = -z)."""
    return np.column_stack([np.asarray(fy, float), np.asarray(fx, float), -np.asarray(fz, float)])


def load_disturbance(path, mass, clock_offset=0.0):
    """disturbance.csv -> (t [s, ulog time base], a_ned [N,3] m/s^2)."""
    a = np.loadtxt(path, delimiter=",", skiprows=1)
    t = a[:, 1] + clock_offset                         # px4_time_s column, not sim_time_s
    return t, force_enu_to_ned(a[:, 2], a[:, 3], a[:, 4]) / mass


def find_mass(run_dir, override=None):
    """vehicle mass [kg]: --mass, else 'mass X kg' of disturbance.log (written by disturbance.py from the flown SDF)."""
    if override:
        return float(override), "--mass"
    p = os.path.join(run_dir, "disturbance.log")
    if os.path.exists(p):
        m = re.search(r"mass\s+([0-9.]+)\s*kg", open(p).read())
        if m:
            return float(m.group(1)), "disturbance.log"
    raise SystemExit("vehicle mass not found: pass --mass (disturbance.log has no 'mass X kg' line)")


# ------------------------------------------------------------------ commanded acceleration c
def recon_accel(t_lp, p, v, psp, vsp, asp, kp, kv):
    """Stock PositionControl (I = D = 0): a_c = kv*(kp*(psp-p) + vsp - v) + asp, all [N,3] NED, kp/kv length-3."""
    kp, kv = np.asarray(kp, float), np.asarray(kv, float)
    return kv[None, :] * (kp[None, :] * (psp[None, :] - p) + vsp[None, :] - v) + asp[None, :]


def read_ulog(path, c_source):
    from pyulog import ULog
    names = ["indi_control_status", "vehicle_local_position", "trajectory_setpoint", "sim_ground_truth"]
    ul = ULog(path, names)
    dd = {d.name: d.data for d in ul.data_list if d.multi_id == 0}
    params = dict(ul.initial_parameters)
    for ch in ul.changed_parameters:   # (timestamp, name, value): last value wins, enough for constant-gain runs
        params[ch[1]] = ch[2]
    return dd, params


def commanded_accel(dd, params, c_source, window=None):
    """-> (t_c [s], c [N,3] NED, info dict)."""
    st = dd.get("indi_control_status")
    has_field = st is not None and all(f"{STATUS_FIELD}[{i}]" in st for i in range(3))
    if c_source in ("status", "auto") and has_field:
        t = np.asarray(st["timestamp"], float) * 1e-6          # publish time; never timestamp_sample
        c = np.column_stack([np.asarray(st[f"{STATUS_FIELD}[{i}]"], float) for i in range(3)])
        return t, c, {"c_source": "status", "field": f"indi_control_status.{STATUS_FIELD}[3]"}
    if c_source == "status":
        raise SystemExit(f"indi_control_status has no {STATUS_FIELD}[3] field in this log (IndiControlStatus.msg does not "
                         "publish the commanded acceleration); use --c-source recon or add the field to the firmware")
    lp, ts = dd.get("vehicle_local_position"), dd.get("trajectory_setpoint")
    if lp is None or ts is None:
        raise SystemExit("recon needs vehicle_local_position and trajectory_setpoint in the log")
    sp = {k: np.column_stack([np.asarray(ts[f"{k}[{i}]"], float) for i in range(3)]) for k in ("position", "velocity", "acceleration")}
    if window is not None:     # the setpoint must be constant over the injection window only (take-off and entry move it)
        tw = np.asarray(ts["timestamp"], float) * 1e-6
        mw = (tw >= window[0] - 1.0) & (tw <= window[1] + 1.0)
        if not mw.any():
            raise SystemExit("no trajectory_setpoint sample in the injection window")
        sp = {k: v[mw] for k, v in sp.items()}
    sp = {k: np.nan_to_num(v, nan=0.0) for k, v in sp.items()}
    const = {k: float(np.max(np.ptp(v, axis=0))) for k, v in sp.items()}
    if max(const.values()) > 1e-3:
        raise SystemExit(f"recon needs a constant trajectory_setpoint over the log (spread {const}); the G2 hover cell holds one")
    gains = [params.get(n) for n in ("MC_INDI_XY_P", "MC_INDI_Z_P", "MC_INDI_XY_VP", "MC_INDI_Z_VP")]
    if any(g is None for g in gains):
        raise SystemExit("recon needs MC_INDI_XY_P, MC_INDI_Z_P, MC_INDI_XY_VP, MC_INDI_Z_VP in the log parameters")
    kp = [gains[0], gains[0], gains[1]]
    kv = [gains[2], gains[2], gains[3]]
    t = np.asarray(lp["timestamp"], float) * 1e-6
    p = np.column_stack([lp["x"], lp["y"], lp["z"]]).astype(float)
    v = np.column_stack([lp["vx"], lp["vy"], lp["vz"]]).astype(float)
    c = recon_accel(t, p, v, np.median(sp["position"], 0), np.median(sp["velocity"], 0), np.median(sp["acceleration"], 0), kp, kv)
    return t, c, {"c_source": "recon", "kp": kp, "kv": kv, "note": "stock-law replay, velocity clamps not modelled"}


# ------------------------------------------------------------------ the cell
def window_of(t_d, d_axis):
    nz = np.flatnonzero(np.abs(d_axis) > 1e-9)
    if nz.size < 10:
        raise SystemExit("no force disturbance on this axis")
    return t_d[nz[0]], t_d[nz[-1]]


def periodicity_residual(t_d, d, t0, Tp, np_):
    """rms(d(t+Tp) - d(t)) / rms(d) over the window; a multisine of period Tp gives ~0 (checks Tp and the injection)."""
    tt = t0 + np.linspace(0, (np_ - 1) * Tp, 2000, endpoint=False)
    a, b = np.interp(tt, t_d, d), np.interp(tt + Tp, t_d, d)
    return float(np.sqrt(np.mean((a - b) ** 2)) / max(np.sqrt(np.mean(a ** 2)), 1e-12))


def gain_ratio(t, d, x, a, Tp, np_):
    """G_ad/G_xd (period 2..np_) per excited bin: true NED acceleration over c + d. ~ +1 at low f when frame and sign are right."""
    t0 = t[0]
    nb = np.arange(int(np.floor(0.15 * Tp)), int(np.ceil(8.5 * Tp)) + 1)
    f = nb / Tp
    D, X, A = [], [], []
    for p in range(1, np_):
        m = (t >= t0 + p * Tp) & (t < t0 + (p + 1) * Tp)
        w = np.gradient(t[m])
        D.append(K.dft(t[m], d[m], f, w)[0]); X.append(K.dft(t[m], x[m], f, w)[0]); A.append(K.dft(t[m], a[m], f, w)[0])
    D, X, A = np.array(D), np.array(X), np.array(A)
    ex = (np.abs(D.mean(0)) > 0.1 * np.abs(D.mean(0)).max()) & (f >= K.FMIN - 1e-9) & (f <= K.FMAX + 1e-9)
    gxd = (X * D.conj()).sum(0)[ex] / (np.abs(D) ** 2).sum(0)[ex]
    gad = (A * D.conj()).sum(0)[ex] / (np.abs(D) ** 2).sum(0)[ex]
    return f[ex], gad / gxd


def score_cell(t_c, c_axis, t_d, d_axis, Tp=None, np_=5, rate_hz=800.0, latency_ms=0.0, fmin=0.2, fmax=8.0,
               gt=None):
    """One axis. t_c/c_axis: commanded acceleration series (own timestamps); t_d/d_axis: disturbance acceleration series.
    gt = (t_gt, a_gt_axis) optional ground-truth acceleration for the frame/sign plausibility line."""
    K.FMIN, K.FMAX, K.NP = fmin, fmax, np_
    t_a, t_b = window_of(t_d, d_axis)
    if Tp is None:
        Tp = (t_b - t_a) / np_
    res = {"Tp_s": Tp, "NP": np_, "window_s": [float(t_a), float(t_b)], "valid": True, "flags": []}
    res["periodicity_resid"] = periodicity_residual(t_d, d_axis, t_a, Tp, np_)
    if res["periodicity_resid"] > 0.05:
        res["flags"].append(f"d not periodic with Tp={Tp:.3f} s (residual {res['periodicity_resid']:.3f}): wrong Tp or NP")
    m = (t_c >= t_a) & (t_c < t_a + np_ * Tp)
    t, c = t_c[m], c_axis[m]
    if t.size < 50 or np.any(np.diff(t) <= 0):
        res["valid"] = False; res["flags"].append("c timestamps empty or not strictly increasing in the window")
        return res
    dt = np.diff(t)
    res["c_rate_hz"] = float(1.0 / np.median(dt)); res["c_max_gap_s"] = float(dt.max())
    if res["c_max_gap_s"] > 3.0 * np.median(dt):
        res["flags"].append(f"gap {dt.max() * 1e3:.1f} ms > 3 periods in c")
    if res["c_rate_hz"] < 8 * fmax:
        res["valid"] = False; res["flags"].append(f"c rate {res['c_rate_hz']:.1f} Hz < 8 x fmax: decimated topic, not scored")
    d = np.interp(t, t_d, d_axis)            # on the c sample times, linear (d is smooth); c is never held
    x = c + d
    f, L, cx, cy = K.frf(t, d, x, c, Tp)
    keep = (cx >= K.COH_MIN) & (cy >= K.COH_MIN)
    mg = K.margins(f[keep], L[keep])
    res.update(pm_deg=mg["pm"], gm_db=mg["gm"], plateau_gm_db=mg["pgm"], dm_s=mg["dm"], ms=mg["ms"],
               crossover_hz=[float(w) for w in mg["wc"]], phase_crossing_hz=[float(w) for w in mg["wpi"]],
               n_kept=int(keep.sum()), n_excited=int(len(f)))
    both = np.minimum(cx, cy)
    res["coherence"] = {"min_kept": float(both[keep].min()) if keep.any() else float("nan"),
                        "median_all": float(np.median(both)), "min_all": float(both.min())}
    # coherence >= 0.9 within one decade of each crossover (GATES G2 estimator rule); a miss makes the run invalid
    for fc in res["crossover_hz"] + res["phase_crossing_hz"]:
        near = (f >= fc / 10) & (f <= fc * 10)
        if not near.any() or both[near].min() < COH_NEAR:
            res["valid"] = False
            res["flags"].append(f"coherence < {COH_NEAR} within one decade of crossover {fc:.2f} Hz: re-fly, not a failure")
            break
    if not keep.any() or len(f[keep]) < 2:
        res["valid"] = False; res["flags"].append("no coherent bins")
    gm_eff = np.nanmin([mg["gm"], mg["pgm"]]) if not (np.isnan(mg["gm"]) and np.isnan(mg["pgm"])) else float("nan")
    dm_min = 2.0 / rate_hz + latency_ms * 1e-3
    res.update(gm_eff_db=float(gm_eff), dm_min_s=dm_min)
    ok_gm = np.isnan(gm_eff) or gm_eff >= GM_MIN_DB
    ok_pm = np.isnan(mg["pm"]) or mg["pm"] >= PM_MIN_DEG
    ok_dm = np.isnan(mg["dm"]) or mg["dm"] >= dm_min
    res["pass"] = bool(res["valid"] and ok_gm and ok_pm and ok_dm)
    res["checks"] = {"gm": bool(ok_gm), "pm": bool(ok_pm), "dm": bool(ok_dm),
                     "no_gain_crossover": bool(np.isnan(mg["pm"])), "no_phase_crossover": bool(np.isnan(mg["gm"]))}
    if gt is not None:
        t_g, a_g = gt
        mg_ = (t_g >= t_a) & (t_g < t_a + np_ * Tp)
        fr, r = gain_ratio(t_g[mg_], np.interp(t_g[mg_], t_d, d_axis), np.interp(t_g[mg_], t, c) + np.interp(t_g[mg_], t_d, d_axis),
                           a_g[mg_], Tp, np_)
        low = fr <= 1.0
        res["frame_check"] = {"median_re_a_over_x_below_1Hz": float(np.median(r[low].real)) if low.any() else float("nan"),
                              "expect": "about +1 (true acceleration follows c + d with the same sign and axis)"}
    return res


def gt_acceleration(dd):
    g = dd.get("sim_ground_truth")
    if g is None:
        return None
    t = np.asarray(g["timestamp"], float) * 1e-6
    v = np.column_stack([g["vx"], g["vy"], g["vz"]]).astype(float)
    return t, np.gradient(v, t, axis=0)


# ------------------------------------------------------------------ report
def fmt(v, p=2, s=1.0):
    return "NaN" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v * s:.{p}f}"


def markdown(name, out):
    md = [f"# G2 accel cell: {name}\n", f"c source: {out['c_info']}  |  mass {out['mass_kg']} kg ({out['mass_src']})\n",
          "| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | flags |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ax, r in out["axes"].items():
        if "pm_deg" not in r:
            md.append(f"| {ax} | {r['valid']} | no | | | | | | | | | {'; '.join(r['flags'])} |"); continue
        md.append(f"| {ax} | {r['valid']} | {'PASS' if r['pass'] else 'no'} | {fmt(r['pm_deg'])} | {fmt(r['gm_db'])} | {fmt(r['plateau_gm_db'])} | "
                  f"{fmt(r['gm_eff_db'])} | {fmt(r['dm_s'], 1, 1e3)} ({fmt(r['dm_min_s'], 1, 1e3)}) | "
                  f"{','.join(f'{x:.2f}' for x in r['crossover_hz']) or 'none'} | {r['n_kept']}/{r['n_excited']} | "
                  f"{fmt(r['coherence']['min_kept'], 3)} | {'; '.join(r['flags']) or '-'} |")
        if "frame_check" in r:
            md.append(f"|  | frame check vs sim_ground_truth: median Re(a_gt/(c+d)) below 1 Hz = {fmt(r['frame_check']['median_re_a_over_x_below_1Hz'])} (expect about +1) | | | | | | | | | | |")
    return "\n".join(md) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ulg")
    ap.add_argument("--axis", default="auto", help="z | x | y | x,y | auto (every axis with a disturbance)")
    ap.add_argument("--dist-csv", default=None)
    ap.add_argument("--mass", type=float, default=None)
    ap.add_argument("--clock-offset", type=float, default=0.0)
    ap.add_argument("--Tp", type=float, default=None, help="multisine period [s]; default = window / NP")
    ap.add_argument("--np", type=int, default=5)
    ap.add_argument("--fmin", type=float, default=0.2)
    ap.add_argument("--fmax", type=float, default=8.0)
    ap.add_argument("--rate-hz", type=float, default=800.0, help="controller rate for the delay-margin threshold (2 periods)")
    ap.add_argument("--latency-ms", type=float, default=0.0, help="telemetry latency added to the delay-margin threshold")
    ap.add_argument("--c-source", choices=("auto", "status", "recon"), default="auto")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    a = ap.parse_args(argv)
    run_dir = os.path.dirname(os.path.abspath(a.ulg))
    mass, msrc = find_mass(run_dir, a.mass)
    t_d, d_ned = load_disturbance(a.dist_csv or os.path.join(run_dir, "disturbance.csv"), mass, a.clock_offset)
    dd, params = read_ulog(a.ulg, a.c_source)
    nzr = np.flatnonzero(np.max(np.abs(d_ned), axis=1) > 1e-9)
    if nzr.size == 0:
        raise SystemExit("disturbance.csv has no force")
    t_c, c_ned, info = commanded_accel(dd, params, a.c_source, (t_d[nzr[0]], t_d[nzr[-1]]))
    gt = gt_acceleration(dd)
    axes = [k for k in "xyz" if np.max(np.abs(d_ned[:, AXES[k]])) > 1e-9] if a.axis == "auto" else a.axis.split(",")
    out = {"ulg": a.ulg, "mass_kg": mass, "mass_src": msrc, "c_info": info, "axes": {}}
    for ax in axes:
        i = AXES[ax]
        out["axes"][ax] = score_cell(t_c, c_ned[:, i], t_d, d_ned[:, i], a.Tp, a.np, a.rate_hz, a.latency_ms, a.fmin, a.fmax,
                                     None if gt is None else (gt[0], gt[1][:, i]))
    md = markdown(os.path.basename(a.ulg), out)
    if a.out_json:
        json.dump(out, open(a.out_json, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    if a.out_md:
        open(a.out_md, "w").write(md)
    print(md)
    return 0 if all(r.get("pass") for r in out["axes"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
