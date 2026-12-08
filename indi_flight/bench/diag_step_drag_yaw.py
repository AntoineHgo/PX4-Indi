#!/usr/bin/env python3
"""Diagnostics c) and d) of the 2026-12-08 tuning directive, step 1 (existing logs only, no flight).

  c) roll/pitch acceleration step (STEP_RP): what the 8-9 % steady gap is made of. Per 0.25 s bin of the 1.5 s hold:
     setpoint a_sp, INDI command a_c, truth kinematic acceleration (groundtruth ax/ay), accelerometer-derived a_f
     (R f + g, the quantity the INDI law closes on), horizontal speed, tilt (truth, q_d), g*tan(tilt) (thrust-only
     horizontal acceleration if the vertical balance holds) and the implied drag acceleration a_truth - g tan(tilt).
  d) yaw offset: setpoint yaw (trajectory_setpoint.yaw, INDI q_d) vs estimator (vehicle_attitude) vs truth
     (vehicle_attitude_groundtruth), median over the pre-step hold and over the hold.

  python3 diag_step_drag_yaw.py ULG [--window T_ON_S T_REL_S] [--out PNG] [--csv CSV]
Without --window the hold is found from trajectory_setpoint (|a_sp| >= 50 % of its maximum).
"""
import argparse
import numpy as np
from pyulog import ULog

G = 9.80665


def topic(u, n):
    for d in u.data_list:
        if d.name == n:
            return d.data
    raise SystemExit("topic missing: " + n)


def rot(q):  # q = [w,x,y,z], body -> NED
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def yaw_of(q):
    w, x, y, z = q
    return np.degrees(np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))


def qarr(d, k="q"):
    return np.stack([d[f"{k}[{i}]"] for i in range(4)], 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ulg")
    ap.add_argument("--window", nargs=2, type=float, metavar=("T_ON_S", "T_REL_S"), help="log time of hold [s]")
    ap.add_argument("--out", help="PNG")
    ap.add_argument("--csv", help="per-bin table")
    a = ap.parse_args()
    u = ULog(a.ulg)
    ts, gt = topic(u, "trajectory_setpoint"), topic(u, "vehicle_local_position_groundtruth")
    sc, att_gt, att_e = topic(u, "sensor_combined"), topic(u, "vehicle_attitude_groundtruth"), topic(u, "vehicle_attitude")
    try:
        st = topic(u, "indi_control_status")
        if "attitude_setpoint_q[0]" not in st:  # production log without the diagnostic fields
            st = None
    except SystemExit:
        st = None
    S = lambda d: d["timestamp"] * 1e-6
    asp = np.nan_to_num(np.stack([ts["acceleration[0]"], ts["acceleration[1]"]], 1))
    nrm = np.linalg.norm(asp, axis=1)
    if a.window:
        t_on, t_rel = a.window
    else:
        idx = np.nonzero(nrm >= 0.5 * nrm.max())[0]
        t_on, t_rel = S(ts)[idx[0]], S(ts)[idx[-1]]
    a_sp = float(np.median(nrm[(S(ts) >= t_on) & (S(ts) < t_rel)]))
    uvec = asp[np.argmax(nrm)] / nrm.max()
    print(f"hold {t_on:.3f}..{t_rel:.3f} s, a_sp {a_sp:.4f}, direction NED {uvec.round(3)}")
    # c)
    tt = S(gt)
    a_tr = uvec[0] * gt["ax"] + uvec[1] * gt["ay"]
    v_tr = uvec[0] * gt["vx"] + uvec[1] * gt["vy"]
    ta = S(att_gt)
    qg = qarr(att_gt)
    ts_sc = S(sc)
    Rg = np.array([rot(q) for q in qg[:: max(1, len(qg) // 4000)]])
    ta_s = ta[:: max(1, len(qg) // 4000)]
    f = np.stack([sc[f"accelerometer_m_s2[{i}]"] for i in range(3)], 1)
    Rs = np.array([rot(q) for q in qg[np.clip(np.searchsorted(ta, ts_sc), 0, len(ta) - 1)]])
    a_f_w = np.einsum("nij,nj->ni", Rs, f) + np.array([0, 0, G])
    a_f = uvec[0] * a_f_w[:, 0] + uvec[1] * a_f_w[:, 1]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (qg[:, 1] ** 2 + qg[:, 2] ** 2), -1, 1)))
    rows = []
    edges = np.arange(t_on, t_rel + 1e-6, 0.25)
    if st is not None:
        t_st = S(st)
        q_d = qarr(st, "attitude_setpoint_q")
        ok = np.abs(q_d[:, 0]) > 0.1
        tilt_d = np.degrees(np.arccos(np.clip(1 - 2 * (q_d[:, 1] ** 2 + q_d[:, 2] ** 2), -1, 1)))
        a_c_v = uvec[0] * st["acceleration_setpoint[0]"] + uvec[1] * st["acceleration_setpoint[1]"]
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = lambda t: (t >= lo) & (t < hi)
        r = dict(t=0.5 * (lo + hi) - t_on, a_sp=a_sp, a_truth=a_tr[m(tt)].mean(), a_f=a_f[m(ts_sc)].mean(),
                 v=v_tr[m(tt)].mean(), tilt=tilt[m(ta)].mean())
        r["gtan"] = G * np.tan(np.radians(r["tilt"]))
        r["drag"] = r["a_truth"] - r["gtan"]  # negative: opposes the thrust-driven acceleration
        if st is not None:
            mm = m(t_st) & ok
            r["a_c"] = a_c_v[m(t_st)].mean()
            r["tilt_sp"] = tilt_d[mm].mean() if mm.any() else np.nan
        rows.append(r)
    keys = list(rows[0])
    print(" ".join(f"{k:>8}" for k in keys))
    for r in rows:
        print(" ".join(f"{r[k]:8.3f}" for k in keys))
    last = lambda t, x: x[(t >= t_rel - 0.5) & (t < t_rel)].mean()
    gap = lambda x: 100 * (a_sp - x) / a_sp
    print(f"last 0.5 s: truth {last(tt, a_tr):.3f} (gap {gap(last(tt, a_tr)):.2f} %), accelerometer a_f {last(ts_sc, a_f):.3f} "
          f"(gap {gap(last(ts_sc, a_f)):.2f} %), tilt {last(ta, tilt):.2f} deg, g tan(tilt) {G*np.tan(np.radians(last(ta, tilt))):.3f}")
    if st is not None:
        print(f"            a_c {last(t_st, a_c_v):.3f}, q_d tilt {tilt_d[(t_st >= t_rel-0.5) & (t_st < t_rel) & ok].mean():.2f} deg")
    # slope of truth acceleration over the last 0.5 s, and of the tilt (is it still moving at release?)
    mm = (tt >= t_rel - 0.5) & (tt < t_rel)
    print(f"slope of truth accel over last 0.5 s: {np.polyfit(tt[mm], a_tr[mm], 1)[0]:.3f} m/s2/s; "
          f"slope of tilt: {np.polyfit(ta[(ta>=t_rel-0.5)&(ta<t_rel)], tilt[(ta>=t_rel-0.5)&(ta<t_rel)], 1)[0]:.2f} deg/s")
    # d) yaw
    qe = qarr(att_e)
    te = S(att_e)
    yg, ye = yaw_of(qg.T), yaw_of(qe.T)
    ysp = np.degrees(ts["yaw"])
    pre = lambda t: (t >= t_on - 1.0) & (t < t_on)
    hold = lambda t: (t >= t_on + 0.5) & (t < t_rel)
    print("yaw [deg]  (setpoint trajectory_setpoint.yaw / estimator / truth), median:")
    print(f"  pre-step 1 s : sp {np.median(ysp[pre(S(ts))]):.2f}  est {np.median(ye[pre(te)]):.2f}  truth {np.median(yg[pre(ta)]):.2f}")
    print(f"  hold         : sp {np.median(ysp[hold(S(ts))]):.2f}  est {np.median(ye[hold(te)]):.2f}  truth {np.median(yg[hold(ta)]):.2f}")
    if st is not None:
        yq = yaw_of(q_d[ok].T)
        for nm, lo, hi in (("pre", t_on - 1, t_on), ("hold", t_on + 0.5, t_rel)):
            mq = (t_st[ok] >= lo) & (t_st[ok] < hi)
            print(f"  q_d yaw {nm}: {np.median(yq[mq]):.2f}")
    if a.out:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        w = lambda t: (t >= t_on - 0.5) & (t < t_rel + 0.5)
        fig, ax = plt.subplots(1, 2, figsize=(8, 3), constrained_layout=True)
        ax[0].plot(S(ts)[w(S(ts))] - t_on, nrm[w(S(ts))], "--", color="#7a7a7a", label="a_sp")
        ax[0].plot(tt[w(tt)] - t_on, a_tr[w(tt)], color="#257de0", lw=0.8, label="truth kinematic")
        ax[0].plot(ts_sc[w(ts_sc)] - t_on, a_f[w(ts_sc)], color="#f47230", lw=0.6, alpha=0.7, label="accelerometer R f + g")
        ax[0].plot(ta[w(ta)] - t_on, G * np.tan(np.radians(tilt[w(ta)])), color="#2a9d5c", lw=0.9, label="g tan(tilt)")
        ax[0].set_xlabel("time since step [s]"); ax[0].set_ylabel("[m/s2]"); ax[0].legend(fontsize=7); ax[0].set_title("roll step: acceleration", fontsize=9, loc="left")
        ax[1].plot(tt[w(tt)] - t_on, v_tr[w(tt)], color="#257de0")
        ax[1].set_xlabel("time since step [s]"); ax[1].set_ylabel("speed along step [m/s]"); ax[1].set_title("speed", fontsize=9, loc="left")
        for x in ax:
            x.grid(alpha=0.3)
        fig.savefig(a.out, dpi=110)
    if a.csv:
        np.savetxt(a.csv, [[r[k] for k in keys] for r in rows], delimiter=",", header=",".join(keys), comments="")


if __name__ == "__main__":
    main()
