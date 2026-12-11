#!/usr/bin/env python3
"""Calm pre-step hover horizontal truth error: |p_truth_xy - p_hold_xy| over the 3 s before the first xy step (steps.json x.t_on).
p_hold = trajectory_setpoint position[0:2] (zero-order hold), p_truth = vehicle_local_position_groundtruth x,y. usage: prestep_hover.py RUN_DIR..."""
import json, sys
import numpy as np
from pyulog import ULog
for d in sys.argv[1:]:
    st = json.load(open(d + "/steps.json")); t1 = st["x"]["t_on"]; t0 = t1 - 3.0
    u = ULog(d + "/flight.ulg")
    g = u.get_dataset("vehicle_local_position_groundtruth").data; s = u.get_dataset("trajectory_setpoint").data
    tg = g["timestamp"] * 1e-6; ts = s["timestamp"] * 1e-6
    m = (tg >= t0) & (tg < t1)
    i = np.clip(np.searchsorted(ts, tg[m], side="right") - 1, 0, len(ts) - 1)
    e = np.hypot(g["x"][m] - s["position[0]"][i], g["y"][m] - s["position[1]"][i])
    print("%s window [%.2f, %.2f] n=%d max %.4f m rms %.4f m" % (d.rstrip("/").split("/")[-1], t0, t1, m.sum(), e.max(), np.sqrt((e ** 2).mean())))
