#!/usr/bin/env python3
"""S311: trace of an injected xy estimator reset (xy_reset_counter) in one run dir. Usage: reset_trace.py RUN_DIR | --selftest
Prints at t_a + (-1 -0.1 0.1 0.5 1 2 3 5 8 12) s: estimate x,y, delta_xy, truth x,y (sim_ground_truth shifted so that its mean over [t_a-1, t_a)
equals the estimate mean there, i.e. frames/origins compared after removing the pre-reset offset), estimate minus truth, the position setpoint
(stock: vehicle_local_position_setpoint x,y; INDI mode logs none: inferred held point = pos + (a_sp / Kv + v) / Kp from indi_control_status
acceleration_setpoint, MPC_XY_P = Kp, MPC_XY_VEL_P_ACC = Kv, integrator and limits ignored), GNSS position innovation (estimate minus GNSS), counters.
Also fits the decay of (estimate - truth) along the reset direction after t_a: jump J and time constant tau (p(t) = J exp(-(t-t_a)/tau))."""
import os, sys
import numpy as np

TIMES = (-1, -0.1, 0.1, 0.5, 1, 2, 3, 5, 8, 12)


def fit_decay(t, p, ta, t_end=1.5, floor=0.05):
    """p(t) ~ J exp(-(t-ta)/tau) on [ta, ta+t_end], samples with p > floor*p[first]. Log-linear fit -> (J, tau)."""
    t, p = np.asarray(t, float), np.asarray(p, float)
    m = (t >= ta) & (t <= ta + t_end)
    t, p = t[m] - ta, p[m]
    m = p > floor * p[0]
    s, c = np.polyfit(t[m], np.log(p[m]), 1)
    return float(np.exp(c)), float(-1.0 / s)


def est_minus_truth(te, est, tg, truth, ta):
    """est (Nx2) minus truth (Mx2, resampled to te), after removing the mean pre-reset offset over [ta-1, ta). Returns (e, truth_shifted)."""
    tr = np.stack([np.interp(te, tg, truth[:, k]) for k in range(2)], 1)
    pre = (te >= ta - 1) & (te < ta)
    off = est[pre].mean(0) - tr[pre].mean(0)
    tr = tr + off
    return est - tr, tr


def reset_time(t, cnt):
    i = np.where(np.diff(np.asarray(cnt).astype(np.int64)) != 0)[0]
    return [float(t[k + 1]) for k in i]


def at(t, x, tq):
    return np.array([np.interp(tq, t, x[:, k]) for k in range(x.shape[1])]) if x.ndim > 1 else np.interp(tq, t, x)


def trace(run):
    from pyulog import ULog
    ul = ULog(os.path.join(run, "flight.ulg"))
    D = {x.name: x.data for x in ul.data_list if x.multi_id == 0}
    P = ul.initial_parameters
    lp = D["vehicle_local_position"]
    t = lp["timestamp"] / 1e6
    ta = reset_time(t, lp["xy_reset_counter"])[-1]
    est = np.stack([lp["x"], lp["y"]], 1)
    dxy = np.stack([lp["delta_xy[0]"], lp["delta_xy[1]"]], 1)
    g = D["sim_ground_truth"]
    tg = g["timestamp"] / 1e6
    e, tr = est_minus_truth(t, est, tg, np.stack([g["x"], g["y"]], 1), ta)
    d = dxy[np.searchsorted(t, ta)]
    u = d / np.linalg.norm(d)
    cols = {"est": est, "dxy": dxy, "truth": tr, "e-t": e}
    sp = None
    if "indi_control_status" in D and ((D["indi_control_status"]["timestamp"] / 1e6 > ta - 1) & (D["indi_control_status"]["timestamp"] / 1e6 < ta + 1)).any():
        ic = D["indi_control_status"]
        ti = ic["timestamp"] / 1e6
        a = np.stack([ic["acceleration_setpoint[0]"], ic["acceleration_setpoint[1]"]], 1)
        ok = np.isfinite(a).all(1)
        kp, kv = P["MPC_XY_P"], P["MPC_XY_VEL_P_ACC"]
        v = np.stack([np.interp(ti, t, lp["vx"]), np.interp(ti, t, lp["vy"])], 1)
        pos = np.stack([np.interp(ti, t, lp["x"]), np.interp(ti, t, lp["y"])], 1)
        sp = (ti[ok], pos[ok] + (a[ok] / kv + v[ok]) / kp)
        src = "INDI inferred held point (estimate frame)"
    elif "vehicle_local_position_setpoint" in D:
        s = D["vehicle_local_position_setpoint"]
        sp = (s["timestamp"] / 1e6, np.stack([s["x"], s["y"]], 1))
        src = "vehicle_local_position_setpoint"
    ga = D.get("estimator_aid_src_gnss_pos")
    es = D.get("estimator_status")
    print(f"{run}: t_a {ta:.3f} s, delta_xy {d}, |d| {np.linalg.norm(d):.3f} m, setpoint source: {src if sp else 'none'}")
    print("  dt    est x,y         delta_xy        truth x,y       est-truth      setpoint x,y    gnss innov(rej,fused)  cnt_pos_ne")
    for dt in TIMES:
        tq = ta + dt
        r = [at(t, cols[k], tq) for k in ("est", "dxy", "truth", "e-t")]
        s = at(sp[0], sp[1], tq) if sp else np.full(2, np.nan)
        gi = ""
        if ga is not None:
            j = min(np.searchsorted(ga["timestamp"] / 1e6, tq), len(ga["timestamp"]) - 1)
            gi = f"{ga['innovation[0]'][j]:6.2f},{ga['innovation[1]'][j]:6.2f} ({int(ga['innovation_rejected'][j])},{int(ga['fused'][j])})"
        c = int(es["reset_count_pos_ne"][min(np.searchsorted(es["timestamp"] / 1e6, tq), len(es["timestamp"]) - 1)]) if es is not None else -1
        print(f"{dt:5.1f}  " + "  ".join(f"{x[0]:6.3f},{x[1]:6.3f}" for x in (*r, s)) + f"   {gi:26s} {c}")
    p = e @ u
    pre = (t >= ta - 1) & (t < ta)
    p = p - p[pre].mean()
    J, tau = fit_decay(t, p, ta)
    print(f"  jump (est-truth along reset dir, first sample at t_a) {p[np.searchsorted(t, ta)]:.3f} m, fit J {J:.3f} m, tau {tau:.3f} s;"
          f" |delta_xy| {np.linalg.norm(d):.3f}")
    w = (t > ta - 1) & (t < ta + 12)
    print("  xy_reset_counter increments in [t_a-1, t_a+12]:", len(reset_time(t[w], lp["xy_reset_counter"][w])),
          "| vxy_reset_counter:", len(reset_time(t[w], lp["vxy_reset_counter"][w])),
          "| est_status pos_ne:", len(reset_time(es["timestamp"][(es["timestamp"] / 1e6 > ta - 1) & (es["timestamp"] / 1e6 < ta + 12)] / 1e6,
                                                 es["reset_count_pos_ne"][(es["timestamp"] / 1e6 > ta - 1) & (es["timestamp"] / 1e6 < ta + 12)])))
    if sp:
        w2 = (sp[0] >= ta - 1) & (sp[0] < ta)
        post = (sp[0] >= ta + 3) & (sp[0] < ta + 8)
        if w2.any() and post.any():
            sh = sp[1][post].mean(0) - sp[1][w2].mean(0)
            print(f"  setpoint mean [t_a+3, t_a+8] minus mean [t_a-1, t_a): ({sh[0]:.3f}, {sh[1]:.3f}) m; truth shift same windows: "
                  f"({(tr[(t >= ta + 3) & (t < ta + 8)].mean(0) - tr[pre].mean(0))[0]:.3f}, {(tr[(t >= ta + 3) & (t < ta + 8)].mean(0) - tr[pre].mean(0))[1]:.3f})")


def selftest():
    t = np.arange(0, 20, 0.01)
    ta, J, tau = 10.0, 1.0, 0.4
    d = np.array([0.6, 0.8])
    truth = np.zeros((len(t), 2)) + [3.0, -2.0]               # different origin offset
    est = np.zeros((len(t), 2)) + [0.01, 0.0]
    est = est + np.where(t >= ta, J * np.exp(-(t - ta) / tau), 0)[:, None] * d
    e, tr = est_minus_truth(t, est, t, truth, ta)
    assert np.allclose(tr[0], est[0]), "offset not removed"
    p = e @ d
    assert abs(p[np.searchsorted(t, ta)] - J) < 1e-9
    Jf, tauf = fit_decay(t, p, ta)
    assert abs(Jf - J) < 0.01 and abs(tauf - tau) < 0.01, (Jf, tauf)
    cnt = (t >= ta).astype(int)
    assert abs(reset_time(t, cnt)[0] - ta) < 0.011
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        for r in sys.argv[1:]:
            trace(r.rstrip("/"))
