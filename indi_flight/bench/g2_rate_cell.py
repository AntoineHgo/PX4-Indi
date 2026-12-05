#!/usr/bin/env python3
"""G2 rate-loop cell scorer, key 1, for the INDI flight mode (mc_indi_control), rows roll / pitch / yaw (S312).

Loop definition (MODE_GATE_AMENDMENTS.md G2 rate row; the v1 M3a torque-setpoint break and MC_INDI_INJ_* are gone):
    d = sim PHYSICAL torque disturbance at the plant (bench/disturbance.py --profile torque_multisine, gz world frame, applied
        within one sim step, i.e. AFTER the actuators), rotated here to the FRD body frame with the logged vehicle_attitude and normalised,
    u = torque_measured = the torque the actuators actually deliver (S315 key-2 M1), v = u + d is the plant-input torque,
    L = -u / v   per excited bin (G = U/D period-averaged, L = -G / (1 + G)).
    Why torque_measured and not the module setpoint: with d entering after the motor lag A(s), the signal fed back across the break is
    A c, not c; -c/(c + d) = C P / (1 + C P (A - 1)) equals L only for A = 1. (Key-2 experiment: tau 50 ms, setpoint c gives PM 44.6 vs
    true 48.8 and GM +5 dB optimistic; measured is exact.) The module setpoint stays as a reported cross-check (--c-source).
Conversion chain (units): d [N m, gz ENU world] -> NED (N = ty, E = tx, D = -tz) -> body FRD with R(q)^T, q = vehicle_attitude
(FRD -> NED) lerped onto the csv ticks -> axis component -> d_n = d / (I_axis * G1_axis) [-]  with
    I_axis = WHOLE-BODY inertia of the flown airframe (base_link + 4 rotor links about the common CoM; reference quad5in
             1.4e-3 / 1.5e-3 / 2.7e-3 kg m^2, design/ref_airframe_data.md row 2, = bench/disturbance.parse_sdf_total_inertia of
             sim/models/quad5in_base/model.sdf) from the 'inertia_total (...)' line of disturbance.log. The torque is applied to the
             base link but the rotor links ride along, so the plant inertia is the total, not base_link (S315 key-2 B1: base_link only
             overstated d by 1.34-1.39x). Not scaled by a run.json variant (a variant is a plant mismatch);
    G1_axis = MC_INDI_G1_R / _P / _Y from the log parameters [rad/s^2 per unit normalised torque].
c / u sources (--c-source): measured (default) = B u(rpm) at the full esc_status rate (800 Hz): u_i = clip((|rpm_i| 2 pi/60 / MC_INDI_W_MAX)^2, 0, 1)
(MeasuredRotor), B = the allocator normalised effectiveness of the CA_ROTORi_* geometry (IndiAllocator::setEffectiveness), roll/pitch/yaw
rows. command = B x actuator_motors (800 Hz, clipped command, cross-check). status_measured / status_setpoint = the 100 Hz fields of
indi_control_status (torque_measured, torque_measured + torque_increment), kept for 100 Hz logs; a plain 100 Hz sample limits the band to
0.45 x 100 Hz. The measured path is checked against the logged status torque_measured (rms difference must be < 30 % of its rms).
Times: esc_status / actuator_motors stamps (the status sources use timestamp_sample, --c-time publish for the publish time).

Band 1 .. 60 Hz as v1 (fmax <= 0.4 x controller rate and <= 0.45 x the rate of c). FRFs: per scored period (2..NP) a joint least-squares fit of
all excited bins on the c samples (not a DFT), G and coherence across periods as g2_accel_cell.frf_accel.
Yaw (A-69, S336): the INDI law commands u plus a rotor spin-up torque (G1 + G2 s) Delta = nu - ..., and the injected d bypasses the rotor, so the
plant-input torque is Ue = (1 + j w tau) U, tau = MC_INDI_G2_Y / MC_INDI_G1_Y (the same G1_Y that scales d; the yaw element of the
controller's diagonal G1, [rad/s^2 per unit torque]) from the log parameters (--g2 overrides). L = -Ue/(Ue + D); both coherences use Ue.
Roll / pitch: tau = 0, the code path is unchanged.
Margins: PM / DM / crossovers from g2_key2_outer_s164.margins; GM as owner Q13 A (g2_plateau_key2_s175.analyse): classic GM,
phase-plateau GM over |L| < 1 and gain-reduction margin for |L| > 1 within 10 deg of -180, worst of them >= 6 dB.
Verdict: GM >= 6 dB, PM >= 45 deg, DM >= 2 / rate + latency. INVALID (never a pass): validity flags, no gain crossover, coherence
< 0.9 within a decade of a crossover, c gap > 3 status periods, d not periodic / leaking to another axis, nav_state != 23 in the window.
Exit 0 PASS, 1 FAIL, 2 INVALID (also any refusal). Last stdout line: one JSON object.
Usage: g2_rate_cell.py RUN_DIR|run.ulg --axis roll|pitch|yaw [--rate-hz 800 --latency-ms 0 --Tp 10 --np 3 --fmin 1 --fmax 60
       --c-source measured|command|status_measured|status_setpoint --c-time sample|publish --out-json F --out-md F --no-holes]
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g2_accel_cell as AC  # noqa: E402  (run_validity, quat_to_rot, periodicity_residual, window_of reused)
import g2_key2_outer_s164 as K  # noqa: E402  (margins, dft)
import g2_plateau_key2_s175 as PK  # noqa: E402  (Q13 A gain margins)

AXES = {"roll": 0, "pitch": 1, "yaw": 2}
G1_PARAM = {"roll": "MC_INDI_G1_R", "pitch": "MC_INDI_G1_P", "yaw": "MC_INDI_G1_Y"}
G2_PARAM = {"yaw": "MC_INDI_G2_Y"}   # roll / pitch have no spin-up term in the control law: tau = 0, scorer path unchanged
INDI_NAV_STATE = 23
GM_MIN_DB, PM_MIN_DEG = 6.0, 45.0
COH_NEAR = 0.9           # GATES G2 estimator: coherence >= 0.9 within one decade of each crossover (lines below are dropped)
NEAR_DECADE = 1.0        # that window: |log10(f/fc)| <= 1, as bench/margins_est.py (GATES estimator) and g2_accel_cell.py
COUNT_HALF_DECADE = 0.5  # D-AUTO-B-G2ACCELZ validity window fc/sqrt(10)..fc*sqrt(10)
MIN_SIDE_LINES = 2       # coherent kept lines needed on each side of crossover inside that window
MIN_PERIODS = 3
FMIN, FMAX = 1.0, 60.0
FMAX_OVER_STATUS = 0.45      # fmax <= this x the status rate (Nyquist 0.5, plain sample)
FMAX_OVER_CTRL = 0.4         # GATES G2: FMAX <= 0.4 x controller rate
LEAK_MAX = 0.1               # rms of the other two body components of d over rms of the excited one
PERIOD_RES_MAX = 0.05
GAP_MAX_S = 0.03             # c may not have a hole longer than 3 periods of the 100 Hz status (any source)
REF_INERTIA = (1.4e-3, 1.5e-3, 2.7e-3)   # whole-body reference airframe (design/ref_airframe_data.md row 2)
INERTIA_REF_TOL = 0.03
SOURCES = ("measured", "command", "status_measured", "status_setpoint")
TM_CHECK_MAX = 0.3           # rms(B u(rpm) - logged torque_measured) / rms(logged torque_measured - mean)
Q_MIN_SPEED_RATIO = 1.5      # MeasuredRotor: a speed above this x W_MAX is implausible
MIN_BINS = 6


class Refuse(Exception):
    """Data missing / unusable: the run is INVALID (exit 2), never a failure."""


# ------------------------------------------------------------------ disturbance -> normalised body torque
def load_disturbance(path):
    """disturbance.csv -> (t [s, ulog time base: px4_time_s], tau_enu [N,3] N m). tx..tz are the applied gz world torque."""
    try:
        a = np.loadtxt(path, delimiter=",", skiprows=1)
    except (OSError, ValueError) as e:
        raise Refuse(f"disturbance.csv unreadable: {e}")
    if a.ndim != 2 or a.shape[0] < 100 or a.shape[1] < 8:
        raise Refuse("disturbance.csv has no torque columns (tx, ty, tz) or too few rows")
    return a[:, 1], a[:, 5:8]


def enu_to_ned(v):
    """gz world (ENU: x East, y North, z Up) vector -> NED (N = y, E = x, D = -z)."""
    v = np.asarray(v, float)
    return np.column_stack([v[:, 1], v[:, 0], -v[:, 2]])


def attitude_at(dd, t):
    """vehicle_attitude q (FRD -> NED, w x y z) lerped onto times t (sign-continuous, re-normalised) -> rotation matrices [N,3,3]."""
    at = dd.get("vehicle_attitude")
    if at is None:
        raise Refuse("vehicle_attitude missing: the world torque cannot be rotated to the body frame")
    tq = np.asarray(at.get("timestamp_sample", at["timestamp"]), float) * 1e-6
    q = np.column_stack([np.asarray(at[f"q[{i}]"], float) for i in range(4)])
    flips = np.concatenate([[1.0], np.where(np.sum(q[1:] * q[:-1], axis=1) < 0, -1.0, 1.0)])
    q = q * np.cumprod(flips)[:, None]
    qi = np.column_stack([np.interp(t, tq, q[:, i]) for i in range(4)])
    return AC.quat_to_rot(qi)


def body_torque(t_d, tau_enu, dd):
    """world (ENU) torque on the csv ticks -> body FRD torque [N,3] with the logged attitude: tau_b = R(q)^T tau_ned."""
    R = attitude_at(dd, t_d)
    return np.einsum("nji,nj->ni", R, enu_to_ned(tau_enu))


def find_inertia(run_dir, override=None):
    """-> (I [3] kg m^2 (ixx, iyy, izz) WHOLE BODY, source). --inertia, else the 'inertia_total (a, b, c)' line of disturbance.log, else
    inertia_total of disturbance_summary.json. The base_link-only 'inertia (...)' line is never used (S315 B1). A value more than
    INERTIA_REF_TOL from the reference airframe (REF_INERTIA) is refused unless given with --inertia."""
    if override:
        return np.asarray(override, float), "--inertia"
    v, src = None, None
    try:
        m = re.search(r"inertia_total \(([^)]*)\)", open(os.path.join(run_dir, "disturbance.log")).read())
        v, src = [float(x) for x in m.group(1).split(",")], "disturbance.log inertia_total (whole body)"
    except (OSError, AttributeError, ValueError):
        pass
    if v is None:
        try:
            v, src = [float(x) for x in json.load(open(os.path.join(run_dir, "disturbance_summary.json")))["inertia_total"]], "disturbance_summary.json inertia_total (whole body)"
        except (OSError, ValueError, KeyError, TypeError):
            pass
    if v is None or len(v) != 3 or not all(x > 0 for x in v):
        raise Refuse("whole-body inertia not found: disturbance.log has no 'inertia_total (...)' line (the base_link 'inertia (...)' value would "
                     "overstate d by 1.34-1.39x); pass --inertia IXX IYY IZZ")
    dev = max(abs(a / b - 1) for a, b in zip(v, REF_INERTIA))
    if dev > INERTIA_REF_TOL:
        raise Refuse(f"inertia_total {tuple(v)} differs {dev * 100:.1f} % from the reference airframe {REF_INERTIA}: pass --inertia to confirm another airframe")
    return np.asarray(v), src


def find_g2(params, axis, override=None):
    """-> (G2 [rad/s^2 per unit normalised torque per s... as the controller: yaw accel = G1 (u + d) + G2 du/dt], source). Roll / pitch: 0.
    Yaw: MC_INDI_G2_Y of the log parameters (--g2 overrides); missing or not > 0 -> Refuse, never silently the old (wrong) loop."""
    if axis not in G2_PARAM:
        return 0.0, "none (roll / pitch: no spin-up term)"
    if override is not None:
        if not (np.isfinite(override) and float(override) > 0):
            raise Refuse(f"--g2 {override} is not > 0: the yaw loop break needs Ue = (1 + j w G2/G1) U (G2 <= 0 would silently score at U)")
        return float(override), "--g2"
    v = params.get(G2_PARAM[axis])
    if v is None or not float(v) > 0:
        raise Refuse(f"{G2_PARAM[axis]} not in the log parameters (or 0): the yaw loop break needs Ue = (1 + j w G2/G1) U, pass --g2")
    return float(v), f"log parameter {G2_PARAM[axis]}"


def find_g1(params, axis, override=None):
    if override:
        return float(override), "--g1"
    name = G1_PARAM[axis]
    v = params.get(name)
    if v is None or not float(v) > 0:
        raise Refuse(f"{name} not in the log parameters: pass --g1")
    return float(v), f"log parameter {name}"


# ------------------------------------------------------------------ torque signals (u / c)
def allocator_B(params):
    """4x4 normalised effectiveness B (rows roll, pitch, yaw, thrust z; columns motors) of the CA_ROTORi_* geometry, as
    IndiAllocator::setEffectiveness: e = [ct p x a - ct km a ; ct a_z], B = scale e with the ControlAllocationPseudoInverse scales."""
    n = params.get("CA_ROTOR_COUNT")
    if n is None or int(n) != 4:
        raise Refuse(f"CA_ROTOR_COUNT {n} in the log parameters: the B matrix is built for a 4 motor quad")
    e = np.zeros((4, 4))
    for i in range(4):
        try:
            g = {k: float(params[f"CA_ROTOR{i}_{k}"]) for k in ("PX", "PY", "PZ", "AX", "AY", "AZ", "CT", "KM")}
        except KeyError as k:
            raise Refuse(f"{k.args[0]} not in the log parameters: B matrix not computable")
        pos, ax = np.array([g["PX"], g["PY"], g["PZ"]]), np.array([g["AX"], g["AY"], g["AZ"]])
        mom = g["CT"] * np.cross(pos, ax) - g["CT"] * g["KM"] * ax
        e[:3, i], e[3, i] = mom, g["CT"] * ax[2]
    try:
        mix = np.linalg.inv(e)
    except np.linalg.LinAlgError:
        raise Refuse("CA_ROTOR geometry gives a singular effectiveness matrix")
    nr, npi = int(np.sum(np.abs(mix[:, 0]) > 1e-3)), int(np.sum(np.abs(mix[:, 1]) > 1e-3))
    rs = np.sqrt(np.sum(mix[:, 0] ** 2) / (nr / 2.0)) if nr else 1.0
    ps = np.sqrt(np.sum(mix[:, 1] ** 2) / (npi / 2.0)) if npi else 1.0
    nt = int(np.sum(np.abs(mix[:, 3]) > 1e-9))
    scale = np.array([max(rs, ps), max(rs, ps), mix[:, 2].max(), np.sum(np.abs(mix[:, 3])) / nt if nt else 0.0])
    B = scale[:, None] * e
    if not np.all(np.isfinite(B)) or np.any(scale <= 1e-12):
        raise Refuse("B matrix not finite")
    return B


def _need(dd, topic, fields):
    x = dd.get(topic)
    if x is None:
        raise Refuse(f"topic {topic} missing in the log")
    miss = [f for f in fields if f not in x]
    if miss:
        raise Refuse(f"{topic} has no field(s) {', '.join(miss)}")
    return x


def measured_torque(dd, params, axis):
    """torque_measured of `axis` at the esc_status rate: B u(rpm), u = clip((|rpm| 2 pi / 60 / MC_INDI_W_MAX)^2, 0, 1) (MeasuredRotor +
    IndiAllocator::allocate). -> (t [s], u [N], info). info['bad_t'] = stamps of samples with an offline ESC, a failed frame (error
    count change) or an implausible speed (> 1.5 W_MAX)."""
    i = AXES[axis]
    wmax = params.get("MC_INDI_W_MAX")
    if wmax is None or not float(wmax) > 0:
        raise Refuse("MC_INDI_W_MAX not in the log parameters (or <= 0): rotor speed cannot be normalised")
    B = allocator_B(params)
    fields = ["timestamp", "esc_online_flags"] + [f"esc[{j}].{k}" for j in range(4) for k in ("esc_rpm", "esc_errorcount", "actuator_function")]
    x = _need(dd, "esc_status", fields)
    x = dict(x)
    t = np.asarray(x["timestamp"], float) * 1e-6
    if t.size < 50 or np.any(np.diff(t) < 0):
        raise Refuse("esc_status empty or timestamps going backwards")
    keep = np.concatenate([[True], np.diff(t) > 0])             # a repeated publish of the same stamp (seen in the sim logs) is dropped
    if not keep.all():
        x = {k: np.asarray(v)[keep] for k, v in x.items()}
        t = t[keep]
    rpm, err, order = [], [], []
    for j in range(4):
        fn = np.asarray(x[f"esc[{j}].actuator_function"])
        m = int(fn[0]) - 101                                       # ACTUATOR_FUNCTION_MOTOR1 = 101
        if not (0 <= m < 4) or np.any(fn != fn[0]) or m in order:
            raise Refuse("esc_status actuator_function does not map esc[0..3] to motors 1..4 one to one")
        order.append(m)
        rpm.append((m, np.asarray(x[f"esc[{j}].esc_rpm"], float))); err.append(np.asarray(x[f"esc[{j}].esc_errorcount"], float))
    w = np.empty((t.size, 4))
    for m, r in rpm:
        w[:, m] = np.abs(r) * (2 * np.pi / 60.0)
    ratio = w / float(wmax)
    u = np.clip(ratio ** 2, 0.0, 1.0)
    failed = np.zeros(t.size, bool)
    for e_ in err:
        failed[1:] |= np.diff(e_) > 0
    bad = failed | np.any(ratio > Q_MIN_SPEED_RATIO, axis=1) | (np.asarray(x["esc_online_flags"]).astype(int) & 15 != 15)
    return t, (u @ B[i].T).astype(float), {"c_source": "measured", "fields": "esc_status rpm x B", "c_time": "esc_status timestamp",
                                           "bad_t": t[bad], "W_MAX": float(wmax), "B_row": B[i].tolist()}


def command_torque(dd, params, axis):
    """B x actuator_motors.control[0..3] (the clipped command, before the motor lag) at the actuator_motors rate."""
    i = AXES[axis]
    x = _need(dd, "actuator_motors", ["timestamp"] + [f"control[{j}]" for j in range(4)])
    B = allocator_B(params)
    tp = np.asarray(x["timestamp"], float) * 1e-6
    t = tp
    if "timestamp_sample" in x:
        ts = np.asarray(x["timestamp_sample"], float) * 1e-6
        if np.all(ts > 0) and np.all(np.diff(ts) > 0) and np.all(tp - ts >= -1e-9) and np.all(tp - ts < 0.02):
            t = ts
    u = np.column_stack([np.asarray(x[f"control[{j}]"], float) for j in range(4)])
    return t, u @ B[i], {"c_source": "command", "fields": "actuator_motors x B", "c_time": "actuator_motors timestamp"}


def commanded_torque(dd, axis, c_source="measured", c_time="sample", params=None):
    """-> (t [s], c [-], info): the torque signal of `axis` for c_source (see the module doc). status_* read indi_control_status."""
    if c_source == "measured":
        return measured_torque(dd, params or {}, axis)
    if c_source == "command":
        return command_torque(dd, params or {}, axis)
    if c_source not in ("status_measured", "status_setpoint"):
        raise Refuse(f"unknown c source {c_source}")
    st = dd.get("indi_control_status")
    i = AXES[axis]
    need = [f"torque_measured[{i}]"] + ([f"torque_increment[{i}]"] if c_source == "status_setpoint" else [])
    if st is None or any(n not in st for n in need):
        raise Refuse(f"indi_control_status with {' and '.join(need)} missing in the log")
    tp = np.asarray(st["timestamp"], float) * 1e-6
    t, used = tp, "publish"
    if c_time == "sample" and "timestamp_sample" in st:
        ts = np.asarray(st["timestamp_sample"], float) * 1e-6
        lag = tp - ts
        if np.all(lag >= -1e-9) and np.all(lag < 0.02) and np.all(np.diff(ts) >= 0):
            t, used = ts, "timestamp_sample"
        else:
            used = "publish (timestamp_sample implausible: not within 20 ms before publish / not monotonic)"
    c = np.asarray(st[need[0]], float)
    if c_source == "status_setpoint":
        c = c + np.asarray(st[need[1]], float)
    return t, c, {"c_source": c_source, "fields": need, "c_time": used}


def measured_vs_status(t, u, dd, axis, t0, t1):
    """B u(rpm) (zero-order hold at the status sample stamps) against the logged torque_measured: -> rms(diff) / rms(logged - mean) in
    [t0, t1), or None when the status carries no torque_measured. Catches a wrong B, W_MAX, motor order or axis."""
    st = dd.get("indi_control_status")
    k = f"torque_measured[{AXES[axis]}]"
    if st is None or k not in st:
        return None
    ts = np.asarray(st.get("timestamp_sample", st["timestamp"]), float) * 1e-6
    m = (ts >= t0) & (ts < t1)
    if m.sum() < 20:
        return None
    ref = np.asarray(st[k], float)[m]
    rec = u[np.clip(np.searchsorted(t, ts[m], side="right") - 1, 0, t.size - 1)]
    return float(np.sqrt(np.mean((rec - ref) ** 2)) / max(np.sqrt(np.mean((ref - ref.mean()) ** 2)), 1e-12))


# ------------------------------------------------------------------ run validity
def mode_validity(dd, t0, t1, nav_id=INDI_NAV_STATE):
    """nav_state == nav_id for the whole window (state in force at t0 plus every change inside) -> list of failure strings."""
    vs = dd.get("vehicle_status")
    if vs is None or "nav_state" not in vs:
        return ["vehicle_status.nav_state missing: the INDI mode in the window is not checkable"]
    tv = np.asarray(vs["timestamp"], float) * 1e-6
    ns = np.asarray(vs["nav_state"]).astype(int)
    before = np.flatnonzero(tv <= t0)
    held = ns[before[-1]] if before.size else None
    inside = ns[(tv > t0) & (tv < t1)]
    bad = []
    if held != nav_id:
        bad.append(f"nav_state {held} at the window start, not {nav_id} (INDI)")
    if inside.size and np.any(inside != nav_id):
        bad.append(f"nav_state left {nav_id} inside the window (values {sorted(set(inside.tolist()))})")
    return bad


def run_flags(dd, t0, t1, nav_id=INDI_NAV_STATE):
    """GATES G2 validity over [t0, t1) on what the log carries: indi_control_status fault bits (mode_active, allocator_valid,
    setpoint_hold, saturation share, rpm stale/frozen) via g2_accel_cell.run_validity (its landed rule dropped: amendment, the
    mode is only entered airborne), plus nav_state."""
    return [f for f in AC.run_validity(dd, t0, t1) if "landed" not in f] + mode_validity(dd, t0, t1, nav_id)


# ------------------------------------------------------------------ estimator
def excited_bins(t_d, d, Tp, t0, fmin, fmax):
    """Bins k/Tp of the second period of the csv d with |D| > 0.1 max inside [fmin, fmax] (the generator's own bin set)."""
    m = (t_d >= t0 + Tp) & (t_d < t0 + 2 * Tp)
    nb = np.arange(int(np.floor(0.9 * fmin * Tp)), int(np.ceil(1.1 * fmax * Tp)) + 1)
    nb = nb[nb >= 1]
    f = nb / Tp
    D = np.abs(K.dft(t_d[m], d[m], f, np.gradient(t_d[m]))[0])
    sel = (D > 0.1 * D.max()) & (f >= fmin - 1e-9) & (f <= fmax + 1e-9)
    return f[sel]


def ls_phasors(t, sigs, f, t0):
    """Joint least-squares phasors of the signals at the frequencies f on samples t (offset + slope + cos/sin of every f).
    -> complex [n_sig, n_f], x ~ Re(a exp(j 2 pi f (t - t0)))."""
    tt = t - t0
    cols = [np.ones_like(tt), (tt - tt.mean()) / max(np.ptp(tt), 1e-9)]
    for fi in f:
        cols += [np.cos(2 * np.pi * fi * tt), np.sin(2 * np.pi * fi * tt)]
    A = np.column_stack(cols)
    coef = np.linalg.lstsq(A, np.column_stack(sigs), rcond=None)[0]
    cc, ss = coef[2::2], coef[3::2]
    return (cc - 1j * ss).T


def frf_rate(t, d, c, f, Tp, np_, t0, tau=0.0):
    """Periods 2..np_: per-period phasors D, C, V = C + D. -> G = C/D (period average), coh_c, coh_v, D (for sizing).
    tau > 0 (yaw, tau = G2/G1 [s]): the break signal is the plant-input torque Ue = (1 + j w tau) U, w = 2 pi f (phasors are
    Re(a exp(j w t)), so d/dt = j w); C is replaced by Ue per period before G, V = Ue + D and both coherences. tau = 0: no change."""
    D, C = [], []
    for p in range(1, np_):
        m = (t >= t0 + p * Tp) & (t < t0 + (p + 1) * Tp)
        a = ls_phasors(t[m], [d[m], c[m]], f, t0 + p * Tp)
        D.append(a[0]); C.append(a[1])
    D, C = np.array(D), np.array(C)
    if tau:
        C = C * (1.0 + 1j * 2.0 * np.pi * np.asarray(f, float) * tau)
    V = C + D
    sdd = (np.abs(D) ** 2).sum(0)
    G = (C * D.conj()).sum(0) / sdd
    coh = lambda Z: np.abs((Z * D.conj()).sum(0)) ** 2 / ((np.abs(Z) ** 2).sum(0) * sdd)  # noqa: E731
    return G, coh(C), coh(V), D


def loop_gain(G):
    """v = c + d, L = -c / v with G = c / d:  L = -G / (1 + G)."""
    return -G / (1.0 + G)


def score_cell(t_c, c, t_d, d_norm, Tp, np_=3, rate_hz=800.0, latency_ms=0.0, fmin=FMIN, fmax=FMAX, flags=None, d_extra=None, *, tau):
    """One axis. t_c/c: status samples (normalised torque), t_d/d_norm: injected torque on the csv ticks normalised to the same
    units; flags: validity failures from run_flags() (each -> INVALID). d_extra: dict of checks on d (leakage etc.) from main().
    tau: yaw spin-up time constant G2/G1 [s] (Ue = (1 + j w tau) U break signal, A-69); 0 for roll / pitch.
    tau is required (keyword): no silent tau = 0 default."""
    if not (Tp and Tp > 0):
        raise Refuse("Tp (multisine period, s) is required")
    if np_ < MIN_PERIODS:
        raise Refuse(f"NP = {np_} < {MIN_PERIODS}: with one scored period the cross-period coherence is identically 1")
    res = {"Tp_s": Tp, "NP": np_, "valid": True, "flags": [], "rate_hz_dm_threshold": rate_hz, "band_hz": [fmin, fmax],
           "dm_min_s": 2.0 / rate_hz + latency_ms * 1e-3, "tau_spinup_s": float(tau)}

    def bad(msg):
        res["valid"] = False
        res["flags"].append(msg)

    for fl in (flags or []):
        bad("run validity: " + fl)
    try:
        t0, t1 = AC.window_of(t_d, d_norm)
    except SystemExit:
        raise Refuse("no torque disturbance on this axis in disturbance.csv")
    res["window_s"] = [float(t0), float(t1)]
    if t1 - t0 < 0.98 * np_ * Tp:
        bad(f"injection window {t1 - t0:.2f} s shorter than NP x Tp = {np_ * Tp:.2f} s (injection cut short)")
    res["periodicity_resid"] = AC.periodicity_residual(t_d, d_norm, t0, Tp, np_)
    if res["periodicity_resid"] > PERIOD_RES_MAX:
        bad(f"d not periodic with Tp = {Tp:.3f} s (residual {res['periodicity_resid']:.3f}): wrong Tp or NP")
    for k, v in (d_extra or {}).items():
        res[k] = v
    if res.get("leak_ratio", 0.0) > LEAK_MAX:
        bad(f"injected torque leaks into the other body axes (rms ratio {res['leak_ratio']:.3f} > {LEAK_MAX}): attitude rotation or wrong axis")
    ok = np.isfinite(c)
    w = (t_c >= t0) & (t_c < t0 + np_ * Tp)
    t, cw = t_c[w], c[w]
    if t.size < 50 or np.any(np.diff(t) <= 0):
        bad("c timestamps empty or not strictly increasing in the window")
        return res
    if not ok[w].all():
        bad("c is NaN inside the window")
        return res
    dt = np.diff(t)
    med = float(np.median(dt))
    res["c_rate_hz"], res["c_max_gap_s"] = 1.0 / med, float(dt.max())
    if dt.max() > GAP_MAX_S:
        bad(f"gap {dt.max() * 1e3:.1f} ms > {GAP_MAX_S * 1e3:g} ms (3 status periods) in c")
    if t[0] > t0 + 0.05 or t[-1] < t0 + np_ * Tp - 0.05:
        bad(f"c covers only {t[0] - t0:.2f}..{t[-1] - t0:.2f} s of the {np_ * Tp:g} s window (log ends early or c starts late)")
    if fmax > FMAX_OVER_STATUS * res["c_rate_hz"]:
        bad(f"fmax {fmax:g} Hz > {FMAX_OVER_STATUS} x status rate {res['c_rate_hz']:.1f} Hz (plain sample, aliasing)")
    if fmax > FMAX_OVER_CTRL * rate_hz:
        bad(f"fmax {fmax:g} Hz > {FMAX_OVER_CTRL} x controller rate {rate_hz:g} Hz (GATES G2)")
    f = excited_bins(t_d, d_norm, Tp, t0, fmin, fmax)
    if f.size < MIN_BINS:
        bad(f"only {f.size} excited bins in {fmin}..{fmax} Hz")
        return res
    d = np.interp(t, t_d, d_norm)
    G, cc, cv, D = frf_rate(t, d, cw, f, Tp, np_, t0, tau)
    L = loop_gain(G)
    coh = np.minimum(cc, cv)
    keep = coh >= K.COH_MIN
    mg = K.margins(f[keep], L[keep])
    # GATES G2 estimator ("points kept only where coherence >= 0.8, and >= 0.9 within one decade of each crossover", as in
    # margins_est._finish): lines inside that window with coherence < 0.9 are DROPPED, not a run failure (D-AUTO-B-G2ACCELZ, same as
    # g2_accel_cell). The crossovers move when lines are dropped, so repeat until the kept set is stable; margins and GM use kept lines only.
    dropped = np.zeros(len(f), bool)
    for _ in range(len(f) + 1):
        near = np.zeros(len(f), bool)
        for fc in list(mg["wc"]) + list(mg["wpi"]):
            near |= np.abs(np.log10(f / fc)) <= NEAR_DECADE
        new_drop = keep & near & (coh < COH_NEAR)
        if not new_drop.any():
            break
        dropped |= new_drop
        keep = keep & ~new_drop
        if keep.sum() < 2:                       # nothing left to score: "no coherent bins" below (INVALID)
            break
        mg = K.margins(f[keep], L[keep])
    res.update(pm_deg=mg["pm"], dm_s=mg["dm"], ms=mg["ms"], crossover_hz=[float(x) for x in mg["wc"]],
               phase_crossing_hz=[float(x) for x in mg["wpi"]], n_kept=int(keep.sum()), n_excited=int(f.size),
               f_hz=f.tolist(), coh_bins=coh.tolist(), L=[[float(x.real), float(x.imag)] for x in L],
               g_low=[float(abs(G[0])), float(np.degrees(np.angle(G[0])))])   # |c/d| at the lowest bin: scale diagnostic (~1 with high loop gain)
    res["coherence"] = {"min_kept": float(coh[keep].min()) if keep.any() else float("nan"), "median_all": float(np.median(coh)),
                        "min_all": float(coh.min()), "n_dropped_near_crossover": int(dropped.sum()),
                        "dropped_hz": f[dropped].tolist(), "dropped_coherence": coh[dropped].tolist()}
    if dropped.any():
        res["flags"].append(f"{int(dropped.sum())} line(s) with coherence < {COH_NEAR} within one decade of a crossover dropped "
                            f"({', '.join(f'{x:.2f} Hz' for x in f[dropped])}); margins on the kept lines")
    if keep.sum() < 2:
        bad("no coherent bins")
        res["pass"] = False
        return res
    # the run is invalid only if the crossover region keeps fewer than MIN_SIDE_LINES coherent lines on either side. A side that the
    # excited band itself cannot fill (crossing at the band edge: e.g. the roll / pitch low-frequency phase wrap at ~1.06 Hz has one excited
    # line below it, a 50 ms loop crosses -180 deg at ~40 Hz of a 1..60 Hz band) needs min(MIN_SIDE_LINES, excited lines there): the rule
    # judges what the 0.9 drop leaves, not the excitation geometry.
    for fc in res["crossover_hz"] + res["phase_crossing_hz"]:
        w_lo = (f < fc) & (f >= fc / 10 ** COUNT_HALF_DECADE)
        w_hi = (f > fc) & (f <= fc * 10 ** COUNT_HALF_DECADE)
        lo, hi = keep & w_lo, keep & w_hi
        need_lo, need_hi = min(MIN_SIDE_LINES, int(w_lo.sum())), min(MIN_SIDE_LINES, int(w_hi.sum()))
        if lo.sum() < need_lo or hi.sum() < need_hi:
            bad(f"fewer than {MIN_SIDE_LINES} coherent lines on each side of crossover {fc:.2f} Hz within "
                f"{fc / 10 ** COUNT_HALF_DECADE:.2f}..{fc * 10 ** COUNT_HALF_DECADE:.2f} Hz ({int(lo.sum())} below of {int(w_lo.sum())} excited, "
                f"{int(hi.sum())} above of {int(w_hi.sum())} excited): re-fly, not a failure")
            break
    # ---- GM, Q13 A: classic + phase plateau (|L| < 1) + gain reduction (|L| > 1), worst of the three
    fk, Lk = f[keep], L[keep]
    gm = PK.analyse(fk, 20 * np.log10(np.abs(Lk)), np.degrees(np.angle(Lk)))
    res.update(gm_classic_db=gm["classic"], gm_plateau_db=gm["plateau"], gm_reduction_db=gm["red"], gm_db=gm["worst"])
    no_gc = bool(np.isnan(mg["pm"]))
    if no_gc:
        bad("no gain crossover inside the excited band: INVALID (wrong d scale, loop gain out of range, or no rejection)")
    gm_gt = float("nan")
    if gm["worst"] is None and not no_gc:
        top = fk >= fmax / 2
        gm_gt = float(-20 * np.log10(np.max(np.abs(Lk[top])))) if top.any() else float("nan")
        res["flags"].append(f"no phase crossover inside the band: GM reported as > {gm_gt:.1f} dB (PM and DM computed)")
        if not (gm_gt >= GM_MIN_DB):
            bad(f"no phase crossover and |L| above the gain crossover leaves only GM > {gm_gt:.1f} dB < {GM_MIN_DB}: GM not established")
    res["gm_lower_bound_db"] = gm_gt
    dm_min = res["dm_min_s"]
    ok_gm = bool((gm["worst"] >= GM_MIN_DB) if gm["worst"] is not None else (gm_gt >= GM_MIN_DB))
    ok_pm = bool(not no_gc and mg["pm"] >= PM_MIN_DEG)
    ok_dm = bool(not no_gc and mg["dm"] >= dm_min)
    res["checks"] = {"gm": ok_gm, "pm": ok_pm, "dm": ok_dm, "no_gain_crossover": no_gc}
    res["pass"] = bool(res["valid"] and ok_gm and ok_pm and ok_dm)
    return res


# ------------------------------------------------------------------ IO
def find_ulg(path):
    if os.path.isdir(path):
        for name in ("flight.ulg",):
            if os.path.exists(os.path.join(path, name)):
                return os.path.join(path, name)
        g = sorted(glob.glob(os.path.join(path, "*.ulg")))
        if len(g) == 1:
            return g[0]
        raise Refuse(f"no flight.ulg (or exactly one *.ulg) in {path}")
    if not os.path.exists(path):
        raise Refuse(f"{path} not found")
    return path


TOPICS = ["indi_control_status", "vehicle_attitude", "vehicle_status", "vehicle_land_detected", "esc_status", "actuator_motors"]


def read_ulog(path):
    """ulog -> (topics of instance 0, parameters). Any read problem (corrupt / truncated file, no data) -> Refuse (INVALID)."""
    try:
        from pyulog import ULog
        ul = ULog(path, TOPICS)
        dd = {d.name: d.data for d in ul.data_list if d.multi_id == 0}
        params = dict(ul.initial_parameters)
        for ch in ul.changed_parameters:
            params[ch[1]] = ch[2]
    except Refuse:
        raise
    except Exception as e:  # noqa: BLE001  (pyulog raises TypeError / ValueError / struct.error ... on a bad file)
        raise Refuse(f"log unreadable ({path}): {type(e).__name__}: {e}")
    if not dd:
        raise Refuse(f"log {path} holds none of the scorer's topics ({', '.join(TOPICS)})")
    if getattr(ul, "file_corruption", False):
        dd["_file_corruption"] = True
    return dd, params


def hole_summary(ulg, t0, t1):
    """Per-run hole reporter (bench/hole_report.py) on the whole log, reported next to the cell; a failure is listed, not scored
    (the cell's own c-gap check is the validity rule)."""
    try:
        import hole_report as H
        topics, ts, te, drops, win = H.load_ulog_ex(ulg)
        rep = H.analyse(topics, ts, te, drops, win)
        return {"pass": bool(rep.get("pass")), "keys": {k: rep[k] for k in ("sim", "controller", "logger") if k in rep}}
    except Exception as e:  # noqa: BLE001  (reporter is auxiliary; its own failure is reported, not hidden)
        return {"pass": None, "error": f"{type(e).__name__}: {e}"}


def score_run(dd, params, t_d, tau_enu, axis, inertia, g1, Tp, np_, rate_hz, latency_ms, fmin, fmax, c_source="measured", c_time="sample", g2=0.0):
    """All data in memory -> result dict for one axis (primary c_source plus a cross-check). Missing topic / field / parameter -> Refuse."""
    i = AXES[axis]
    if axis in G2_PARAM and not g2 > 0:
        raise Refuse(f"{axis}: G2 must be > 0 (got {g2}): the yaw loop break needs Ue = (1 + j w G2/G1) U")
    tau = g2 / g1 if g2 else 0.0     # yaw: spin-up time constant G2_Y / G1_Y (the same G1_Y that scales d); 0 for roll / pitch
    tau_b = body_torque(t_d, tau_enu, dd)
    scale = float(inertia[i]) * g1
    d = tau_b[:, i] / scale
    others = np.delete(tau_b, i, axis=1) / scale
    nz = np.abs(d) > 1e-9
    leak = float(np.sqrt(np.mean(others[nz] ** 2)) / max(np.sqrt(np.mean(d[nz] ** 2)), 1e-12)) if nz.any() else float("nan")
    d_extra = {"leak_ratio": leak, "d_rms_norm": float(np.sqrt(np.mean(d[nz] ** 2))) if nz.any() else float("nan"),
               "d_scale_nm_per_unit": scale}
    t_c, c, info = commanded_torque(dd, axis, c_source, c_time, params)
    info["log_file_corruption"] = bool(dd.get("_file_corruption", False))
    t0, t1 = AC.window_of(t_d, d) if nz.sum() >= 10 else (None, None)
    if t0 is None:
        raise Refuse("no torque disturbance on this axis in disturbance.csv")
    fl = run_flags(dd, t0, t0 + np_ * Tp)
    bad_t = info.pop("bad_t", None)
    if bad_t is not None:
        nb = int(np.sum((bad_t >= t0) & (bad_t < t0 + np_ * Tp)))
        info["esc_bad_samples_in_window"] = nb
        if nb:
            fl.append(f"esc_status: {nb} sample(s) with an offline ESC, a failed frame (error count) or an implausible speed in the window")
        rel = measured_vs_status(t_c, c, dd, axis, t0, t0 + np_ * Tp)
        info["rpm_vs_status_torque_rel_rms"] = rel
        if rel is not None and rel > TM_CHECK_MAX:
            fl.append(f"B u(rpm) disagrees with the logged torque_measured (rel rms {rel:.2f} > {TM_CHECK_MAX}): wrong B, MC_INDI_W_MAX, motor order or axis")
    res = score_cell(t_c, c, t_d, d, Tp, np_, rate_hz, latency_ms, fmin, fmax, fl, d_extra, tau=tau)
    res["c_info"] = info
    alt_src = "command" if c_source == "measured" else "measured"
    try:
        t_a, c_a, _ = commanded_torque(dd, axis, alt_src, c_time, params)
        ra = score_cell(t_a, c_a, t_d, d, Tp, np_, rate_hz, latency_ms, fmin, fmax, fl, d_extra, tau=tau)
        res["alt"] = {"c_source": alt_src, **{k: ra.get(k) for k in ("pm_deg", "gm_db", "dm_s", "pass", "valid")}}
    except Exception as e:  # noqa: BLE001  (cross-check only: its failure is reported in the result, never swallowed)
        res["alt"] = {"c_source": alt_src, "error": f"{type(e).__name__}: {e}"}
    return res


def fmt(v, p=2, s=1.0):
    return "NaN" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v * s:.{p}f}"


def verdict_of(res):
    if not res.get("valid", False):
        return "INVALID"
    return "PASS" if res.get("pass") else "FAIL"


def block(name, axis, res, extra):
    v = verdict_of(res)
    L = [f"G2 rate cell {name}  axis {axis}  -> {v}",
         f"  c: {res.get('c_info')}  rate {extra['rate_hz']:g} Hz  d scale {extra['scale']:.4f} N m per unit (I {extra['inertia_src']}, {extra['g1_src']})"]
    if res.get("tau_spinup_s"):
        L.append(f"  yaw loop break at Ue = (1 + j w tau) U, tau = G2/G1 = {res['tau_spinup_s'] * 1e3:.2f} ms (A-69)")
    if "pm_deg" in res:
        L += [f"  PM {fmt(res['pm_deg'])} deg (>= {PM_MIN_DEG:g})   GM {fmt(res.get('gm_db'))} dB (>= {GM_MIN_DB:g}; classic {fmt(res.get('gm_classic_db'))}, "
              f"plateau {fmt(res.get('gm_plateau_db'))}, reduction {fmt(res.get('gm_reduction_db'))})   DM {fmt(res['dm_s'], 2, 1e3)} ms (>= {fmt(res['dm_min_s'], 2, 1e3)})",
              f"  crossover Hz {','.join(f'{x:.2f}' for x in res['crossover_hz']) or 'none'}  phase crossing Hz {','.join(f'{x:.2f}' for x in res['phase_crossing_hz']) or 'none'}  "
              f"bins kept {res['n_kept']}/{res['n_excited']}  coherence min kept {fmt(res['coherence']['min_kept'], 3)}  |c/d| lowest bin {fmt(res['g_low'][0], 3)}",
              f"  leak {fmt(res.get('leak_ratio'), 3)}  periodicity {fmt(res.get('periodicity_resid'), 3)}  d rms {fmt(res.get('d_rms_norm'), 4)} (normalised)"]
    if res.get("alt"):
        a = res["alt"]
        L.append(f"  cross-check c = {a['c_source']}: " + (a["error"] if "error" in a else f"PM {fmt(a['pm_deg'])} GM {fmt(a['gm_db'])} DM {fmt(a['dm_s'], 2, 1e3)} ms valid {a['valid']}"))
    if extra.get("holes") is not None:
        L.append(f"  hole report: {extra['holes']}")
    for fl in res["flags"]:
        L.append(f"  flag: {fl}")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run", help="run folder (flight.ulg, disturbance.csv, disturbance.log, run.json) or a .ulg")
    ap.add_argument("--axis", required=True, choices=sorted(AXES))
    ap.add_argument("--dist-csv", default=None)
    ap.add_argument("--Tp", type=float, default=None, help="multisine period [s] (default: run folder disturbance_summary.json, else 10)")
    ap.add_argument("--np", type=int, default=None, help="periods (default: disturbance_summary.json, else 3)")
    ap.add_argument("--fmin", type=float, default=FMIN)
    ap.add_argument("--fmax", type=float, default=FMAX)
    ap.add_argument("--rate-hz", type=float, default=800.0, help="controller rate: DM threshold 2 periods and fmax <= 0.4 x rate")
    ap.add_argument("--latency-ms", type=float, default=0.0, help="telemetry latency added to the DM threshold")
    ap.add_argument("--c-source", choices=SOURCES, default="measured", help="measured: B u(rpm) at the esc_status rate (primary, S315 M1)")
    ap.add_argument("--c-time", choices=("sample", "publish"), default="sample")
    ap.add_argument("--inertia", type=float, nargs=3, default=None, metavar=("IXX", "IYY", "IZZ"), help="WHOLE-BODY inertia (default: disturbance.log inertia_total)")
    ap.add_argument("--g2", type=float, default=None, help="override MC_INDI_G2_Y of the log (yaw only; tau = G2/G1)")
    ap.add_argument("--g1", type=float, default=None, help="override MC_INDI_G1_* of the log [rad/s^2 per unit torque]")
    ap.add_argument("--nav-state", type=int, default=INDI_NAV_STATE)
    ap.add_argument("--no-holes", action="store_true")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    a = ap.parse_args(argv)
    summary = {"verdict": "INVALID", "axis": a.axis, "run": a.run}
    try:
        ulg = find_ulg(a.run)
        run_dir = os.path.dirname(os.path.abspath(ulg))
        meta = {}
        for fn in ("run.json", "disturbance_summary.json"):
            try:
                meta[fn] = json.load(open(os.path.join(run_dir, fn)))
            except (OSError, ValueError):
                meta[fn] = {}
        ds = meta["disturbance_summary.json"]
        Tp = a.Tp if a.Tp is not None else float(ds.get("Tp", 10.0))
        np_ = a.np if a.np is not None else int(ds.get("np", 3))
        if ds.get("axis") not in (None, a.axis):
            raise Refuse(f"disturbance_summary.json says the injected axis is {ds.get('axis')}, not {a.axis}")
        t_d, tau_enu = load_disturbance(a.dist_csv or os.path.join(run_dir, "disturbance.csv"))
        dd, params = read_ulog(ulg)
        inertia, isrc = find_inertia(run_dir, a.inertia)
        g1, gsrc = find_g1(params, a.axis, a.g1)
        g2, g2src = find_g2(params, a.axis, a.g2)
        res = score_run(dd, params, t_d, tau_enu, a.axis, inertia, g1, Tp, np_, a.rate_hz, a.latency_ms, a.fmin, a.fmax, a.c_source, a.c_time, g2)
        res["g2"], res["g2_src"] = g2, g2src
        mv = (meta["run.json"].get("model_variant") or {}).get("scale") if isinstance(meta["run.json"].get("model_variant"), dict) else None
        res["model_variant_scale"] = mv
        extra = {"rate_hz": a.rate_hz, "scale": float(inertia[AXES[a.axis]]) * g1, "inertia_src": isrc, "g1_src": gsrc, "holes": None}
        if not a.no_holes:
            hs = hole_summary(ulg, *res["window_s"])
            res["holes"] = hs
            extra["holes"] = f"pass {hs['pass']}" + (f" ({hs['error']})" if "error" in hs else "")
        out = block(os.path.basename(ulg), a.axis, res, extra)
        summary.update(verdict=verdict_of(res), **{k: res.get(k) for k in (
            "pm_deg", "gm_db", "gm_classic_db", "gm_plateau_db", "gm_reduction_db", "dm_s", "dm_min_s", "crossover_hz", "n_kept", "n_excited",
            "flags", "valid", "pass", "alt", "holes", "leak_ratio", "c_info", "periodicity_resid")}, g1=g1, inertia_kgm2=float(inertia[AXES[a.axis]]),
            g2=g2, tau_spinup_s=res.get("tau_spinup_s"), coherence=res.get("coherence"), rate_hz=a.rate_hz, Tp=Tp, np=np_, band_hz=[a.fmin, a.fmax])
        if a.out_json:
            json.dump(res, open(a.out_json, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
        if a.out_md:
            open(a.out_md, "w").write(out + "\n")
    except Refuse as e:
        out = f"G2 rate cell {a.run}  axis {a.axis} -> INVALID\n  refused: {e}"
        summary["flags"] = [f"refused: {e}"]
    except (Exception, SystemExit) as e:  # noqa: BLE001  S315 M3: a crash or a helper's sys.exit is INVALID with its reason, never exit 1 (= FAIL)
        msg = f"{type(e).__name__}: {e}"
        out = f"G2 rate cell {a.run}  axis {a.axis} -> INVALID\n  tool error: {msg}"
        summary["verdict"], summary["flags"] = "INVALID", [f"tool error: {msg}"]
    print(out)
    print(json.dumps(summary, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    return {"PASS": 0, "FAIL": 1}.get(summary["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main())
