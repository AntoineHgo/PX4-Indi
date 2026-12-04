#!/usr/bin/env python3
"""S301 G5.9 scoring for the INDI mode (nav_state 23). usage: score.py RUN_DIR
Uses the existing keyed checker bench/g5_rows_check.py functions g59a (kill motors, reference actuator_armed.kill rise, outputs 0 on
actuator_outputs), g59b (INDI states; needs indi_pos_status/indi_rate_status, absent in this build -> NOT-COMPUTED) and g59c (first second,
stock take-off, report only); g59d is NOT called (needs indi_pos_status.thrust; replaced by N1 = bench/n1n4_edges.py). Plus a plain readout
(no new metric) of when the module stopped publishing: last indi_control_status sample with mode_active after the kill and the nav_state change."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import g5_rows_check as G
d = sys.argv[1]
L, meta, params, changes = G.load(d)
ev = meta["g5_events"]
rows = G.g59a(L, ev, 1250)
t_arm, _ = G.arm_time(L, ev)
rows += [G.g59b(L, t_arm), G.g59c(L, t_arm)]
rows.append(G.res("G5.9d takeoff", "NOT-COMPUTED", "g59d reads indi_pos_status.thrust (absent in mc_indi_control build); entry check is N1"))
from pyulog import ULog
u = ULog(os.path.join(d, "flight.ulg")); D = {x.name: x.data for x in u.data_list if x.multi_id == 0}
a = D["actuator_armed"]; ta = a["timestamp"].astype(np.int64); tk = int(ta[np.nonzero(np.diff(a["kill"].astype(int)) > 0)[0][0] + 1])
vs = D["vehicle_status"]; tv = vs["timestamp"].astype(np.int64); nv = vs["nav_state"]; av = vs["arming_state"]
nav_at_kill = int(nv[np.searchsorted(tv, tk, side="right") - 1])
leave = next(int(tv[i]) for i in range(len(tv)) if tv[i] > tk and nv[i] != 23)
disarm = next(int(tv[i]) for i in range(len(tv)) if tv[i] > tk and av[i] != 2)
s = D["indi_control_status"]; ts = s["timestamp"].astype(np.int64)
t_rearm = t_arm
m = (ts >= tk) & (ts < t_rearm) & (s["mode_active"] > 0) & (s["outputs_published"] > 0)
mo = D["actuator_motors"]; tm = mo["timestamp"].astype(np.int64)
pub = dict(kill_us=tk, nav_state_at_kill=nav_at_kill, nav_leaves_23_after_ms=(leave - tk) / 1e3, disarm_after_ms=(disarm - tk) / 1e3,
           last_status_mode_active_after_kill_ms=float((ts[m][-1] - tk) / 1e3) if m.any() else None,
           status_period_ms=float(np.median(np.diff(ts[ts < tk])) / 1e3),
           module_stopped_by_kill=bool(not m.any()))
# status content at exit/disarm and at the entries
ent = [0] + [i for i in range(1, len(ts)) if ts[i] - ts[i - 1] > 500000]   # status is published only while the mode is active: an entry = first sample after a gap > 0.5 s
fields = ["thrust_increment", "thrust_measured", "torque_increment[0]", "torque_increment[1]", "torque_increment[2]", "setpoint_hold", "thrust_scale", "yaw_scale", "roll_pitch_scale", "saturated", "acceleration_setpoint[0]"]
pub["status_first_sample_each_entry"] = [dict(t_s=float(ts[i] / 1e6), **{f: (float(s[f][i]) if f in s else None) for f in fields}) for i in ent]
pub["status_samples_between_disarm_and_rearm"] = int(((ts > disarm) & (ts < t_rearm)).sum())
json.dump(dict(g59=rows, module_publication=pub), open(os.path.join(d, "g59.json"), "w"), indent=1, default=float)
for r in rows: print(f"{r['status']:13s} {r['name']}: {r['text'][:330]}")
print(json.dumps({k: v for k, v in pub.items() if k != "status_first_sample_each_entry"}))
for e in pub["status_first_sample_each_entry"]: print("entry status", e)
r = subprocess.run([sys.executable, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/n1n4_edges.py", os.path.join(d, "flight.ulg"), "--out", os.path.join(d, "n1n4.json")], capture_output=True, text=True)
for line in r.stdout.splitlines():
    j = json.loads(line)
    if j.get("check") == "N1": print("N1 entry t=%.2f thrust %.2f%% tilt %.3f deg dip %.4f m loc %s src %s" % (j["t_s"], j["thrust_step_pct_hover"], j["tilt_jump_deg"], j["dip_m"], j["loc"], j["source"]), {k: v["pass"] for k, v in j["criteria"].items()})
