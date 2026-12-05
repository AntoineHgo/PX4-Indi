#!/usr/bin/env python3
"""G2.RATE key 2: independent recompute of the rate-loop margins (GM/PM/DM) from a raw ULog.

Written without reading the key-1 margin code. Inputs: <cell dir> holding z.ulg (or the single *.ulg),
disturbance.csv (injected WORLD torque, gz ENU, px4_time_s), disturbance_summary.json (axis, Tp, np, lines).

Loop (GATES G2 break, S315 convention): the injected torque d (normalised: d_n = d_body_axis / (I_total G1))
enters after the actuators, so  v = u + d_n,  u = torque delivered (normalised),  L = -u / v.
Yaw (A-69, S336): the INDI yaw law adds the rotor spin-up term, accel = G1 (u + d) + G2 du/dt, so the plant input is
Ue = (1 + s tau) u with tau = MC_INDI_G2_Y / MC_INDI_G1_Y (log parameters) and the loop is broken at Ue:
v = Ue + d_n, L = -Ue / v. Roll/pitch: tau = 0, unchanged. Missing or <= 0 yaw G2/G1: refuse (exit 2).
u sources: esc (default, rpm -> u_i = clip((rpm 2pi/60 / MC_INDI_W_MAX)^2) -> B u_i, B from CA_ROTOR geometry),
status (indi_control_status torque_measured, 100 Hz), setpoint (torque_measured + torque_increment, 100 Hz).

FRF: window = whole periods 2..np after the injection onset, resampled to 1 kHz, plain DFT, per-line phasors of u
and v. Coherence per line = (P_line - N)/P_line with N the mean power of the unexcited DFT bins within +-0.5 Hz
(SNR/(1+SNR) for a multisine, no per-period averaging). Lines kept at coherence >= 0.8, and >= 0.9 within one
decade (fc/sqrt10..fc*sqrt10) of a crossover:
lines below 0.9 there are dropped, not run-invalidating (D-AUTO-B-G2ACCELZ); invalid only with fewer than 2 kept lines on a
side of a crossover (gain or -180 phase), margins from kept lines only (coherence_rule).
Margins: log-f interpolation of |L| (dB) and unwrapped phase; PM = 180 + arg L at |L| = 1 (worst crossing);
DM = PM / (360 fc); GM = min of classic (arg L = -180 crossing), plateau (|L| < 1 bins within 10 deg of -180)
and gain-reduction (|L| > 1 bins within 10 deg of -180), GATES G2 + Q13 A.
Exit 0 always for a computed row (verdict is the caller's); exit 2 on a read error.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np

FS = 1000.0
AXES = {"roll": 0, "pitch": 1, "yaw": 2}
G1_PARAM = {"roll": "MC_INDI_G1_R", "pitch": "MC_INDI_G1_P", "yaw": "MC_INDI_G1_Y"}
G2_PARAM = {"yaw": "MC_INDI_G2_Y"}      # rotor spin-up term, yaw only (roll/pitch: none, A-69)
COH_MIN, COH_NEAR, PLATEAU_DEG = 0.8, 0.9, 10.0
NEAR_HALF_DEC = 0.5      # counting window fc/sqrt10 .. fc*sqrt10 (D-AUTO-B-G2ACCELZ)
DROP_HALF_DEC = 0.5      # window in which lines < 0.9 coherence are dropped (0.5 as the task text; GATES 'one decade' = 1.0, see COHERENCE_KEY2.md)
MIN_SIDE = 2             # kept lines needed on each side of a crossover inside that decade
NEAR_DECADES = NEAR_HALF_DEC   # legacy fields below use the same half-width
NOISE_HALF_HZ = 0.5


# ------------------------------------------------------------------ core (no I/O)
def window_phasors(x, fs, bins):
    """DFT phasors of x (whole periods) at integer bin indices, amplitude-normalised (x ~ sum a cos)."""
    n = len(x)
    X = np.fft.rfft(x - np.mean(x)) / n
    return X, X[bins] * 2.0


def line_noise(X, bins, nwin, fs):
    """Mean unexcited-bin power within +-NOISE_HALF_HZ of each line (bins of width fs/n)."""
    n = (len(X) - 1) * 2
    df = fs / n
    half = int(round(NOISE_HALF_HZ / df))
    excited = set(int(b) for b in bins)
    out = []
    for b in bins:
        idx = [k for k in range(max(1, b - half), min(len(X), b + half + 1)) if k not in excited]
        out.append(float(np.mean(np.abs(X[idx]) ** 2)))
    return np.array(out)


def frf(u, d, fs, lines_hz, win_s):
    """Return dict with f, L, coherences for whole-period windows u, d (same length)."""
    n = len(u)
    assert abs(n / fs - win_s) < 1.5 / fs, "window not whole periods"
    bins = np.array([int(round(f * win_s)) for f in lines_hz])
    v = u + d
    Xu, U = window_phasors(u, fs, bins)
    Xv, V = window_phasors(v, fs, bins)
    Xd, D = window_phasors(d, fs, bins)
    Nu, Nv = line_noise(Xu, bins, n, fs), line_noise(Xv, bins, n, fs)
    Pu, Pv = np.abs(Xu[bins]) ** 2, np.abs(Xv[bins]) ** 2
    cu = np.clip((Pu - Nu) / np.maximum(Pu, 1e-300), 0, 1)
    cv = np.clip((Pv - Nv) / np.maximum(Pv, 1e-300), 0, 1)
    L = -U / V
    tot = np.sum(np.abs(Xd[1:]) ** 2)
    dfrac = float(np.sum(np.abs(Xd[bins]) ** 2) / tot) if tot > 0 else 0.0
    return dict(f=np.asarray(lines_hz, float), L=L, coh=np.minimum(cu, cv), cu=cu, cv=cv,
                U=U, D=D, d_line_frac=dfrac)


def _wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def spinup_tau(P, axis):
    """tau = G2/G1 for the INDI rotor spin-up term (yaw only; 0.0 for roll/pitch). Refuses (ValueError) on a
    missing or non-positive yaw G2/G1: the old loop break at U must never be used silently for yaw."""
    if axis not in G2_PARAM:
        return 0.0
    g1, g2 = P.get(G1_PARAM[axis]), P.get(G2_PARAM[axis])
    if g1 is None or g2 is None or not (g1 > 0) or not (g2 > 0):
        raise ValueError(f"yaw loop break at the plant input needs {G1_PARAM[axis]}>0 and {G2_PARAM[axis]}>0 in the "
                         f"log parameters (got {g1}, {g2}); refusing (INVALID)")
    return float(g2) / float(g1)


def plant_input(u, fs, tau):
    """Ue = (1 + s tau) U on a whole-period window: yaw accel = G1 (u + d) + G2 du/dt = G1 (Ue + d), Ue = u + tau du/dt.
    Applied bin by bin in the DFT domain (steady-state periodic window), so the noise bins that set the coherence
    are filtered identically to the lines. tau == 0 returns u unchanged (bit-identical)."""
    if tau == 0.0:
        return u
    n = len(u)
    w = 2j * np.pi * np.fft.rfftfreq(n, 1.0 / fs)
    return np.fft.irfft(np.fft.rfft(u) * (1.0 + tau * w), n)


def margins(f, L):
    """Margins from kept lines (f ascending, complex L)."""
    f = np.asarray(f, float)
    mag = 20 * np.log10(np.abs(L))
    ph = np.degrees(np.unwrap(np.angle(L)))
    ph = ph - 360.0 * np.ceil((ph[0] - 90.0) / 360.0)     # first line in (-270, 90]
    lf = np.log10(f)
    cross, pcross = [], []
    for i in range(len(f) - 1):
        if (mag[i] - 0) * (mag[i + 1] - 0) < 0:
            a = (0 - mag[i]) / (mag[i + 1] - mag[i])
            fc = 10 ** (lf[i] + a * (lf[i + 1] - lf[i]))
            phc = ph[i] + a * (ph[i + 1] - ph[i])
            cross.append((fc, 180.0 + phc))
        s0, s1 = ph[i] + 180.0, ph[i + 1] + 180.0
        if s0 * s1 < 0:
            a = -s0 / (s1 - s0)
            mc = mag[i] + a * (mag[i + 1] - mag[i])      # |L| in dB at the -180 crossing
            pcross.append((10 ** (lf[i] + a * (lf[i + 1] - lf[i])), mc))
    near = np.abs(_wrap(ph + 180.0)) <= PLATEAU_DEG
    plateau = [-mag[i] for i in range(len(f)) if near[i] and mag[i] < 0]
    reduct = [mag[i] for i in range(len(f)) if near[i] and mag[i] > 0] + [mc for _, mc in pcross if mc > 0]
    classic = min([-mc for _, mc in pcross if mc < 0], default=None)
    gm_plateau = min(plateau, default=None)
    gm_red = min(reduct, default=None)
    cands = [g for g in (classic, gm_plateau, gm_red) if g is not None]
    out = dict(phase_cross_hz=[c[0] for c in pcross], crossovers_hz=[c[0] for c in cross], pm_list=[c[1] for c in cross],
               gm_classic=classic, gm_plateau=gm_plateau, gm_reduction=gm_red,
               gm=min(cands) if cands else None, pm=None, dm_ms=None, fc_hz=None)
    if cross:
        k = int(np.argmin([c[1] for c in cross]))
        out["pm"], out["fc_hz"] = cross[k][1], cross[k][0]
        dms = [c[1] / (360.0 * c[0]) * 1e3 for c in cross]
        out["dm_ms"] = min(dms)
    return out


def coherence_rule(f, L, coh):
    """GATES estimator rule with the D-AUTO-B-G2ACCELZ precedent. Lines kept at coherence >= 0.8; inside the decade
    fc/sqrt10 .. fc*sqrt10 of every crossover (gain crossover or -180 phase crossing) lines < 0.9 are DROPPED, not
    run-invalidating; margins come from the kept lines only; the crossovers are re-found on the kept lines until
    the kept set is stable. Invalid only if there is no gain crossover or a crossover has fewer than MIN_SIDE kept
    lines on either side inside its decade. A side needs min(2, excited lines on that side) kept lines (band edge, see comment). Returns
    (keep, margins, crossover info, valid, reasons, reasons under the flat-2 reading)."""
    f = np.asarray(f, float)
    keep = coh >= COH_MIN
    m = margins(f[keep], L[keep]) if keep.sum() >= 3 else None
    for _ in range(8):
        if m is None:
            break
        xs = list(m["crossovers_hz"]) + list(m["phase_cross_hz"])
        near = np.zeros(len(f), bool)
        for fx in xs:
            near |= np.abs(np.log10(f / fx)) <= DROP_HALF_DEC
        k2 = (coh >= COH_MIN) & ~(near & (coh < COH_NEAR))
        if np.array_equal(k2, keep) or k2.sum() < 3:
            keep = k2 if k2.sum() >= 3 else keep
            break
        keep = k2
        m = margins(f[keep], L[keep])
    if m is None:
        return keep, margins(f, L), [], False, ["fewer than 3 lines with coherence >= 0.8"], []
    xs = [("gain", x) for x in m["crossovers_hz"]] + [("phase", x) for x in m["phase_cross_hz"]]
    info, reasons, strict_why = [], [], []
    if not m["crossovers_hz"]:
        reasons.append("no gain crossover on the kept lines")
    for kind, fx in xs:
        lo, hi = fx / 10 ** NEAR_HALF_DEC, fx * 10 ** NEAR_HALF_DEC
        below = f[keep & (f >= lo) & (f < fx)]
        above = f[keep & (f > fx) & (f <= hi)]
        info.append(dict(kind=kind, f_hz=float(fx), kept_below=int(len(below)), kept_above=int(len(above)),
                         excited_below=int(np.sum((f >= lo) & (f < fx))), excited_above=int(np.sum((f > fx) & (f <= hi)))))
        # band edge: the excitation cannot give more lines than it excites (a -180 crossing at 1.0-1.26 Hz has the single
        # 1.0 Hz line below it), so a side needs min(MIN_SIDE, excited lines on that side) kept lines; a side with excited
        # lines needs at least one kept (never zero evidence). Reported as strict (flat 2) as well.
        nb, na = info[-1]["excited_below"], info[-1]["excited_above"]
        info[-1].update(need_below=min(MIN_SIDE, nb), need_above=min(MIN_SIDE, na))
        if len(below) < min(MIN_SIDE, nb) or len(above) < min(MIN_SIDE, na) or len(below) < 1 or len(above) < 1:
            reasons.append(f"{kind} crossover {fx:.3g} Hz: kept lines below/above = {len(below)}/{len(above)} "
                           f"(need {min(MIN_SIDE, nb)}/{min(MIN_SIDE, na)}, excited {nb}/{na})")
        if len(below) < MIN_SIDE or len(above) < MIN_SIDE:
            strict_why.append(f"{kind} crossover {fx:.3g} Hz: {len(below)}/{len(above)} kept < {MIN_SIDE}")
    return keep, m, info, not reasons, reasons, strict_why


def analyse(u, d, fs, lines_hz, win_s, nper=2):
    """u, d on whole-period window. Returns row dict (margins on coherent lines + validity)."""
    r = frf(u, d, fs, lines_hz, win_s)
    f, L, coh = r["f"], r["L"], r["coh"]
    keep2, m2, xinfo, valid_coh, why, strict_why = coherence_rule(f, L, coh)
    fcs2 = m2["crossovers_hz"]
    near2 = np.zeros(len(f), bool)
    for fc in fcs2:
        near2 |= np.abs(np.log10(f / fc)) <= NEAR_DECADES
    strict = bool(fcs2) and bool(np.all(coh[near2] >= COH_NEAR))
    # core (legacy, informational): the two lines bracketing each crossover are kept and >= 0.9
    core = bool(fcs2)
    for fc in fcs2:
        i = int(np.searchsorted(f, fc))
        for j in (i - 1, i):
            if not (0 <= j < len(f) and coh[j] >= COH_NEAR):
                core = False
    # repeatability coherence (period-to-period phasors of u and v), reported next to the noise-based one
    seg = len(u) // nper
    bins = np.array([int(round(x * seg / fs)) for x in f])
    g = []
    for sig in (u, u + d):
        P = np.array([np.fft.rfft(sig[j * seg:(j + 1) * seg] - np.mean(sig[j * seg:(j + 1) * seg]))[bins] for j in range(nper)])
        g.append(np.abs(P.sum(0)) ** 2 / (nper * np.sum(np.abs(P) ** 2, 0)))
    coh_rep = np.minimum(*g)
    # wide rule: lines within one decade of any gain crossover OR phase crossing must be >= 0.9
    wide = np.zeros(len(f), bool)
    for fx in list(m2["crossovers_hz"]) + list(m2["phase_cross_hz"]):
        wide |= np.abs(np.log10(f / fx)) <= 1.0     # legacy full-decade reporting field
    row = dict(m2)
    row.update(valid_coh=bool(valid_coh), invalid_reasons=why, crossover_lines=xinfo,
               valid_coh_flat2=not strict_why, flat2_reasons=strict_why)
    row.update(valid_wide_noise=bool(m2["crossovers_hz"]) and bool(np.all(coh[wide] >= COH_NEAR)),
               valid_wide_rep=bool(m2["crossovers_hz"]) and bool(np.all(coh_rep[wide] >= COH_NEAR)),
               coh_rep_min_all=float(coh_rep.min()), coh_rep_min_wide=float(coh_rep[wide].min()) if wide.any() else None,
               coh_min_wide=float(coh[wide].min()) if wide.any() else None,
               bad_wide_noise_hz=[float(x) for x in f[wide & (coh < COH_NEAR)]],
               bad_wide_rep_hz=[float(x) for x in f[wide & (coh_rep < COH_NEAR)]])
    row.update(n_lines=int(len(f)), n_kept=int(keep2.sum()), coh_min_all=float(coh.min()),
               coh_min_near=float(coh[near2].min()) if near2.any() else None,
               valid_strict=strict, valid_core=core, d_line_frac=r["d_line_frac"],
               dropped_hz=[float(x) for x in f[~keep2]],
               g_low_abs=float(abs(r["U"][0] / r["D"][0])), g_low_phase_deg=float(np.degrees(np.angle(r["U"][0] / r["D"][0]))))
    row["_lines"] = dict(f=f.tolist(), mag_db=(20 * np.log10(np.abs(L))).tolist(),
                         ph_deg=np.degrees(np.angle(L)).tolist(), coh=coh.tolist(), coh_rep=coh_rep.tolist())
    return row


# ------------------------------------------------------------------ I/O
def _grid_interp(t, y, tg):
    return np.interp(tg, t, y)


def _quat_interp(t, q, tg):
    q = q.copy()
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    out = np.stack([np.interp(tg, t, q[:, k]) for k in range(4)], 1)
    return out / np.linalg.norm(out, axis=1, keepdims=True)


def _rot_T_apply(q, vec):
    """Apply R(q)^T (body->NED rotation transposed: NED -> body FRD) to vec (n,3)."""
    w, x, y, z = q.T
    R = np.empty((len(q), 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z); R[:, 0, 1] = 2 * (x * y - w * z); R[:, 0, 2] = 2 * (x * z + w * y)
    R[:, 1, 0] = 2 * (x * y + w * z); R[:, 1, 1] = 1 - 2 * (x * x + z * z); R[:, 1, 2] = 2 * (y * z - w * x)
    R[:, 2, 0] = 2 * (x * z - w * y); R[:, 2, 1] = 2 * (y * z + w * x); R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return np.einsum("nji,nj->ni", R, vec)


def geometry_B(P, n=4):
    px = np.array([P[f"CA_ROTOR{i}_PX"] for i in range(n)])
    py = np.array([P[f"CA_ROTOR{i}_PY"] for i in range(n)])
    km = np.array([P[f"CA_ROTOR{i}_KM"] for i in range(n)])
    r = np.hypot(px, py)
    return np.c_[-0.5 * py / r, 0.5 * px / r, 0.25 * np.sign(km)]   # (4,3): u_i -> normalised torque


def find_ulg(d):
    if d.endswith(".ulg"):
        return d
    for n in ("z.ulg", "flight.ulg"):
        if os.path.exists(os.path.join(d, n)):
            return os.path.join(d, n)
    c = [x for x in os.listdir(d) if x.endswith(".ulg")]
    if len(c) != 1:
        raise SystemExit(f"no unique ulg in {d}")
    return os.path.join(d, c[0])


def build_signals(cell, axis, source="esc", att="truth"):
    from pyulog import ULog
    ulg = ULog(find_ulg(cell))
    P = ulg.initial_parameters
    summ = json.load(open(os.path.join(cell, "disturbance_summary.json")))
    Tp, npd = float(summ["Tp"]), int(summ["np"])
    lines = list(summ["freqs_hz"])
    itot = summ["inertia_total"]
    k = AXES[axis]
    g1 = P[G1_PARAM[axis]]
    tau = spinup_tau(P, axis)
    csv = np.loadtxt(os.path.join(cell, "disturbance.csv"), delimiter=",", skiprows=1)
    tc = csv[:, 1]
    t0 = float(tc[0])
    flags = []
    t_a, t_b = t0 + Tp, t0 + npd * Tp
    if tc[-1] < t_b - 0.01:
        flags.append("csv_ends_before_window")
    n = int(round((t_b - t_a) * FS))
    tg = t_a + np.arange(n) / FS
    if att == "truth":
        ad = ulg.get_dataset("vehicle_attitude_groundtruth").data
    else:
        ad = ulg.get_dataset("vehicle_attitude").data
    ta = ad["timestamp"] / 1e6
    q = np.c_[[ad[f"q[{i}]"] for i in range(4)]].T
    qg = _quat_interp(ta, q, tc)
    d_ned = np.c_[csv[:, 6], csv[:, 5], -csv[:, 7]]          # ENU (tx,ty,tz) -> NED (N=ty, E=tx, D=-tz)
    d_body = _rot_T_apply(qg, d_ned)[:, k]
    d_n = np.interp(tg, tc, d_body) / (itot[k] * g1)
    # u
    stat = None
    try:
        stat = ulg.get_dataset("indi_control_status").data
    except Exception:
        pass
    if source == "esc":
        e = ulg.get_dataset("esc_status", 0).data
        te = e["timestamp"] / 1e6
        rpm = np.c_[[e[f"esc[{i}].esc_rpm"] for i in range(4)]].T
        keep = np.r_[True, np.diff(te) > 0]
        te, rpm = te[keep], rpm[keep]
        ui = np.clip((np.abs(rpm) * 2 * np.pi / 60 / P["MC_INDI_W_MAX"]) ** 2, 0, 1)
        B = geometry_B(P)
        tq = ui @ B
        u = np.interp(tg, te, tq[:, k])
        win = (te >= t_a) & (te <= t_b)
        gaps = np.diff(te[win])
        out_gap = float(gaps.max() * 1e3) if len(gaps) else None
        if stat is not None:
            ts = stat["timestamp"] / 1e6
            tm = stat[f"torque_measured[{k}]"]
            ref = np.interp(ts, te, tq[:, k])
            m = (ts >= t_a) & (ts <= t_b)
            rel = float(np.sqrt(np.mean((ref[m] - tm[m]) ** 2)) / max(np.sqrt(np.mean(tm[m] ** 2)), 1e-12))
        else:
            rel = None
        meta = dict(max_gap_ms=out_gap, esc_vs_status_rel_rms=rel)
    else:
        if stat is None:
            raise SystemExit("indi_control_status missing")
        ts = stat["timestamp_sample"] / 1e6
        y = stat[f"torque_measured[{k}]"].astype(float)
        if source == "setpoint":
            y = y + stat[f"torque_increment[{k}]"]
        u = np.interp(tg, ts, y)
        win = (ts >= t_a) & (ts <= t_b)
        meta = dict(max_gap_ms=float(np.diff(ts[win]).max() * 1e3))
    if stat is not None:
        ts = stat["timestamp"] / 1e6
        m = (ts >= t_a) & (ts <= t_b)
        meta.update(mode_active_min=int(stat["mode_active"][m].min()), saturated_frac=float(np.mean(stat["saturated"][m] > 0)))
    try:
        vs = ulg.get_dataset("vehicle_status").data
        tv = vs["timestamp"] / 1e6
        m = (tv >= t_a) & (tv <= t_b)
        meta["nav_state"] = sorted(set(int(x) for x in vs["nav_state"][m])) or [int(vs["nav_state"][np.searchsorted(tv, t_a) - 1])]
    except Exception:
        pass
    if ulg.last_timestamp / 1e6 < t_b:
        flags.append("log_ends_before_window")
    u = plant_input(u, FS, tau)           # break the loop at the plant input Ue (yaw), identity for roll/pitch
    return dict(tg=tg, u=u, d=d_n, tau=tau, lines=lines, Tp=Tp, np=npd, win_s=(npd - 1) * Tp, meta=meta, flags=flags,
                t0=t0, g1=g1, itot=itot[k])


def run_cell(cell, axis, rate_hz, source="esc", att="truth"):
    s = build_signals(cell, axis, source, att)
    row = analyse(s["u"], s["d"], FS, s["lines"], s["win_s"])
    # per-period margins (repeatability)
    per = []
    for j in range(s["np"] - 1):
        a, b = j * int(s["Tp"] * FS), (j + 1) * int(s["Tp"] * FS)
        try:
            pr = analyse(s["u"][a:b], s["d"][a:b], FS, s["lines"], s["Tp"], nper=1)
            per.append(dict(pm=pr["pm"], gm=pr["gm"], dm_ms=pr["dm_ms"]))
        except Exception:
            per.append(None)
    dm_lim = 2.0 / rate_hz * 1e3
    row.update(cell=os.path.basename(os.path.normpath(cell)), axis=axis, rate_hz=rate_hz, source=source, att=att,
               dm_limit_ms=dm_lim, per_period=per, meta=s["meta"], flags=s["flags"], g1=s["g1"], i_total=s["itot"], tau_spinup_s=s["tau"])
    valid = row["valid_coh"] and not s["flags"]
    row["valid"] = valid
    row["pass"] = bool(valid and row["pm"] is not None and row["pm"] >= 45 and (row["gm"] is None or row["gm"] >= 6)
                       and row["dm_ms"] >= dm_lim)
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cells", nargs="+", help="cell dirs (<axis>_<rate>_s<seed>) or ulg-holding dirs")
    ap.add_argument("--axis", help="override (default: from dir name)")
    ap.add_argument("--rate-hz", type=float, help="override (default: from dir name)")
    ap.add_argument("--source", default="esc", choices=["esc", "status", "setpoint"])
    ap.add_argument("--att", default="truth", choices=["truth", "ekf"])
    ap.add_argument("--out-json")
    ap.add_argument("--lines", action="store_true", help="keep per-line table in output")
    a = ap.parse_args(argv)
    rows = []
    for c in a.cells:
        nm = os.path.basename(os.path.normpath(c))
        mm = re.match(r"(roll|pitch|yaw)_(\d+)_s(\d+)", nm)
        axis = a.axis or (mm.group(1) if mm else None)
        rate = a.rate_hz or (float(mm.group(2)) if mm else None)
        if axis is None or rate is None:
            print(f"cannot infer axis/rate from {nm}", file=sys.stderr)
            return 2
        try:
            r = run_cell(c, axis, rate, a.source, a.att)
        except Exception as ex:
            print(f"{nm}: read error {ex!r}", file=sys.stderr)
            return 2
        if not a.lines:
            r.pop("_lines", None)
        rows.append(r)
        print(json.dumps(r, default=float))
    if a.out_json:
        json.dump(rows, open(a.out_json, "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
