#!/usr/bin/env python3
"""Read-only probe of the G5.2 x step on the INDI seeds: python3 g52_s1_probe.py [RUNROOT]"""
import json, sys
import numpy as np
from pyulog import ULog
R = sys.argv[1] if len(sys.argv) > 1 else "build/p6_q50_refly_s334/work"
for s in (1, 2, 3):
    d = f"{R}/g52_indi_s{s}"
    st = json.load(open(d + "/steps.json"))["x"]
    ds = {x.name: x.data for x in ULog(d + "/flight.ulg").data_list}
    g = ds["vehicle_local_position_groundtruth"]
    t = g["timestamp"] * 1e-6; x = g["x"]; vx = g["vx"]
    ton, trel = st["t_on"], st["t_release"]; x0 = np.interp(ton, t, x)
    tend = trel + 6; m = (t >= trel) & (t <= tend)
    fin_meas = x[(t >= tend - 1) & (t <= tend)].mean() - x0
    s_ = x - x0
    print(f"\n== s{s}: release {trel:.2f}, travel@rel {np.interp(trel,t,s_):.3f}, final(meas mean last 1s) {fin_meas:.3f}, d_cmd {st['d_cmd']}")
    bad = np.flatnonzero(m & (np.abs(s_ - st["d_cmd"]) > 0.06))
    print(f"last out-of-band (cmd final) t_rel+{(t[bad[-1]]-trel) if len(bad) else 0:.2f}  s-d={(s_[bad[-1]]-3) if len(bad) else 0:+.3f}")
    badm = np.flatnonzero(m & (np.abs(s_ - fin_meas) > 0.06))
    print(f"last out-of-band (measured final) {t[badm[-1]]-trel if len(badm) else 0:.2f}")
    ic = ds["indi_control_status"]; ti = ic["timestamp"] * 1e-6
    print(" dt   s-3    vx    ax_cmd(indi status)  hold sat thrunach")
    for dt in [0, .25, .5, .75, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.2, 4.5, 5, 5.5, 6]:
        tt = trel + dt; j = np.searchsorted(ti, tt)
        print(f"{dt:4.2f} {np.interp(tt,t,s_)-3:+.3f} {np.interp(tt,t,vx):+.3f} {ic['acceleration_setpoint[0]'][j]:+.3f} {ic['setpoint_hold'][j]} {ic['saturated'][j]} {ic['thrust_unachieved'][j]}")
    seg = (s_ - 3)[m]; tm = t[m] - trel
    ext = [(round(tm[i], 2), round(seg[i], 3)) for i in range(1, len(seg)-1) if (seg[i]-seg[i-1])*(seg[i+1]-seg[i]) < 0 and abs(seg[i]-seg[i-1]) < 0.01 and abs(seg[i]) > 0.01]
    print(" extrema (t,s-3), 1 per 0.5 s:", ext[:: max(1, len(ext)//10)][:10])
    k = np.flatnonzero(m)
    print(f" max |s-3| after t+0.5s {np.abs(seg[tm>0.5]).max():.3f}; mean last 1s {seg[tm>5].mean():+.3f}; mean 0.5-6 s {seg[tm>0.5].mean():+.3f}")
