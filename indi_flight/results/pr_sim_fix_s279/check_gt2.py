import sys, numpy as np
from pyulog import ULog
u = ULog(sys.argv[1]); d = {x.name: x.data for x in u.data_list}
g = d["sim_ground_truth"]; t = g["timestamp_sample"] * 1e-6
dt = np.diff(t)
print("dt>1.3ms count", int((dt > 1.3e-3).sum()), "of", len(dt), "times", np.round(t[1:][dt > 1.3e-3][:10], 3))
wz = g["angular_velocity[2]"]; i = np.argmax(np.abs(wz)); print("max |wz|", wz[i], "at t", t[i])
big = np.abs(np.diff(wz)) > 0.05; print("wz jumps >0.05:", int(big.sum()), np.round(t[1:][big][:10], 3))
for k in range(3):
    w = g["angular_velocity[%d]" % k]; print(k, "max |w| overall", float(np.abs(w).max()), "n |w|>0.1:", int((np.abs(w) > 0.1).sum()))
lp = d["vehicle_local_position"]; print("alt max", float((-lp["z"]).max()))
