#!/usr/bin/env python3
"""S304 link-loss reference times. usage: pid_ref_times.py RUN_DIR NAV_FROM(23|2). Same definitions as score_g58.py (3D ground-truth excursion from fault to exit+3 s)."""
import json, sys
import numpy as np
from pyulog import ULog
d, nav0 = sys.argv[1], int(sys.argv[2])
ev = [e for e in json.load(open(d + "/run.json"))["g5_events"] if e["name"] == "link_loss"][0]
tap, last = ev["t_applied_us"], ev["last_msg_us"]
ul = ULog(d + "/flight.ulg"); D = {}
for x in ul.data_list: D.setdefault(x.name, []).append(x.data)
vs = D["vehicle_status"][0]; gt = D["vehicle_local_position_groundtruth"][0]
vt, vn = vs["timestamp"], vs["nav_state"]
tex = next(int(vt[i]) for i in range(1, len(vt)) if vt[i] >= tap and vn[i-1] == nav0 and vn[i] != nav0)
newnav = int(vn[np.searchsorted(vt, tex)])
tsl = []
for k, x in enumerate(D["telemetry_status"]):
    for t, h in zip(x["timestamp"], x["heartbeat_type_gcs"]):
        if h > 0: tsl.append((int(t), k))
tsl.sort(); ts = np.array([a for a, _ in tsl])
sel = (ts >= tap - 3e6) & (ts < tex); lasthb = int(ts[sel].max())
ff = vs.get("gcs_connection_lost"); fl = None
if ff is not None:
    prev = 0
    for t, v in zip(vt, ff):
        if t >= tap and v and not prev: fl = int(t); break
        prev = v
gp = np.stack([gt[k] for k in "xyz"], 1); gtt = gt["timestamp"]
i0 = np.searchsorted(gtt, tap); m = (gtt >= tap) & (gtt <= tex + 3e6)
exc = np.linalg.norm(gp[m] - gp[i0], axis=1); exch = np.linalg.norm(gp[m][:, :2] - gp[i0][:2], axis=1)
# telemetry_status publish intervals (all instances merged and the instance holding the last gcs hb)
inst = [np.asarray(x["timestamp"]) for x in D["telemetry_status"]]
def iv(a, lo, hi):
    a = a[(a >= lo) & (a <= hi)]; dd = np.diff(a) / 1e3
    return (len(a), float(dd.min()), float(np.median(dd)), float(dd.max())) if len(dd) else None
print(json.dumps({
 "nav_from": nav0, "new_nav": newnav, "fault_us(applied)": tap, "last_hb_sent_us": last,
 "last_ts_gcs_hb_us": lasthb, "last_ts_minus_fault_s": (lasthb - tap) / 1e6, "last_ts_minus_sent_s": (lasthb - last) / 1e6,
 "flag_rise_us": fl, "flag_minus_sent_s": None if fl is None else (fl - last) / 1e6,
 "exit_us": tex, "exit_minus_(lasthb+3s)_s": (tex - lasthb - 3e6) / 1e6, "exit_minus_flag_s": None if fl is None else (tex - fl) / 1e6,
 "max_excursion_3d_m": float(exc.max()), "max_excursion_horiz_m": float(exch.max()),
 "ts_interval_ms_[n,min,med,max]_per_instance_fault-3..exit+3": [iv(a, tap - 3e6, tex + 3e6) for a in inst],
 "ts_interval_ms_around_last_hb(+-3s)": [iv(a, lasthb - 3e6, lasthb + 3e6) for a in inst],
}, indent=1))
