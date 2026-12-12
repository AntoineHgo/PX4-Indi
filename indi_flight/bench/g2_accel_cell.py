#!/usr/bin/env python3
"""G2 acceleration-input cell scorer for the INDI flight mode (mc_indi_control), rows z and xy (S291, fixed S295).

Loop definition (MODE_GATE_AMENDMENTS.md rows 14-15; estimator D-G2ACC-EST in DECISIONS.md, key 2 B1):
    d = sim force disturbance / vehicle mass, NED [m/s^2] (disturbance.csv of bench/disturbance.py), enters at the plant,
    c = commanded acceleration of the INDI position loop (indi_control_status.acceleration_setpoint, NED),
    a = measured vehicle acceleration, NED, gravity removed.
The INDI acceleration law cancels d up to its measurement filter (a = T c + (1 - T) d, T = c -> a response), so
`-c/(c+d)` is NOT the loop. With c = -F a, the loop gain is L = F T = -c (a - d) / (a (c - d)), formed per excited bin
from the period-averaged FRFs G_cd = c/d and G_ad = a/d:   L = -G_cd (G_ad - 1) / (G_ad (G_cd - 1)).
Cross-check per bin: -G_cd/G_ad against F(s) = Kv (Kp + s) / s^2 from the logged MC_INDI gains (stock P-PI law,
accel_only, I = D = 0); a per-bin breach of XCHK_MAG_DB/PHASE_DEG is reported
(must be explained in ANOMALIES.md); the run is INVALID only if PM or GM of F_model*T_est differ from the measured by more than
XCHK_PM_DEG / XCHK_GM_DB (D-OWNER-Q61).

a source (real log): vehicle_acceleration.xyz (body specific force, 266.7 Hz in the pre-test log, filtered by the sensors
module 2nd-order Butterworth at IMU_ACCEL_CUTOFF, sample-time stamped) rotated to NED with vehicle_attitude.q, gravity is a
constant offset and drops out at the excited (non-DC) bins. The filter response is divided out per bin. No acceleration is
logged by the simulator (sim_ground_truth has velocity only, vehicle_local_position_groundtruth ax/ay/az are noisy), and a
difference of a velocity is never used.

Verdict rules (INVALID = re-fly or fix, never a pass):
  - fewer than 3 periods: refused (SystemExit); no gain crossover in the excited band: INVALID;
  - no phase crossover in the band: GM reported as "> X dB" (X = -20 log10 max|L| over the top octave of the band) and accepted
    only if PM and DM exist and X >= 6 dB, else INVALID;
  - run-validity conditions of GATES G2 available on the log (run_validity()): each failing one makes the run INVALID.
Frames: disturbance.csv force is the gz world frame (ENU); NED = (fy, fx, -fz).
Usage: g2_accel_cell.py run.ulg --axis z|x|y|auto|x,y --Tp S [--dist-csv F --mass KG --np 5 --rate-hz 800
       --latency-ms 0 --c-source status|recon|pid --out-json F --out-md F]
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
COH_NEAR = 0.9           # GATES G2 estimator: coherence >= 0.9 within one decade of each crossover (lines below are dropped)
NEAR_DECADE = 1.0        # that window: |log10(f/fc)| <= 1, as bench/margins_est.py (GATES estimator)
COUNT_HALF_DECADE = 0.5  # D-AUTO-B-G2ACCELZ validity window fc/sqrt(10)..fc*sqrt(10)
MIN_SIDE_LINES = 2       # coherent kept lines needed on each side of crossover inside that window
STATUS_FIELD = "acceleration_setpoint"
XCHK_FMAX_HZ = 3.0       # cross-check -c/a against F: bins up to here (above, ZOH/EKF lags of the real c are not modelled)
XCHK_MAG_DB = 1.5        # tolerance on 20 log10 |(-c/a)/F|
XCHK_PHASE_DEG = 10.0    # tolerance on arg((-c/a)/F): per-bin, REPORTED only (Q61 A)
XCHK_PM_DEG = 10.0       # cross-check validity (GATES text, Q61 A): |PM measured - PM model|
XCHK_GM_DB = 3.0         # |GM measured - GM model|
SAT_SHARE_MAX = 0.01     # allocator saturated / thrust_unachieved share of status samples allowed in the window
SAT_THR_REL = 0.02       # PID log: |thrust| / |acc - g e_z| may deviate this far (relative) from its whole-log median before a sample counts as saturated
GM_BOUND_MIN_DB = 6.0    # "GM > X dB" without phase crossover needs X >= this
T_PEAK_MAX = 1.25        # |T| = |(G_ad - 1)/(G_cd - 1)| of the c -> a response may not exceed this (a passive unit-DC lag, 2 dB of peaking)
MIN_PERIODS = 3          # GATES G2: NP >= 3, first period discarded


# ------------------------------------------------------------------ disturbance -> NED acceleration
def force_enu_to_ned(fx, fy, fz):
    """gz world (ENU: x East, y North, z Up) force -> NED (N = y, E = x, D = -z)."""
    return np.column_stack([np.asarray(fy, float), np.asarray(fx, float), -np.asarray(fz, float)])


def load_disturbance(path, mass):
    """disturbance.csv -> (t [s, ulog time base], a_ned [N,3] m/s^2). px4_time_s already has CLOCK_OFFSET_S applied by
    disturbance.py:455 (key 2 m1: the former --clock-offset double counted it and is removed)."""
    a = np.loadtxt(path, delimiter=",", skiprows=1)
    t = a[:, 1]                                        # px4_time_s column, not sim_time_s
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


MASS_TOL = 0.01


def flown_mass_check(run_dir, used_mass):
    """Key-2 F1: disturbance.log holds the BASE-SDF mass (disturbance.py is started without the variant SDF), so with
    `--model-variant mass=k` d = F/m is k times too large. Returns a reason string if the flown mass is not the used mass
    (mass variant in run.json, masses differ by > 1 %, or flown mass undeterminable), else None. Never rescales."""
    pj = os.path.join(run_dir, "run.json")
    try:
        meta = json.load(open(pj))
        mv = meta.get("model_variant")
        scale = 1.0
        if mv:
            scale = float((mv.get("scale") or {}).get("mass", 1.0))
        lp = os.path.join(run_dir, "disturbance.log")
        m = re.search(r"mass\s+([0-9.]+)\s*kg", open(lp).read())
        base = float(m.group(1))
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return "flown mass undeterminable (run.json or disturbance.log mass missing/unreadable): INVALID"
    if abs(scale - 1.0) > MASS_TOL:
        return f"run flew a mass variant (mass x{scale:g}) but disturbance.log mass {base} kg is the base SDF: d is wrong, INVALID"
    if abs(used_mass - base * scale) > MASS_TOL * base * scale:
        return f"mass used {used_mass} kg differs from flown mass {base * scale:g} kg by > 1 %: INVALID"
    return None


# ------------------------------------------------------------------ commanded acceleration c
def recon_accel(t_lp, p, v, psp, vsp, asp, kp, kv):
    """Stock PositionControl (I = D = 0): a_c = kv*(kp*(psp-p) + vsp - v) + asp, all [N,3] NED, kp/kv length-3."""
    kp, kv = np.asarray(kp, float), np.asarray(kv, float)
    return kv[None, :] * (kp[None, :] * (psp[None, :] - p) + vsp[None, :] - v) + asp[None, :]


def read_ulog(path, c_source):
    from pyulog import ULog
    names = ["indi_control_status", "vehicle_local_position", "trajectory_setpoint", "vehicle_acceleration", "vehicle_attitude",
             "vehicle_land_detected", "vehicle_local_position_setpoint", "vehicle_status"]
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
    if c_source == "pid":
        # stock PID: mc_pos_control publishes the PID acceleration output (_acc_sp = ff + P/I/D velocity terms, NED), set before
        # _accelerationControl() tilt/thrust limiting; the break-point force enters at the plant, not on this signal
        sp = dd.get("vehicle_local_position_setpoint")
        if sp is None or not all(f"acceleration[{i}]" in sp for i in range(3)):
            raise SystemExit("--c-source pid needs vehicle_local_position_setpoint.acceleration[3] in the log")
        c = np.column_stack([np.asarray(sp[f"acceleration[{i}]"], float) for i in range(3)])
        return np.asarray(sp["timestamp"], float) * 1e-6, c, {"c_source": "pid", "field": "vehicle_local_position_setpoint.acceleration[3]"}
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


# ------------------------------------------------------------------ measured acceleration a
def quat_to_rot(q):
    """q [N,4] (w,x,y,z), body -> NED rotation matrices [N,3,3]."""
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], 1)


def accel_ned_from_log(dd, g=9.80665):
    """vehicle_acceleration (body specific force) rotated with vehicle_attitude, plus gravity -> (t [s], a_ned [N,3], info).
    Sample-time stamps (timestamp_sample); q is lerped onto the acceleration samples (re-normalised, sign-continuous)."""
    va, at = dd.get("vehicle_acceleration"), dd.get("vehicle_attitude")
    if va is None or at is None:
        raise SystemExit("a source: vehicle_acceleration and vehicle_attitude must be in the log (run_scenario.py LOG_TOPICS)")
    ta = np.asarray(va.get("timestamp_sample", va["timestamp"]), float) * 1e-6
    tq = np.asarray(at.get("timestamp_sample", at["timestamp"]), float) * 1e-6
    q = np.column_stack([np.asarray(at[f"q[{i}]"], float) for i in range(4)])
    flips = np.concatenate([[1.0], np.where(np.sum(q[1:] * q[:-1], axis=1) < 0, -1.0, 1.0)])
    q = q * np.cumprod(flips)[:, None]    # sign-continuous
    qi = np.column_stack([np.interp(ta, tq, q[:, i]) for i in range(4)])
    f_b = np.column_stack([np.asarray(va[f"xyz[{i}]"], float) for i in range(3)])
    a = np.einsum("nij,nj->ni", quat_to_rot(qi), f_b) + np.array([0.0, 0.0, g])
    return ta, a, {"a_source": "vehicle_acceleration rotated with vehicle_attitude", "a_rate_hz": float(1.0 / np.median(np.diff(ta)))}


def filter_response(f, kind):
    """kind = (order, cutoff_hz) of the low-pass the logged a went through; None = unfiltered."""
    if kind is None or not kind[1]:
        return np.ones_like(np.asarray(f, float), complex)
    x = np.asarray(f, float) / kind[1]
    return 1.0 / (1 + 1j * x) if kind[0] == 1 else 1.0 / (1 - x * x + 1j * np.sqrt(2.0) * x)


def outer_law(f, kp, kv, tau=0.0, ki=0.0, kd=0.0, fd=0.0):
    """F(j 2 pi f) = kv (kp + s) / s^2 e^{-s tau}: c = -F a for the stock P-PI position law with a constant setpoint.
    PID source: ki, kd = MPC_*_VEL_I_ACC / D_ACC, fd = MPC_VELD_LP give F = (kv + ki/s)(kp + s)/s^2 + kd/(1 + s/(2 pi fd))
    (the D term is the first-order AlphaFilter of the velocity derivative, MulticopterPositionControl.hpp _vel_deriv_xy_lp_filter)."""
    s = 2j * np.pi * np.asarray(f, float)
    if np.isnan(fd) or np.isnan(ki) or np.isnan(kd):
        raise SystemExit("outer_law: NaN PID gain/MPC_VELD_LP")
    if ki or kd:
        if fd <= 0:     # stock: MPC_VELD_LP <= 0 -> derivative filter alpha = 1 (unfiltered D), MulticopterPositionControl.cpp:117-121
            return ((kv + ki / s) * (kp + s) / s ** 2 + kd) * np.exp(-s * tau)
        return ((kv + ki / s) * (kp + s) / s ** 2 + kd / (1 + s / (2 * np.pi * fd))) * np.exp(-s * tau)
    return kv * (kp + s) / s ** 2 * np.exp(-s * tau)


def pid_gains(params, ax):
    """Cross-check law gains (kp, kv, ki, kd, fd) of the stock PID for axis ax from the log parameters; None if one is missing.
    xy: MPC_XY_P, MPC_XY_VEL_{P,I,D}_ACC; z: MPC_Z_P, MPC_Z_VEL_{P,I,D}_ACC; fd = MPC_VELD_LP (<= 0: unfiltered D, see outer_law)."""
    g = "XY" if ax in "xy" else "Z"
    v = [params.get(n) for n in (f"MPC_{g}_P", f"MPC_{g}_VEL_P_ACC", f"MPC_{g}_VEL_I_ACC", f"MPC_{g}_VEL_D_ACC", "MPC_VELD_LP")]
    return None if any(x is None for x in v) else tuple(float(x) for x in v)


# ------------------------------------------------------------------ run validity (GATES G2 "Validity of each run")
def pid_saturation_share(sp, t0, t1, g=9.80665):
    """Share of vehicle_local_position_setpoint samples in [t0, t1) where the stock thrust/tilt limiting acted (None = not checkable).
    Unsaturated, PositionControl gives thrust = (acc - g e_z) * hover / g, so |thrust| / |acc - g e_z| is the constant hover / g;
    tilt limit, thrust min/max and xy margin change it. A sample deviating from the window median by more than SAT_THR_REL
    (or non-finite) counts as saturated: the hover-thrust-free form of the ARW condition (PositionControl.cpp:195-201)."""
    if sp is None or not all(f in sp for f in [f"acceleration[{i}]" for i in range(3)] + [f"thrust[{i}]" for i in range(3)] + ["timestamp"]):
        return None
    t = np.asarray(sp["timestamp"], float) * 1e-6
    m = (t >= t0) & (t < t1)
    if not m.any():
        return None
    acc = np.column_stack([np.asarray(sp[f"acceleration[{i}]"], float) for i in range(3)])
    thr = np.column_stack([np.asarray(sp[f"thrust[{i}]"], float) for i in range(3)])
    with np.errstate(all="ignore"):
        r = np.linalg.norm(thr, axis=1) / np.linalg.norm(acc - np.array([0.0, 0.0, g]), axis=1)
    ok = np.isfinite(r)
    if not ok[m].any():
        return 1.0
    sat = ~ok[m] | (np.abs(r[m] / np.median(r[ok]) - 1.0) > SAT_THR_REL)
    return float(np.mean(sat))


def run_validity(dd, t0, t1, pid=False):
    """GATES G2 conditions that the log carries, over [t0, t1): -> list of failure strings (empty = valid).
    Not on the log, therefore not checked here: injected d == generator on timestamp_sample, the sim-hole leave-out
    comparison, the two-amplitude linearity pre-test (these stay with disturbance.py, hole_report.py and the second run)."""
    bad = []
    st = dd.get("indi_control_status")
    if pid:   # PID log: no INDI status; OFFBOARD (nav_state 14) held over the window replaces mode_active, the rest is identical
        vs = dd.get("vehicle_status")
        if vs is None:
            return ["vehicle_status missing: nav_state not checkable"]
        tv, nv = np.asarray(vs["timestamp"], float) * 1e-6, np.asarray(vs["nav_state"]).astype(int)
        before = np.flatnonzero(tv < t0)
        held = nv[before[-1]] if before.size else -1       # state in force at the window start (published on change)
        seen = np.concatenate([[held], nv[(tv >= t0) & (tv < t1)]])
        if np.any(seen != 14):
            bad.append(f"nav_state != 14 (OFFBOARD) inside the window (states {sorted(set(int(x) for x in seen))})")
        sat = pid_saturation_share(dd.get("vehicle_local_position_setpoint"), t0, t1)
        if sat is None:
            bad.append("saturation not checkable: vehicle_local_position_setpoint thrust/acceleration missing or empty in the window")
        elif sat > SAT_SHARE_MAX:
            bad.append(f"PID thrust/tilt saturation share {sat:.3f} > {SAT_SHARE_MAX} in the window")
        st = None
    elif st is None:
        return ["indi_control_status missing: mode_active, setpoint_hold, allocator state not checkable"]
    if st is not None:
        m = (np.asarray(st["timestamp"], float) * 1e-6 >= t0) & (np.asarray(st["timestamp"], float) * 1e-6 < t1)
        if not m.any():
            return ["no indi_control_status sample in the scored window"]
        n = int(m.sum())
        for key, want, text in (("mode_active", 1, "mode_active false"), ("allocator_valid", 1, "allocator_valid false"),
                                ("setpoint_hold", 0, "setpoint_hold true")):
            if key not in st:
                bad.append(f"{key} not in the log")
            elif np.any(np.asarray(st[key])[m].astype(int) != want):
                bad.append(f"{text} on {int(np.sum(np.asarray(st[key])[m].astype(int) != want))}/{n} status samples in the window")
        for key in ("saturated", "thrust_unachieved"):
            if key in st:
                share = float(np.mean(np.asarray(st[key])[m].astype(bool)))
                if share > SAT_SHARE_MAX:
                    bad.append(f"allocator {key} share {share:.3f} > {SAT_SHARE_MAX} in the window")
            else:
                bad.append(f"{key} not in the log")
        for key in ("motor_rpm_stale_mask", "motor_rpm_frozen_mask"):
            if key in st and np.any(np.asarray(st[key])[m] != 0):
                bad.append(f"{key} nonzero in the window")
    ld = dd.get("vehicle_land_detected")
    if ld is None:
        bad.append("vehicle_land_detected missing: landed not checkable")
    else:
        tl = np.asarray(ld["timestamp"], float) * 1e-6
        landed = np.asarray(ld["landed"]).astype(bool)
        before = np.flatnonzero(tl < t0)
        held = landed[before[-1]] if before.size else False        # state in force at the window start (published on change)
        if held or np.any(landed[(tl >= t0) & (tl < t1)]):
            bad.append("landed true inside the window")
    return bad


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


def frf_accel(t, d, c, a, Tp, np_, fmin, fmax):
    """Period 2..np_ averaged FRFs at the bins excited in d. -> f, G_cd, G_ad, coh_c, coh_a (coherence across periods)."""
    t0 = t[0]
    nb = np.arange(int(np.floor(0.15 * Tp)), int(np.ceil(8.5 * Tp)) + 1)
    f = nb / Tp
    D, C, A = [], [], []
    for p in range(1, np_):
        m = (t >= t0 + p * Tp) & (t < t0 + (p + 1) * Tp)
        w = np.gradient(t[m])
        D.append(K.dft(t[m], d[m], f, w)[0]); C.append(K.dft(t[m], c[m], f, w)[0]); A.append(K.dft(t[m], a[m], f, w)[0])
    D, C, A = np.array(D), np.array(C), np.array(A)
    Dm = np.abs(D.mean(0))
    ex = (Dm > 0.1 * Dm.max()) & (f >= fmin - 1e-9) & (f <= fmax + 1e-9)
    f, D, C, A = f[ex], D[:, ex], C[:, ex], A[:, ex]
    sdd = (np.abs(D) ** 2).sum(0)
    gcd, gad = (C * D.conj()).sum(0) / sdd, (A * D.conj()).sum(0) / sdd
    coh = lambda Z: np.abs((Z * D.conj()).sum(0)) ** 2 / ((np.abs(Z) ** 2).sum(0) * sdd)  # noqa: E731
    return f, gcd, gad, coh(C), coh(A)


def loop_gain(gcd, gad):
    """L = -c (a - d) / (a (c - d)) per bin from G_cd = c/d, G_ad = a/d (= F T when a = T c + (1 - T) d, c = -F a)."""
    return -gcd * (gad - 1.0) / (gad * (gcd - 1.0))


def score_cell(t_c, c_axis, t_d, d_axis, t_a, a_axis, Tp, np_=5, rate_hz=800.0, latency_ms=0.0, fmin=0.2, fmax=8.0,
               gains=None, a_filter=None, run_flags=None, ctrl_delay_s=0.0):
    """One axis. t_c/c_axis commanded acceleration, t_d/d_axis disturbance acceleration, t_a/a_axis measured acceleration (each
    on its own timestamps, [s] and [m/s^2]); gains = (kp, kv) of this axis from MC_INDI_*; a_filter = (order, cutoff Hz) of
    the low-pass the logged a went through (divided out); run_flags = failures from run_validity() (each -> INVALID)."""
    if Tp is None or not Tp > 0:
        raise SystemExit("Tp (multisine period, s) is required: the default window/NP is short by one csv tick (key 2 m6)")
    if np_ < MIN_PERIODS:
        raise SystemExit(f"NP = {np_} < {MIN_PERIODS}: with one scored period the cross-period coherence is identically 1")
    K.FMIN, K.FMAX, K.NP = fmin, fmax, np_
    t_a0, t_b = window_of(t_d, d_axis)
    res = {"Tp_s": Tp, "NP": np_, "window_s": [float(t_a0), float(t_b)], "valid": True, "flags": [],
           "rate_hz_dm_threshold": rate_hz}
    for fl in (run_flags or []):
        res["valid"] = False; res["flags"].append("run validity: " + fl)
    res["periodicity_resid"] = periodicity_residual(t_d, d_axis, t_a0, Tp, np_)
    if res["periodicity_resid"] > 0.05:
        res["valid"] = False
        res["flags"].append(f"d not periodic with Tp={Tp:.3f} s (residual {res['periodicity_resid']:.3f}): wrong Tp or NP")
    ok = np.isfinite(c_axis)
    m = ok & (t_c >= t_a0) & (t_c < t_a0 + np_ * Tp)
    t, c = t_c[m], c_axis[m]
    if t.size < 50 or np.any(np.diff(t) <= 0):
        res["valid"] = False; res["flags"].append("c timestamps empty or not strictly increasing in the window")
        return res
    if np.mean(ok[(t_c >= t_a0) & (t_c < t_a0 + np_ * Tp)]) < 1.0:
        res["valid"] = False; res["flags"].append("c is NaN inside the window")
    dt = np.diff(t)
    res["c_rate_hz"] = float(1.0 / np.median(dt)); res["c_max_gap_s"] = float(dt.max())
    if res["c_max_gap_s"] > 3.0 * np.median(dt):
        res["valid"] = False; res["flags"].append(f"gap {dt.max() * 1e3:.1f} ms > 3 periods in c")
    if res["c_rate_hz"] < 8 * fmax:
        res["valid"] = False; res["flags"].append(f"c rate {res['c_rate_hz']:.1f} Hz < 8 x fmax: decimated topic, not scored")
    ma = (t_a >= t_a0 - 0.05) & (t_a < t_a0 + np_ * Tp + 0.05)
    res["a_rate_hz"] = float(1.0 / np.median(np.diff(t_a[ma]))) if ma.sum() > 2 else 0.0
    if res["a_rate_hz"] < 8 * fmax:
        res["valid"] = False; res["flags"].append(f"a rate {res['a_rate_hz']:.1f} Hz < 8 x fmax: not scored")
        return res
    # FRFs are formed on the faster of the two streams (a, 266.7 Hz in the pre-test log, vs c 100 Hz); the slower one and d are
    # linearly interpolated onto it (never held). Interpolating the 266 Hz a down to the 100 Hz c grid cost -0.2 deg PM.
    if res["a_rate_hz"] > res["c_rate_hz"]:
        tb = t_a[ma & (t_a >= t_a0) & (t_a < t_a0 + np_ * Tp)]
        a = np.interp(tb, t_a[ma], a_axis[ma]); c = np.interp(tb, t, c)
    else:
        tb = t
        a = np.interp(tb, t_a[ma], a_axis[ma])
    t = tb
    d = np.interp(t, t_d, d_axis)
    f, gcd, gad, cc, ca = frf_accel(t, d, c, a, Tp, np_, fmin, fmax)
    gad = gad / filter_response(f, a_filter)                    # undo the measurement filter of the logged a
    L = loop_gain(gcd, gad)
    T_est = (gad - 1.0) / (gcd - 1.0)                           # c -> a response implied by structure B
    both = np.minimum(cc, ca)
    keep = (cc >= K.COH_MIN) & (ca >= K.COH_MIN)
    mg = K.margins(f[keep], L[keep])
    # GATES G2 estimator ("points kept only where coherence >= 0.8, and >= 0.9 within one decade of each crossover", as in
    # margins_est._finish: |log10(f/fc)| <= 1): lines inside that window with coherence < 0.9 are DROPPED, not a run failure
    # (D-AUTO-B-G2ACCELZ). The crossovers move when lines are dropped, so repeat until the kept set is stable.
    dropped = np.zeros(len(f), bool)
    for _ in range(len(f) + 1):
        near = np.zeros(len(f), bool)
        for fc in list(mg["wc"]) + list(mg["wpi"]):
            near |= np.abs(np.log10(f / fc)) <= NEAR_DECADE
        new_drop = keep & near & (both < COH_NEAR)
        if not new_drop.any():
            break
        dropped |= new_drop
        keep = keep & ~new_drop
        mg = K.margins(f[keep], L[keep])
    res.update(pm_deg=mg["pm"], gm_db=mg["gm"], plateau_gm_db=mg["pgm"], dm_s=mg["dm"], ms=mg["ms"],
               crossover_hz=[float(w) for w in mg["wc"]], phase_crossing_hz=[float(w) for w in mg["wpi"]],
               n_kept=int(keep.sum()), n_excited=int(len(f)), f_hz=f.tolist(), L=[[x.real, x.imag] for x in L])
    res["coherence"] = {"min_kept": float(both[keep].min()) if keep.any() else float("nan"),
                        "median_all": float(np.median(both)), "min_all": float(both.min()),
                        "n_dropped_near_crossover": int(dropped.sum()), "dropped_hz": f[dropped].tolist(),
                        "dropped_coherence": both[dropped].tolist()}
    if dropped.any():
        res["flags"].append(f"{int(dropped.sum())} line(s) with coherence < {COH_NEAR} within one decade of a crossover dropped "
                            f"({', '.join(f'{x:.2f} Hz' for x in f[dropped])}); margins on the kept lines")
    # the run is invalid only if the crossover region keeps fewer than MIN_SIDE_LINES coherent lines on either side
    for fc in res["crossover_hz"] + res["phase_crossing_hz"]:
        lo = keep & (f < fc) & (f >= fc / 10 ** COUNT_HALF_DECADE)
        hi = keep & (f > fc) & (f <= fc * 10 ** COUNT_HALF_DECADE)
        if lo.sum() < MIN_SIDE_LINES or hi.sum() < MIN_SIDE_LINES:
            res["valid"] = False
            res["flags"].append(f"fewer than {MIN_SIDE_LINES} coherent lines on each side of crossover {fc:.2f} Hz within "
                                f"{fc / 10 ** COUNT_HALF_DECADE:.2f}..{fc * 10 ** COUNT_HALF_DECADE:.2f} Hz "
                                f"({int(lo.sum())} below, {int(hi.sum())} above): re-fly, not a failure")
            break
    if not keep.any() or len(f[keep]) < 2:
        res["valid"] = False; res["flags"].append("no coherent bins")
    res["T_peak"] = float(np.max(np.abs(T_est[keep]))) if keep.any() else float("nan")
    if not res["T_peak"] <= T_PEAK_MAX:     # d too small (mass too large / force scale < 1) turns T into a gain > 1
        res["valid"] = False
        res["flags"].append(f"estimated c->a response peaks at |T| = {res['T_peak']:.2f} > {T_PEAK_MAX}: d scale or mass wrong, or structure B does not hold")
    # ---- cross-check -c/a against the analytic outer law (B1)
    if gains is None:
        res["valid"] = False; res["flags"].append("cross-check -c/a vs F impossible: MC_INDI position/velocity gains not given")
        res["xcheck"] = None
    else:
        ratio = (-gcd / gad) / outer_law(f, gains[0], gains[1], ctrl_delay_s, *gains[2:])  # PID: ki, kd, fd
        mag, ph = 20 * np.log10(np.abs(ratio)), np.degrees(np.angle(ratio))
        sel = (f <= XCHK_FMAX_HZ) & keep                           # kept lines only (dropped lines are not judged)
        res["xcheck"] = {"bins": int(sel.sum()), "worst_mag_db": float(np.max(np.abs(mag[sel]))) if sel.any() else float("nan"),
                         "worst_phase_deg": float(np.max(np.abs(ph[sel]))) if sel.any() else float("nan"),
                         "worst_mag_db_all_bins": float(np.max(np.abs(mag))), "worst_phase_deg_all_bins": float(np.max(np.abs(ph))),
                         "tol_mag_db": XCHK_MAG_DB, "tol_phase_deg": XCHK_PHASE_DEG, "fmax_hz": XCHK_FMAX_HZ,
                         "gains": list(map(float, gains))}
        x = res["xcheck"]
        # per-bin breach of the 1.5 dB / 10 deg tolerance: reported, no longer INVALID (D-OWNER-Q61, Q61 A)
        bad_bins = sel & ((np.abs(mag) > XCHK_MAG_DB) | (np.abs(ph) > XCHK_PHASE_DEG))
        x["per_bin_breach"] = bool(bad_bins.any())
        x["per_bin_breach_bins"] = [{"f_hz": float(f[i]), "mag_db": float(mag[i]), "phase_deg": float(ph[i])}
                                    for i in np.flatnonzero(bad_bins)]
        if bad_bins.any():
            res["flags"].append(f"per-bin breach: must be explained in ANOMALIES.md before the cell counts: "
                                f"{int(bad_bins.sum())} bin(s) beyond {XCHK_MAG_DB} dB / {XCHK_PHASE_DEG} deg "
                                f"({', '.join(f'{f[i]:.2f} Hz' for i in np.flatnonzero(bad_bins))}), worst "
                                f"{x['worst_mag_db']:.2f} dB / {x['worst_phase_deg']:.1f} deg")
        # margin-level check (GATES text): model loop = analytic F x the estimated T (the measured loop is F_meas x the same T)
        L_model = outer_law(f, gains[0], gains[1], ctrl_delay_s, *gains[2:]) * T_est
        mm = K.margins(f[keep], L_model[keep])
        gm_meas = np.nanmin([mg["gm"], mg["pgm"]]) if not (np.isnan(mg["gm"]) and np.isnan(mg["pgm"])) else float("nan")
        gm_mod = np.nanmin([mm["gm"], mm["pgm"]]) if not (np.isnan(mm["gm"]) and np.isnan(mm["pgm"])) else float("nan")
        top = f[keep] >= fmax / 2
        def _gt(Lx):    # no phase crossover: GM bound from the top octave, as for the reported "> X dB"
            return float(-20 * np.log10(np.max(np.abs(Lx[keep][top])))) if top.any() else float("nan")
        gm_cmp = "crossing"
        if np.isnan(gm_meas) and np.isnan(gm_mod):
            gm_meas, gm_mod, gm_cmp = _gt(L), _gt(L_model), "top-octave bound (no phase crossover in either loop)"
        d_pm = float(abs(mg["pm"] - mm["pm"])) if not (np.isnan(mg["pm"]) or np.isnan(mm["pm"])) else float("nan")
        d_gm = float(abs(gm_meas - gm_mod)) if not (np.isnan(gm_meas) or np.isnan(gm_mod)) else float("nan")
        x.update(pm_meas_deg=float(mg["pm"]), pm_model_deg=float(mm["pm"]), gm_meas_db=float(gm_meas), gm_model_db=float(gm_mod),
                 gm_compare=gm_cmp, d_pm_deg=d_pm, d_gm_db=d_gm, tol_margin_pm_deg=XCHK_PM_DEG, tol_margin_gm_db=XCHK_GM_DB)
        # NaN (undefined in one loop only, or in both for PM) is NOT a pass: not (d <= tol) is True for NaN
        if not sel.any() or not d_pm <= XCHK_PM_DEG or not d_gm <= XCHK_GM_DB:
            res["valid"] = False
            res["flags"].append(f"cross-check -c/a vs F breached at margin level: |PM meas - model| = {d_pm:.1f} deg "
                                f"(tol {XCHK_PM_DEG}), |GM meas - model| = {d_gm:.2f} dB (tol {XCHK_GM_DB}; NaN = undefined in one loop, "
                                f"not a pass), bins <= {XCHK_FMAX_HZ} Hz judged: structure B or the a/c data do not hold")
    # ---- crossovers (B2)
    no_gc = bool(np.isnan(mg["pm"]))
    no_pc = bool(np.isnan(mg["gm"]) and np.isnan(mg["pgm"]))
    if no_gc:
        res["valid"] = False
        res["flags"].append("no gain crossover inside the excited band: INVALID (wrong mass/force scale, loop gain out of range, or no rejection)")
    gm_gt = float("nan")
    if no_pc and not no_gc:
        top = f[keep] >= fmax / 2                                 # the top octave of the band: GM can only be lost above it
        gm_gt = float(-20 * np.log10(np.max(np.abs(L[keep][top])))) if top.any() else float("nan")
        res["flags"].append(f"no phase crossover inside the band: GM reported as > {gm_gt:.1f} dB (PM and DM computed)")
        if not (gm_gt >= GM_BOUND_MIN_DB):
            res["valid"] = False
            res["flags"].append(f"no phase crossover and |L| above the gain crossover leaves only GM > {gm_gt:.1f} dB < {GM_BOUND_MIN_DB}: GM not established")
    res["gm_lower_bound_db"] = gm_gt
    gm_eff = np.nanmin([mg["gm"], mg["pgm"]]) if not no_pc else float("nan")
    dm_min = 2.0 / rate_hz + latency_ms * 1e-3
    res.update(gm_eff_db=float(gm_eff), dm_min_s=dm_min)
    ok_gm = bool((gm_gt >= GM_BOUND_MIN_DB) if no_pc else gm_eff >= GM_MIN_DB)
    ok_pm = bool(not no_gc and mg["pm"] >= PM_MIN_DEG)
    ok_dm = bool(not no_gc and mg["dm"] >= dm_min)
    res["pass"] = bool(res["valid"] and ok_gm and ok_pm and ok_dm)
    res["checks"] = {"gm": ok_gm, "pm": ok_pm, "dm": ok_dm, "no_gain_crossover": no_gc, "no_phase_crossover": no_pc}
    return res


# ------------------------------------------------------------------ report
def fmt(v, p=2, s=1.0):
    return "NaN" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v * s:.{p}f}"


def markdown(name, out):
    md = [f"# G2 accel cell: {name}\n",
          f"c source: {out['c_info']}  |  a source: {out['a_info']}  |  mass {out['mass_kg']} kg ({out['mass_src']})  |  "
          f"DM threshold rate {out['rate_hz']} Hz\n",
          "| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ax, r in out["axes"].items():
        if "pm_deg" not in r:
            md.append(f"| {ax} | {r['valid']} | no | | | | | | | | | | {'; '.join(r['flags'])} |"); continue
        x = r.get("xcheck")
        xs = f"{x['worst_mag_db']:.2f} / {x['worst_phase_deg']:.1f}" if x else "n/a"
        md.append(f"| {ax} | {r['valid']} | {'PASS' if r['pass'] else 'no'} | {fmt(r['pm_deg'])} | {fmt(r['gm_db'])} | {fmt(r['plateau_gm_db'])} | "
                  f"{fmt(r['gm_eff_db'])} | {fmt(r['dm_s'], 1, 1e3)} ({fmt(r['dm_min_s'], 1, 1e3)}) | "
                  f"{','.join(f'{x_:.2f}' for x_ in r['crossover_hz']) or 'none'} | {r['n_kept']}/{r['n_excited']} | "
                  f"{fmt(r['coherence']['min_kept'], 3)} | {xs} | {'; '.join(r['flags']) or '-'} |")
    return "\n".join(md) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ulg")
    ap.add_argument("--axis", default="auto", help="z | x | y | x,y | auto (every axis with a disturbance)")
    ap.add_argument("--dist-csv", default=None)
    ap.add_argument("--mass", type=float, default=None)
    ap.add_argument("--Tp", type=float, required=True, help="multisine period [s] (required: window/NP is short by one csv tick)")
    ap.add_argument("--np", type=int, default=5)
    ap.add_argument("--fmin", type=float, default=0.2)
    ap.add_argument("--fmax", type=float, default=8.0)
    ap.add_argument("--rate-hz", type=float, default=800.0, help="controller (rate-loop) rate for the delay-margin threshold of 2 periods")
    ap.add_argument("--latency-ms", type=float, default=0.0, help="telemetry latency added to the delay-margin threshold")
    ap.add_argument("--c-source", choices=("status", "recon", "pid"), default="status",
                    help="gate evidence uses status; recon is a stock-law replay; pid = vehicle_local_position_setpoint.acceleration of a stock PID log")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    a = ap.parse_args(argv)
    if a.np < MIN_PERIODS:
        raise SystemExit(f"--np {a.np} < {MIN_PERIODS}: refused")
    run_dir = os.path.dirname(os.path.abspath(a.ulg))
    mass, msrc = find_mass(run_dir, a.mass)
    t_d, d_ned = load_disturbance(a.dist_csv or os.path.join(run_dir, "disturbance.csv"), mass)
    dd, params = read_ulog(a.ulg, a.c_source)
    nzr = np.flatnonzero(np.max(np.abs(d_ned), axis=1) > 1e-9)
    if nzr.size == 0:
        raise SystemExit("disturbance.csv has no force")
    t_c, c_ned, info = commanded_accel(dd, params, a.c_source, (t_d[nzr[0]], t_d[nzr[-1]]))
    t_a, a_ned, ainfo = accel_ned_from_log(dd)
    cut = params.get("IMU_ACCEL_CUTOFF")
    a_filter = (2, float(cut)) if cut else None
    ainfo.update(filter=f"2nd-order low-pass {cut} Hz divided out (IMU_ACCEL_CUTOFF)" if cut else "none")
    gk = [params.get(n) for n in ("MC_INDI_XY_P", "MC_INDI_Z_P", "MC_INDI_XY_VP", "MC_INDI_Z_VP")]
    pid = a.c_source == "pid"
    axes = [k for k in "xyz" if np.max(np.abs(d_ned[:, AXES[k]])) > 1e-9] if a.axis == "auto" else a.axis.split(",")
    out = {"ulg": a.ulg, "mass_kg": mass, "mass_src": msrc, "c_info": info, "a_info": ainfo, "rate_hz": a.rate_hz, "axes": {}}
    for ax in axes:
        i = AXES[ax]
        t0, t1 = window_of(t_d, d_ned[:, i])
        if pid:
            gains = pid_gains(params, ax)
        else:
            gains = None if any(g is None for g in gk) else ((gk[0], gk[2]) if ax in "xy" else (gk[1], gk[3]))
        out["axes"][ax] = score_cell(t_c, c_ned[:, i], t_d, d_ned[:, i], t_a, a_ned[:, i], a.Tp, a.np, a.rate_hz, a.latency_ms,
                                     a.fmin, a.fmax, gains, a_filter, run_validity(dd, t0, t0 + a.np * a.Tp, pid))
    why = flown_mass_check(run_dir, mass)
    if why:
        out["mass_invalid"] = why
        for r in out["axes"].values():
            r["valid"], r["pass"] = False, False
            r.setdefault("flags", []).append(why)
    md = markdown(os.path.basename(a.ulg), out)
    if a.out_json:
        json.dump(out, open(a.out_json, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    if a.out_md:
        open(a.out_md, "w").write(md)
    print(md)
    return 0 if all(r.get("pass") for r in out["axes"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
