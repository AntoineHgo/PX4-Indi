#!/usr/bin/env python3
"""G2.ACCEL xy: which plant does the position feedback see?  Linear model of the xy loop, identification of the c -> a plant from the
G2.ACCEL injection logs, and the margins they predict at the G2.ACCEL break point.  Analysis only (no flight, no firmware).

Loop (hover, small angle, one horizontal axis; break at the commanded acceleration c, as g2_accel_cell.py):
    L = F(s) T(s),   F = Kv (Kp + s) / s^2   (stock P-PI law with I = D = 0, accel_only: a_c = Kv (Kp (p_sp - p) + v_sp - v)),
    T = c -> a:  tilt command theta_c = a_c / g (+ theta (1 - Ha) from the INDI increment t_c = t_f + a_c - a_f, Ha = accelerometer
                 path IMU_ACCEL_CUTOFF x POS_LPF; plant_T(inner=True) keeps it as a variant, the logs do not support it, report() uses
                 inner=False)
                 theta = A_fb theta_c,  A_fb = R L_att/(1 + L_att)           (attitude P on the reference model + closed INDI rate loop,
                                                                              margins_models.L_att_indi, rate feed-forward does NOT enter)
                 a = g theta.
    Feed-forward content (lemniscate): the jerk -> body-rate feed-forward adds s theta_c at the rate setpoint (after the reference
    model), A_ff = Tcl/s (P R + s)/(1 + L_att): the lag of the attitude P is cancelled, only the rate loop remains.
Identification: T_est = (G_ad - 1)/(G_cd - 1) per excited bin (g2_accel_cell.score_cell), F_act = -G_cd/G_ad, from the logs; the injection
enters at the plant, c is pure feedback (zero setpoint acceleration, so no rate feed-forward).

Usage: g2accel_plant.py --cells DIR[,DIR...] --axis x|y --out-json F    (DIR holds z.ulg, disturbance.csv: per-cell FRFs, needs pyulog)
       g2accel_plant.py --report JSON_DIR [--out-json F] [--fig F.png]  (summary, predicted vs measured margins, sweeps, figure)
       g2accel_plant.py --selftest
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g2_accel_cell as G  # noqa: E402  (reading, FRF and filters reused unchanged)
import g2_key2_outer_s164 as K  # noqa: E402  (margins on a sampled L)
import margins_models as MM  # noqa: E402  (INDI rate + attitude loop, sampled-data)

GRAV = 9.80665
FS = 800.0           # rate loop rate


# ------------------------------------------------------------------------------------------------- model
def lp2_analog(w, fc):
    """2nd-order Butterworth low-pass (IMU_ACCEL_CUTOFF in the sensors module, POS_LPF in the INDI accel filter)."""
    s = 1j * np.asarray(w, float) / (2 * np.pi * fc)
    return 1.0 / (1.0 + math.sqrt(2.0) * s + s * s)


def att_parts(w, att_p, K_rate, act_tc, lead_scale=1.0, blend_tc=1.0, ref_wn=50.0, fs=FS):
    """-> (L_att, Tcl, R).  L_att = open attitude loop at the rate setpoint (margins_models.L_att_indi, measured-rotor path),
    Tcl = closed rate loop rate setpoint -> rate, R = critically damped reference model (MC ref model, ff gain 0 so P tracks q_ref)."""
    w = np.asarray(w, float)
    p = dict(K=K_rate, tau_r=0.033, tau_m=act_tc, gyro_fc=40.0, dgyro_fc=20.0, fb_lead=min(lead_scale * K_rate * act_tc, 2.0),
             att_p=att_p, att_lat=1, sp_lead=True, n=1, d_m=0, lat=0, lat_s=0.0, eta=1.0, g=1.0, eta_m=1.0, Tb=blend_tc, meas=True)
    L = MM.L_att_indi(w, fs, **p)
    zi = np.exp(-1j * w / fs)
    Tcl = L / MM._att_path(zi, fs, att_p, 1)
    R = (ref_wn / (1j * w + ref_wn)) ** 2
    return L, Tcl, R


def tilt_fb(w, att_p, K_rate, act_tc, **kw):
    """theta / theta_c for feedback content: A_fb = R L_att/(1 + L_att)."""
    L, _, R = att_parts(w, att_p, K_rate, act_tc, **kw)
    return R * L / (1.0 + L)


def tilt_ff(w, att_p, K_rate, act_tc, **kw):
    """theta / theta_c for content that also carries the jerk rate feed-forward (rate_sp = P(R theta_c - theta) + s theta_c)."""
    w = np.asarray(w, float)
    L, Tcl, R = att_parts(w, att_p, K_rate, act_tc, **kw)
    s = 1j * w
    return (Tcl / s) * (att_p * R + s) / (1.0 + L)


def plant_T(w, att_p, K_rate, act_tc, ff=False, inner=True, accel_fc=30.0, pos_lpf=10.0, delay_s=0.0, **kw):
    """c -> a plant.  inner: the (1 - Ha) accelerometer term of t_c = t_f + a_c - a_f (horizontal).  delay_s: extra pure delay."""
    w = np.asarray(w, float)
    A = (tilt_ff if ff else tilt_fb)(w, att_p, K_rate, act_tc, **kw)
    if inner:
        Ha = lp2_analog(w, accel_fc) * lp2_analog(w, pos_lpf)
        A = A / (1.0 - A * (1.0 - Ha))
    return A * np.exp(-1j * w * delay_s)


def outer_F(w, Kp, Kv):
    """F(jw) = Kv (Kp + jw)/(jw)^2 (the sign of the l.h.s. is that of g2_accel_cell: L = F T has phase -133 deg at 0.2 Hz)."""
    s = 1j * np.asarray(w, float)
    return Kv * (Kp + s) / s ** 2


def dense_margins(Lfun, fmin=0.02, fmax=30.0, n=6000):
    """Margins of an analytic L(w) on a dense log grid, same interpolation rules as the scorer (K.margins)."""
    f = np.geomspace(fmin, fmax, n)
    m = K.margins(f, Lfun(2 * np.pi * f))
    return dict(pm=m["pm"], gm=m["gm"], dm=m["dm"], fc=(m["wc"][0] if m["wc"] else float("nan")), ms=m["ms"])


# ------------------------------------------------------------------------------------------------- identification
def fit_first_order(f, T, wt=None, gain_free=True):
    """Fit g exp(-s td)/(1 + s tau) to complex T (log residual, real and imaginary part), coarse-to-fine grid, no scipy.
    -> dict(g, tau, td, rms)."""
    w = 2 * np.pi * np.asarray(f, float)
    wt = np.ones(len(w)) if wt is None else np.asarray(wt, float)
    lT = np.log(np.asarray(T, complex))
    ph = np.unwrap(np.angle(T))
    lT = np.log(np.abs(T)) + 1j * ph

    def cost(g, tau, td):
        M = g * np.exp(-1j * w * td) / (1 + 1j * w * tau)
        r = lT - (np.log(np.abs(M)) + 1j * np.unwrap(np.angle(M)))
        return float(np.sqrt(np.sum(wt * (r.real ** 2 + r.imag ** 2)) / np.sum(wt)))

    lo, hi = np.array([0.7, 0.005, 0.0]), np.array([1.3, 0.6, 0.15])
    if not gain_free:
        lo[0] = hi[0] = 1.0
    best = None
    for it in range(6):
        gs, ts, ds = (np.linspace(lo[i], hi[i], 11) for i in range(3))
        if not gain_free:
            gs = np.array([1.0])
        cb = (1e9, None)
        for g in gs:
            for t in ts:
                for d in ds:
                    c = cost(g, t, d)
                    if c < cb[0]:
                        cb = (c, (g, t, d))
        best = cb
        c0 = np.array(cb[1])
        span = (hi - lo) / 5.0
        lo, hi = np.maximum(c0 - span, [0.3, 1e-4, 0.0]), c0 + span
        if not gain_free:
            lo[0] = hi[0] = 1.0
    g, tau, td = best[1]
    return dict(g=float(g), tau=float(tau), td=float(td), rms=float(best[0]))


def fit_extra_delay(f, T, Tmodel_fn, wt=None):
    """Extra pure delay (>= 0) and gain on top of a structural model, from T_est: minimise the log residual. -> dict(g, delay, rms)."""
    w = 2 * np.pi * np.asarray(f, float)
    wt = np.ones(len(w)) if wt is None else np.asarray(wt, float)
    lT = np.log(np.abs(T)) + 1j * np.unwrap(np.angle(T))
    base = Tmodel_fn(w)
    best = (1e9, None)
    for g in np.linspace(0.8, 1.2, 81):
        for d in np.linspace(0.0, 0.12, 121):
            M = g * base * np.exp(-1j * w * d)
            r = lT - (np.log(np.abs(M)) + 1j * np.unwrap(np.angle(M)))
            c = float(np.sqrt(np.sum(wt * (r.real ** 2 + r.imag ** 2)) / np.sum(wt)))
            if c < best[0]:
                best = (c, (g, d))
    return dict(g=float(best[1][0]), delay=float(best[1][1]), rms=float(best[0]))


# ------------------------------------------------------------------------------------------------- measured cell
def measured_cell(run_dir, axis, Tp=10.0, np_=5, fmin=0.2, fmax=8.0):
    """FRFs of one G2.ACCEL cell with the scorer's own steps: f, G_cd, G_ad (accelerometer filter divided out), coherences, params."""
    ulg = os.path.join(run_dir, "z.ulg")
    mass, _ = G.find_mass(run_dir, 0.61)
    t_d, d_ned = G.load_disturbance(os.path.join(run_dir, "disturbance.csv"), mass)
    dd, params = G.read_ulog(ulg, "status")
    i = G.AXES[axis]
    t0, t1 = G.window_of(t_d, d_ned[:, i])
    t_c, c_ned, _ = G.commanded_accel(dd, params, "status", (t_d[nzr(d_ned)[0]], t_d[nzr(d_ned)[-1]]))
    t_a, a_ned, _ = G.accel_ned_from_log(dd)
    K.FMIN, K.FMAX, K.NP = fmin, fmax, np_
    m = np.isfinite(c_ned[:, i]) & (t_c >= t0) & (t_c < t0 + np_ * Tp)
    ma = (t_a >= t0 - 0.05) & (t_a < t0 + np_ * Tp + 0.05)
    tb = t_a[ma & (t_a >= t0) & (t_a < t0 + np_ * Tp)]
    a = np.interp(tb, t_a[ma], a_ned[ma, i])
    c = np.interp(tb, t_c[m], c_ned[m, i])
    d = np.interp(tb, t_d, d_ned[:, i])
    f, gcd, gad, cc, ca = G.frf_accel(tb, d, c, a, Tp, np_, fmin, fmax)
    cut = params.get("IMU_ACCEL_CUTOFF")
    gad = gad / G.filter_response(f, (2, float(cut)) if cut else None)
    return dict(f=f, gcd=gcd, gad=gad, coh=np.minimum(cc, ca), params=params, L=G.loop_gain(gcd, gad),
                T=(gad - 1.0) / (gcd - 1.0), Fact=-gcd / gad)


def nzr(d_ned):
    return np.flatnonzero(np.max(np.abs(d_ned), axis=1) > 1e-9)


def model_args(params, axis):
    """Frozen parameters of the run (all read from the log): attitude P, rate K, ACT_TC, outer gains, filters."""
    ax = "P" if axis == "x" else "R"     # North acceleration is made by pitch, East by roll
    return dict(att_p=float(params[f"MC_INDI_{'PITCH' if axis == 'x' else 'ROLL'}_P"]), K_rate=float(params[f"MC_INDI_K_{ax}"]),
                act_tc=float(params["MC_INDI_ACT_TC"]), lead_scale=float(params.get("MC_INDI_LEAD", 1.0)),
                blend_tc=float(params.get("MC_INDI_ACT_BLD", 1.0)), accel_fc=float(params.get("IMU_ACCEL_CUTOFF", 30.0)),
                pos_lpf=float(params.get("MC_INDI_POS_LPF", 10.0))), float(params["MC_INDI_XY_P"]), float(params["MC_INDI_XY_VP"])


# ------------------------------------------------------------------------------------------------- self-test
def selftest():
    # 1. margins of F T for T = 1/(1 + s tau): compare dense_margins with a root-finding closed form
    Kp, Kv, tau = 1.2, 2.4, 0.25
    Lf = lambda w: outer_F(w, Kp, Kv) / (1 + 1j * w * tau)  # noqa: E731
    wgrid = np.geomspace(0.05, 200, 400000)
    mag = np.abs(Lf(wgrid))
    k = np.flatnonzero(np.diff(np.sign(mag - 1.0)))[0]
    wc = wgrid[k]
    pm_ref = math.degrees(math.atan2(wc, Kp)) - math.degrees(math.atan(wc * tau))
    m = dense_margins(Lf)
    assert abs(m["pm"] - pm_ref) < 0.3, (m, pm_ref)
    assert abs(2 * np.pi * m["fc"] - wc) / wc < 0.01
    # 2. first-order fit recovers a known plant (gain, tau, delay) from noise-free samples
    f = np.geomspace(0.2, 3.0, 20)
    w = 2 * np.pi * f
    T = 0.93 * np.exp(-1j * w * 0.04) / (1 + 1j * w * 0.2)
    fit = fit_first_order(f, T)
    assert abs(fit["g"] - 0.93) < 0.01 and abs(fit["tau"] - 0.2) < 0.005 and abs(fit["td"] - 0.04) < 0.003, fit
    # 3. extra-delay fit recovers a known delay on a structural model
    base = lambda ww: plant_T(ww, 6.5, 8.5, 0.033, inner=False)  # noqa: E731
    Tm = 0.97 * base(w) * np.exp(-1j * w * 0.03)
    fe = fit_extra_delay(f, Tm, base)
    assert abs(fe["delay"] - 0.03) < 0.002 and abs(fe["g"] - 0.97) < 0.005, fe
    # 4. algebra of the scorer: a = T c + (1 - T) d, c = -F a  ->  G_ad = (1 - T)/(1 + F T), G_cd = -F G_ad; T_est and L recover T and F T
    Tt = 1 / (1 + 1j * w * 0.2)
    Ft = outer_F(w, Kp, Kv)
    Gad = (1 - Tt) / (1 + Ft * Tt)
    Gcd = -Ft * Gad
    assert np.allclose((Gad - 1.0) / (Gcd - 1.0), Tt) and np.allclose(G.loop_gain(Gcd, Gad), Ft * Tt)
    assert np.allclose(-Gcd / Gad, Ft)
    # 5. structural model: low-frequency gain 1, lag grows with frequency, the ff content lags less than the feedback content
    wl = np.array([2 * np.pi * 0.01])
    assert abs(abs(plant_T(wl, 6.5, 8.5, 0.033, inner=False)[0]) - 1.0) < 1e-3
    w1 = np.array([2 * np.pi * 0.4])
    ph_fb = np.angle(plant_T(w1, 6.5, 8.5, 0.033, ff=False, inner=False)[0])
    ph_ff = np.angle(plant_T(w1, 6.5, 8.5, 0.033, ff=True, inner=False)[0])
    assert ph_fb < ph_ff <= 0.0, (ph_fb, ph_ff)
    print("selftest ok")


# ------------------------------------------------------------------------------------------------- report from the cell JSONs
def load_cells(json_dir):
    import glob
    cells = []
    for fn in sorted(glob.glob(os.path.join(json_dir, "g2accel_*.json"))):
        r = list(json.load(open(fn)).values())[0]
        z = lambda k: np.array([complex(*q) for q in r[k]])  # noqa: E731
        cells.append(dict(name=os.path.basename(fn)[:-5], f=np.array(r["f"]), coh=np.array(r["coh"]), T=z("T"), Fact=z("Fact"),
                          L=z("L"), gains=r["gains"], model=r["model"], meas=r["meas"]))
    return cells


def report(json_dir, fig=None, out_json=None):
    cells = load_cells(json_dir)
    kw = dict(cells[0]["model"])
    kw = dict(att_p=kw["att_p"], K_rate=kw["K_rate"], act_tc=kw["act_tc"])
    Kp, Kv = cells[0]["gains"]["Kp"], cells[0]["gains"]["Kv"]
    fine = np.geomspace(0.02, 30.0, 6000)
    wf = 2 * np.pi * fine
    out = dict(params=dict(kw, Kp=Kp, Kv=Kv), cells={})
    # F_act / F_nom: the estimator and sample lag in the force from position/velocity to c
    ws, ph, mg = [], [], []
    for c in cells:
        k = (c["coh"] >= 0.9) & (c["f"] >= 0.3) & (c["f"] <= 3.0)
        w = 2 * np.pi * c["f"][k]
        q = c["Fact"][k] / outer_F(w, Kp, Kv)
        ws.append(w); ph.append(np.angle(q)); mg.append(20 * np.log10(np.abs(q)))
    w, ph, mg = np.concatenate(ws), np.concatenate(ph), np.concatenate(mg)
    td_F = float(-np.sum(ph * w) / np.sum(w * w))
    out["F_act_over_F_nom"] = dict(delay_ms=td_F * 1e3, mean_mag_db=float(np.mean(mg)), mean_phase_deg=float(np.degrees(np.mean(ph))))
    rows = []
    dph, gr = [], []
    for c in cells:
        w = 2 * np.pi * c["f"]
        k = c["coh"] >= 0.8
        Fn = outer_F(w, Kp, Kv)
        Tm = plant_T(w, **kw, inner=False)
        m = lambda X: K.margins(c["f"][k], X[k])  # noqa: E731
        r = dict(cell=c["name"], measured=m(c["L"]), Test_Fnom=m(Fn * c["T"]), Tmodel_Fact=m(c["Fact"] * Tm), Tmodel_Fnom=m(Fn * Tm))
        rows.append(r)
        kk = (c["coh"] >= 0.9) & (c["f"] >= 0.3) & (c["f"] <= 2.0)
        dph.append(np.degrees(np.angle(c["T"][kk] / Tm[kk]))); gr.append(np.abs(c["T"][kk]) / np.abs(Tm[kk]))
    out["cells"] = {r["cell"]: {k: dict(pm=v["pm"], gm=v["gm"]) for k, v in r.items() if k != "cell"} for r in rows}
    out["T_est_over_T_model"] = dict(gain_ratio_mean=float(np.mean(np.concatenate(gr))), phase_deg_mean=float(np.mean(np.concatenate(dph))),
                                     phase_deg_rms=float(np.sqrt(np.mean(np.concatenate(dph) ** 2))), band_hz=[0.3, 2.0])
    Fn = outer_F(wf, Kp, Kv)

    def mm(X):
        m_ = K.margins(fine, X)
        return dict(pm=m_["pm"], gm=m_["gm"], fc=m_["wc"][0] if m_["wc"] else float("nan"))
    Tfb, Tff = plant_T(wf, **kw, inner=False), plant_T(wf, **kw, ff=True, inner=False)
    out["model"] = dict(fb=mm(Fn * Tfb), fb_Fdelay=mm(Fn * Tfb * np.exp(-1j * wf * td_F)), fb_inner_variant=mm(Fn * plant_T(wf, **kw, inner=True)),
                        ff=mm(Fn * Tff))
    out["lemniscate_plant"] = {f"g{g}_d{d}": mm(Fn * g * np.exp(-1j * wf * d)) for g, d in ((0.91, 0.025), (0.97, 0.038))}
    lem = {}
    for f_ in (0.135, 0.27):
        w1 = np.array([2 * np.pi * f_])
        for nm, ff in (("ff", True), ("fb", False)):
            T1 = plant_T(w1, **kw, ff=ff, inner=False)[0]
            lem[f"{nm}_{f_}Hz"] = dict(gain=float(abs(T1)), delay_ms=float(-np.angle(T1) / w1[0] * 1e3))
    out["lemniscate_lines"] = lem
    # design sweeps: predicted xy PM/GM with F_nom, the measured F lag and the structural plant
    def pmgm(att_p, K_r, kp, kv):
        L = outer_F(wf, kp, kv) * plant_T(wf, att_p, K_r, kw["act_tc"], inner=False) * np.exp(-1j * wf * td_F)
        r = mm(L)
        return r["pm"], r["gm"]
    out["sweep_kv"] = {f"Kp{kp}": {f"{kv:g}": pmgm(kw["att_p"], kw["K_rate"], kp, kv) for kv in (1.2, 1.8, 2.4, 3.0, 3.6)} for kp in (0.6, 0.9, 1.2)}
    out["sweep_att"] = {f"K{k_}": {f"P{ap:g}": pmgm(ap, k_, Kp, Kv) + (mm(att_parts(wf, ap, k_, kw["act_tc"])[0])["pm"],)
                                  for ap in (6.5, 8, 10, 12, 16, 20)} for k_ in (8.5, 12, 16, 20)}
    if out_json:
        json.dump(out, open(out_json, "w"), indent=1, default=float)
    if fig:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig_, ax = plt.subplots(2, 2, figsize=(11, 7), sharex="col")
        for c in cells:
            k = c["coh"] >= 0.8
            f = c["f"][k]
            ax[0, 0].semilogx(f, 20 * np.log10(np.abs(c["T"][k])), ".", color="0.6", ms=4)
            ax[1, 0].semilogx(f, np.degrees(np.unwrap(np.angle(c["T"][k]))), ".", color="0.6", ms=4)
            ax[0, 1].semilogx(f, 20 * np.log10(np.abs(c["L"][k])), ".", color="0.6", ms=4)
            ax[1, 1].semilogx(f, np.degrees(np.unwrap(np.angle(-c["L"][k]))) , ".", color="0.6", ms=4)
        ax[0, 0].plot([], [], ".", color="0.6", label="measured (7 cells)")
        for nm, T_, st in (("model, feedback content", Tfb, "-"), ("model, with jerk rate ff (lemniscate)", Tff, "--")):
            ax[0, 0].semilogx(fine, 20 * np.log10(np.abs(T_)), st, label=nm)
            ax[1, 0].semilogx(fine, np.degrees(np.unwrap(np.angle(T_))), st)
        Lfb, Lff = Fn * Tfb * np.exp(-1j * wf * td_F), Fn * Tff
        for nm, L_, st in (("predicted, feedback plant + F lag", Lfb, "-"), ("predicted, ff plant", Lff, "--")):
            ax[0, 1].semilogx(fine, 20 * np.log10(np.abs(L_)), st, label=nm)
            ax[1, 1].semilogx(fine, np.degrees(np.unwrap(np.angle(-L_))), st)
        ax[0, 1].plot([], [], ".", color="0.6", label="measured L")
        ax[0, 0].set_ylabel("|T| = |a/c| [dB]"); ax[1, 0].set_ylabel("arg T [deg]"); ax[0, 1].set_ylabel("|L| [dB]")
        ax[1, 1].set_ylabel("arg(-L) [deg]  (= PM where |L| = 1)")
        ax[0, 0].set_xlim(0.15, 8); ax[0, 1].set_xlim(0.15, 8); ax[0, 0].set_ylim(-40, 6); ax[0, 1].set_ylim(-40, 20); ax[1, 0].set_ylim(-360, 20); ax[1, 1].set_ylim(-40, 120); ax[1, 1].axhline(45, color="r", lw=0.6, ls=":")
        ax[0, 1].axhline(0, color="k", lw=0.5)
        for a_ in ax.ravel():
            a_.grid(True, which="both", alpha=0.3)
        for a_ in ax[1]:
            a_.set_xlabel("frequency [Hz]")
        ax[0, 0].legend(fontsize=8); ax[0, 1].legend(fontsize=8)
        fig_.suptitle("G2.ACCEL xy: plant seen by the position feedback (frozen config 0986b4b7, K 8.5, att P 6.5)")
        fig_.tight_layout()
        fig_.savefig(fig, dpi=110)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells")
    ap.add_argument("--axis", default="x")
    ap.add_argument("--out-json")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--report", help="directory of the per-cell JSONs written by --cells (summary + sweeps)")
    ap.add_argument("--fig")
    a = ap.parse_args(argv)
    if a.report:
        r = report(a.report, a.fig, a.out_json)
        print(json.dumps(r, indent=1, default=float))
        return 0
    if a.selftest:
        selftest()
        return 0
    out = {}
    for d in a.cells.split(","):
        ax = a.axis
        mc = measured_cell(d, ax)
        kw, Kp, Kv = model_args(mc["params"], ax)
        keep = (mc["coh"] >= 0.9) & (mc["f"] <= 3.0)
        f = mc["f"][keep]
        z2 = lambda v: [[x.real, x.imag] for x in v]  # noqa: E731
        rec = dict(f=mc["f"].tolist(), coh=mc["coh"].tolist(), T=z2(mc["T"]), Fact=z2(mc["Fact"]), L=z2(mc["L"]),
                   gains=dict(Kp=Kp, Kv=Kv), model=kw)
        rec["meas"] = K.margins(mc["f"][mc["coh"] >= 0.8], mc["L"][mc["coh"] >= 0.8])
        rec["fit1"] = fit_first_order(f, mc["T"][keep])
        out[os.path.basename(d.rstrip("/"))] = rec
        print(os.path.basename(d.rstrip("/")), "meas PM %.1f" % rec["meas"]["pm"], "fit1", rec["fit1"])
    if a.out_json:
        json.dump(out, open(a.out_json, "w"), default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
    return 0


if __name__ == "__main__":
    sys.exit(main())
