import sys, glob, numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
from pyulog import ULog
import osc_detector as o
u = ULog(glob.glob("flight/rootfs/fs/log/*/02_56_43.ulg")[0]); d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
g = d["vehicle_angular_velocity_groundtruth"]; t = g["timestamp"]/1e6
m = (t >= 63) & (t <= 96)
ks = [k for k in g if k.startswith("xyz[")]
p, q, r = [np.degrees(g[k][m]) for k in ks]
print("rate rms deg/s p q r", [round(float(np.sqrt(np.mean(v**2))),3) for v in (p,q,r)])
res = o.detect(t[m], p, q, r)
print("detect:", res if not isinstance(res,(list,tuple)) or len(str(res))<600 else str(res)[:600])
