#!/usr/bin/env python3
"""EKF vs truth vs hold point, x step, release..+6 s. Hold = start(truth at t_on) + d_cmd."""
import json, numpy as np
from pyulog import ULog
B = "build/"
runs = [(f"indi s{s}", f"{B}p6_q50_refly_s334/work/g52_indi_s{s}") for s in (1, 2, 3)] + [("PID s1 (s309)", f"{B}p6_g5_shaped_ff_s309/work_g52_pid_s1")]
for name, d in runs:
    st = json.load(open(d + "/steps.json"))["x"]
    ds = {x.name: x.data for x in ULog(d + "/flight.ulg").data_list}
    g = ds["vehicle_local_position_groundtruth"]; tg = g["timestamp"] * 1e-6
    e = ds["vehicle_local_position"]; te = e["timestamp"] * 1e-6
    ton, tr = st["t_on"], st["t_release"]
    x0t = np.interp(ton, tg, g["x"]); x0e = np.interp(ton, te, e["x"])
    t = te[(te >= tr) & (te <= tr + 6)]
    xe = np.interp(t, te, e["x"]) - x0e; xt = np.interp(t, tg, g["x"]) - x0t
    off = np.interp(ton, te, e["x"]) - np.interp(ton, tg, g["x"])   # EKF-truth at step start
    ek_t = xe - xt; hold = xe - st["d_cmd"]
    print(f"{name}: truth-wave (t-3) range [{(xt-3).min():+.3f},{(xt-3).max():+.3f}]  EKF-truth: mean {ek_t.mean():+.3f} range [{ek_t.min():+.3f},{ek_t.max():+.3f}] (at t_on {off:+.3f}); "
          f"EKF-hold: mean {hold.mean():+.3f} range [{hold.min():+.3f},{hold.max():+.3f}] last1s {hold[t>tr+5].mean():+.3f}; corr(truth err, EKF-truth)={np.corrcoef(xt-3,ek_t)[0,1]:+.2f}")
    if name == "indi s1":
        for dt in [0, .5, 1, 2, 2.7, 3, 4, 4.2, 5, 5.9]:
            k = np.searchsorted(t, tr + dt); print(f"   +{dt}: truth-3 {xt[k]-3:+.3f} EKF-3 {hold[k]:+.3f} EKF-truth {ek_t[k]:+.3f}")
