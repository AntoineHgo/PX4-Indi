#!/usr/bin/env python3
"""G2 rate-loop cell scorer, key 1, for the INDI flight mode (mc_indi_control), rows roll / pitch / yaw (S312).

Loop definition (MODE_GATE_AMENDMENTS.md G2 rate row; the v1 M3a torque-setpoint break and MC_INDI_INJ_* are gone):
    d = sim PHYSICAL torque disturbance at the plant (bench/disturbance.py --profile torque_multisine, gz world frame, applied
        within one sim step), rotated here to the FRD body frame with the logged vehicle_attitude and normalised,
    c = module torque from indi_control_status (normalised torque, body FRD),
    v = c + d,   L = -c / v   per excited bin (G = C/D period-averaged, L = -G / (1 + G)).
Conversion chain (units): d [N m, gz ENU world] -> NED (N = ty, E = tx, D = -tz) -> body FRD with R(q)^T, q = vehicle_attitude
(FRD -> NED) lerped onto the csv ticks -> axis component -> d_n = d / (I_axis * G1_axis) [-]  with
    I_axis = base_link inertia of the BASE SDF from disturbance.log ("inertia (ixx, iyy, izz)"), deliberately NOT scaled by a
             run.json model_variant: the normalisation is the controller's view (nominal plant), a variant is a plant mismatch;
    G1_axis = MC_INDI_G1_R / _P / _Y from the log parameters [rad/s^2 per unit normalised torque].
c = torque_measured + torque_increment (the module torque setpoint, --c-source setpoint, key-1 definition) or torque_measured alone
(--c-source measured: torque the actuators actually produce, the exact series-injection signal when d enters after the actuator;
reported next to the primary as a cross-check, never used for the verdict unless selected). c is stamped timestamp_sample (the
gyro sample the status is based on, --c-time sample) or the publish time (--c-time publish).

c is a PLAIN 100 Hz sample (status publish interval 10 ms, no anti-alias), so the band is 1 .. 40 Hz (fmax <= 0.45 x status rate and
<= 0.4 x controller rate). FRFs: per scored period (2..NP) a joint least-squares fit of all excited bins on the status samples
(not a DFT: at 2.5 samples per cycle the trapezoid DFT leaks), G and coherence across periods as g2_accel_cell.frf_accel.
Margins: PM / DM / crossovers from g2_key2_outer_s164.margins; GM as owner Q13 A (g2_plateau_key2_s175.analyse): classic GM,
phase-plateau GM over |L| < 1 and gain-reduction margin for |L| > 1 within 10 deg of -180, worst of them >= 6 dB.
Verdict: GM >= 6 dB, PM >= 45 deg, DM >= 2 / rate + latency. INVALID (never a pass): validity flags, no gain crossover, coherence
< 0.9 within a decade of a crossover, c gap > 3 status periods, d not periodic / leaking to another axis, nav_state != 23 in the window.
Exit 0 PASS, 1 FAIL, 2 INVALID (also any refusal). Last stdout line: one JSON object.
Usage: g2_rate_cell.py RUN_DIR|run.ulg --axis roll|pitch|yaw [--rate-hz 800 --latency-ms 0 --Tp 10 --np 3 --fmin 1 --fmax 40
       --c-source setpoint|measured --c-time sample|publish --out-json F --out-md F --no-holes]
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
INDI_NAV_STATE = 23
GM_MIN_DB, PM_MIN_DEG = 6.0, 45.0
COH_NEAR = 0.9
MIN_PERIODS = 3
FMIN, FMAX = 1.0, 40.0
FMAX_OVER_STATUS = 0.45      # fmax <= this x the status rate (Nyquist 0.5, plain sample)
FMAX_OVER_CTRL = 0.4         # GATES G2: FMAX <= 0.4 x controller rate
LEAK_MAX = 0.1               # rms of the other two body components of d over rms of the excited one
PERIOD_RES_MAX = 0.05
GAP_PERIODS_MAX = 3.0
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
    """-> (I [3] kg m^2 (ixx, iyy, izz), source). --inertia, else the 'inertia (a, b, c)' line of disturbance.log (base SDF)."""
    if override:
        return np.asarray(override, float), "--inertia"
    p = os.path.join(run_dir, "disturbance.log")
    try:
        m = re.search(r"inertia \(([^)]*)\)", open(p).read())
        v = [float(x) for x in m.group(1).split(",")]
        if len(v) == 3 and all(x > 0 for x in v):
            return np.asarray(v), "disturbance.log (base SDF)"
    except (OSError, AttributeError, ValueError):
        pass
    raise Refuse("inertia not found: pass --inertia IXX IYY IZZ (disturbance.log has no 'inertia (...)' line)")


def find_g1(params, axis, override=None):
    if override:
        return float(override), "--g1"
    name = G1_PARAM[axis]
    v = params.get(name)
    if v is None or not float(v) > 0:
        raise Refuse(f"{name} not in the log parameters: pass --g1")
    return float(v), f"log parameter {name}"


# ------------------------------------------------------------------ commanded torque c
def commanded_torque(dd, axis, c_source="setpoint", c_time="sample"):
    """-> (t [s], c [N], info). c normalised torque of `axis` from indi_control_status (fields torque_measured / torque_increment)."""
    st = dd.get("indi_control_status")
    i = AXES[axis]
    need = [f"torque_measured[{i}]"] + ([f"torque_increment[{i}]"] if c_source == "setpoint" else [])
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
    if c_source == "setpoint":
        c = c + np.asarray(st[need[1]], float)
    return t, c, {"c_source": c_source, "fields": need, "c_time": used}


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


def frf_rate(t, d, c, f, Tp, np_, t0):
    """Periods 2..np_: per-period phasors D, C, V = C + D. -> G = C/D (period average), coh_c, coh_v, D (for sizing)."""
    D, C = [], []
    for p in range(1, np_):
        m = (t >= t0 + p * Tp) & (t < t0 + (p + 1) * Tp)
        a = ls_phasors(t[m], [d[m], c[m]], f, t0 + p * Tp)
        D.append(a[0]); C.append(a[1])
    D, C = np.array(D), np.array(C)
    V = C + D
    sdd = (np.abs(D) ** 2).sum(0)
    G = (C * D.conj()).sum(0) / sdd
    coh = lambda Z: np.abs((Z * D.conj()).sum(0)) ** 2 / ((np.abs(Z) ** 2).sum(0) * sdd)  # noqa: E731
    return G, coh(C), coh(V), D


def loop_gain(G):
    """v = c + d, L = -c / v with G = c / d:  L = -G / (1 + G)."""
    return -G / (1.0 + G)


def score_cell(t_c, c, t_d, d_norm, Tp, np_=3, rate_hz=800.0, latency_ms=0.0, fmin=FMIN, fmax=FMAX, flags=None, d_extra=None):
    """One axis. t_c/c: status samples (normalised torque), t_d/d_norm: injected torque on the csv ticks normalised to the same
    units; flags: validity failures from run_flags() (each -> INVALID). d_extra: dict of checks on d (leakage etc.) from main()."""
    if not (Tp and Tp > 0):
        raise Refuse("Tp (multisine period, s) is required")
    if np_ < MIN_PERIODS:
        raise Refuse(f"NP = {np_} < {MIN_PERIODS}: with one scored period the cross-period coherence is identically 1")
    res = {"Tp_s": Tp, "NP": np_, "valid": True, "flags": [], "rate_hz_dm_threshold": rate_hz, "band_hz": [fmin, fmax],
           "dm_min_s": 2.0 / rate_hz + latency_ms * 1e-3}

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
    if dt.max() > GAP_PERIODS_MAX * med:
        bad(f"gap {dt.max() * 1e3:.1f} ms > {GAP_PERIODS_MAX:g} status periods in c")
    if fmax > FMAX_OVER_STATUS * res["c_rate_hz"]:
        bad(f"fmax {fmax:g} Hz > {FMAX_OVER_STATUS} x status rate {res['c_rate_hz']:.1f} Hz (plain sample, aliasing)")
    if fmax > FMAX_OVER_CTRL * rate_hz:
        bad(f"fmax {fmax:g} Hz > {FMAX_OVER_CTRL} x controller rate {rate_hz:g} Hz (GATES G2)")
    f = excited_bins(t_d, d_norm, Tp, t0, fmin, fmax)
    if f.size < MIN_BINS:
        bad(f"only {f.size} excited bins in {fmin}..{fmax} Hz")
        return res
    d = np.interp(t, t_d, d_norm)
    G, cc, cv, D = frf_rate(t, d, cw, f, Tp, np_, t0)
    L = loop_gain(G)
    coh = np.minimum(cc, cv)
    keep = coh >= K.COH_MIN
    mg = K.margins(f[keep], L[keep])
    res.update(pm_deg=mg["pm"], dm_s=mg["dm"], ms=mg["ms"], crossover_hz=[float(x) for x in mg["wc"]],
               phase_crossing_hz=[float(x) for x in mg["wpi"]], n_kept=int(keep.sum()), n_excited=int(f.size),
               f_hz=f.tolist(), L=[[float(x.real), float(x.imag)] for x in L],
               g_low=[float(abs(G[0])), float(np.degrees(np.angle(G[0])))])   # |c/d| at the lowest bin: scale diagnostic (~1 with high loop gain)
    res["coherence"] = {"min_kept": float(coh[keep].min()) if keep.any() else float("nan"), "median_all": float(np.median(coh)),
                        "min_all": float(coh.min())}
    if keep.sum() < 2:
        bad("no coherent bins")
        res["pass"] = False
        return res
    for fc in res["crossover_hz"] + res["phase_crossing_hz"]:
        near = (f >= fc / 10) & (f <= fc * 10)
        if not near.any() or coh[near].min() < COH_NEAR:
            bad(f"coherence < {COH_NEAR} within one decade of crossover {fc:.2f} Hz: re-fly, not a failure")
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


def read_ulog(path):
    from pyulog import ULog
    ul = ULog(path, ["indi_control_status", "vehicle_attitude", "vehicle_status", "vehicle_land_detected"])
    dd = {d.name: d.data for d in ul.data_list if d.multi_id == 0}
    params = dict(ul.initial_parameters)
    for ch in ul.changed_parameters:
        params[ch[1]] = ch[2]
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


def score_run(dd, params, t_d, tau_enu, axis, inertia, g1, Tp, np_, rate_hz, latency_ms, fmin, fmax, c_source, c_time):
    """All data in memory -> result dict for one axis (primary c_source plus the other one as a cross-check)."""
    i = AXES[axis]
    tau_b = body_torque(t_d, tau_enu, dd)
    scale = float(inertia[i]) * g1
    d = tau_b[:, i] / scale
    others = np.delete(tau_b, i, axis=1) / scale
    nz = np.abs(d) > 1e-9
    leak = float(np.sqrt(np.mean(others[nz] ** 2)) / max(np.sqrt(np.mean(d[nz] ** 2)), 1e-12)) if nz.any() else float("nan")
    d_extra = {"leak_ratio": leak, "d_rms_norm": float(np.sqrt(np.mean(d[nz] ** 2))) if nz.any() else float("nan"),
               "d_scale_nm_per_unit": scale}
    t_c, c, info = commanded_torque(dd, axis, c_source, c_time)
    t0, t1 = AC.window_of(t_d, d) if nz.sum() >= 10 else (None, None)
    if t0 is None:
        raise Refuse("no torque disturbance on this axis in disturbance.csv")
    fl = run_flags(dd, t0, t0 + np_ * Tp)
    res = score_cell(t_c, c, t_d, d, Tp, np_, rate_hz, latency_ms, fmin, fmax, fl, d_extra)
    res["c_info"] = info
    alt_src = "measured" if c_source == "setpoint" else "setpoint"
    try:
        t_a, c_a, _ = commanded_torque(dd, axis, alt_src, c_time)
        ra = score_cell(t_a, c_a, t_d, d, Tp, np_, rate_hz, latency_ms, fmin, fmax, fl, d_extra)
        res["alt"] = {"c_source": alt_src, **{k: ra.get(k) for k in ("pm_deg", "gm_db", "dm_s", "pass", "valid")}}
    except Refuse as e:
        res["alt"] = {"c_source": alt_src, "error": str(e)}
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
    ap.add_argument("--c-source", choices=("setpoint", "measured"), default="setpoint")
    ap.add_argument("--c-time", choices=("sample", "publish"), default="sample")
    ap.add_argument("--inertia", type=float, nargs=3, default=None, metavar=("IXX", "IYY", "IZZ"))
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
        res = score_run(dd, params, t_d, tau_enu, a.axis, inertia, g1, Tp, np_, a.rate_hz, a.latency_ms, a.fmin, a.fmax, a.c_source, a.c_time)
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
            rate_hz=a.rate_hz, Tp=Tp, np=np_, band_hz=[a.fmin, a.fmax])
        if a.out_json:
            json.dump(res, open(a.out_json, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
        if a.out_md:
            open(a.out_md, "w").write(out + "\n")
    except Refuse as e:
        out = f"G2 rate cell {a.run}  axis {a.axis} -> INVALID\n  refused: {e}"
        summary["flags"] = [f"refused: {e}"]
    print(out)
    print(json.dumps(summary, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    return {"PASS": 0, "FAIL": 1}.get(summary["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main())
