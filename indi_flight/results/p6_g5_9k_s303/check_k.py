#!/usr/bin/env python3
"""S303 G5.9K extra checks on a run dir: actuator_motors and indi_control_status after the kill flag rise. usage: check_k.py RUN_DIR"""
import os, sys, json
import numpy as np
from pyulog import ULog
d = sys.argv[1]
u = ULog(os.path.join(d, "flight.ulg")); D = {}
for x in u.data_list:
    if x.multi_id == 0: D[x.name] = x.data
a = D["actuator_armed"]; ta = a["timestamp"].astype(np.int64); tk = int(ta[np.nonzero(np.diff(a["kill"].astype(int)) > 0)[0][0] + 1])
vs = D["vehicle_status"]; tv = vs["timestamp"].astype(np.int64)
disarm = next(int(tv[i]) for i in range(len(tv)) if tv[i] > tk and vs["arming_state"][i] != 2)
m = D["actuator_motors"]; tm = m["timestamp"].astype(np.int64)
ctl = np.array([m[f"control[{i}]"] for i in range(4)]).T
post = (tm >= tk) & (tm <= disarm)
pre_k = (tm < tk) & (tm > tk - 200000)
nan = np.isnan(ctl).any(axis=1); nz = (~nan) & (np.abs(np.nan_to_num(ctl)).max(axis=1) > 0)
idx = np.nonzero(post)[0]
out = dict(kill_us=tk, motors_samples_pre_kill_200ms=int(pre_k.sum()), motors_post_kill_to_disarm=int(post.sum()),
  post_nan_samples=int((post & nan).sum()), post_finite_nonzero_samples=int((post & nz).sum()),
  post_finite_zero_samples=int((post & ~nan & ~nz).sum()),
  last_nonzero_finite_after_kill_ms=(float((tm[post & nz][-1] - tk) / 1e3) if (post & nz).any() else None),
  first_nan_after_kill_ms=(float((tm[post & nan][0] - tk) / 1e3) if (post & nan).any() else None),
  max_abs_finite_after_kill=float(np.abs(np.nan_to_num(ctl[post])).max()) if post.any() else None,
  nan_after_disarm_samples=int(((tm > disarm) & nan).sum()),
  first_post_kill_samples=[(float((tm[i]-tk)/1e3), [None if np.isnan(v) else round(float(v),4) for v in ctl[i]]) for i in idx[:6]])
s = D["indi_control_status"]; ts = s["timestamp"].astype(np.int64)
sp = ts >= tk
f = lambda n: s[n][sp]
j = np.nonzero(sp)[0]
out["status_after_kill"] = [dict(t_ms=float((ts[i]-tk)/1e3), mode_active=int(s["mode_active"][i]), outputs_published=int(s["outputs_published"][i]),
  setpoint_hold=int(s["setpoint_hold"][i]), allocator_valid=int(s["allocator_valid"][i]),
  torque_increment=[float(s[f"torque_increment[{k}]"][i]) for k in range(3)], thrust_increment=float(s["thrust_increment"][i]),
  thrust_measured=float(s["thrust_measured"][i]), motor_command=[float(s[f"motor_command[{k}]"][i]) for k in range(4)],
  acc_sp=[float(s[f"acceleration_setpoint[{k}]"][i]) for k in range(3)]) for i in j[:3]]
out["status_samples_after_kill_total"] = int(sp.sum())
last_before = np.nonzero(~sp)[0][-1]; i = last_before
out["status_last_before_kill"] = dict(t_ms=float((ts[i]-tk)/1e3), mode_active=int(s["mode_active"][i]), outputs_published=int(s["outputs_published"][i]), thrust_increment=float(s["thrust_increment"][i]), torque_increment=[float(s[f"torque_increment[{k}]"][i]) for k in range(3)])
json.dump(out, open(os.path.join(d, "check_k.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
