import sys, json, numpy as np
from pyulog import ULog
u = ULog(sys.argv[1]); d = {}
for x in u.data_list: d.setdefault(x.name, []).append(x)
out = {"topics": {k: {"n": len(v[0].data["timestamp"]), "hz": len(v[0].data["timestamp"])/((v[0].data["timestamp"][-1]-v[0].data["timestamp"][0])*1e-6) if len(v[0].data["timestamp"])>1 else 0} for k, v in d.items() if k in ("esc_status","sim_ground_truth","vehicle_local_position","actuator_motors")}}
lp = d["vehicle_local_position"][0].data; t = lp["timestamp"]*1e-6; z = -lp["z"]
nav = d["vehicle_status"][0].data
arm = d["vehicle_status"][0].data["arming_state"]
ta = t[(z>2)]
out["alt_max_m"] = float(z.max())
# hover window: z within 90% of max
w = z > 0.9*z.max()
out["hover_alt_mean_m"] = float(z[w].mean()); out["hover_alt_std_m"] = float(z[w].std()); out["hover_s"] = float(t[w][-1]-t[w][0]); out["alt_min_in_hover_m"]=float(z[w].min())
es = d["esc_status"][0].data; te = es["timestamp"]*1e-6
tw0, tw1 = t[w][0]+5, t[w][-1]-5
m = (te>tw0)&(te<tw1)
out["esc_rpm_hover_mean"] = [float(np.mean(es[f"esc[{i}].esc_rpm"][m])) for i in range(4)]
out["esc_rpm_hover_std"] = [float(np.std(es[f"esc[{i}].esc_rpm"][m])) for i in range(4)]
out["esc_rpm_max"] = [float(np.max(es[f"esc[{i}].esc_rpm"])) for i in range(4)]
out["esc_count"]=int(es["esc_count"][m][0]) if "esc_count" in es else None
out["esc_online"]=[int(es["esc_online_flags"][m][0])] if "esc_online_flags" in es else None
out["esc_cols"]=[k for k in es if "esc[0]" in k]
g = d["sim_ground_truth"][0].data
out["gt_cols"]=list(g.keys())
tg = g["timestamp"]*1e-6; mg=(tg>tw0)&(tg<tw1)
for k in g:
    if "rotor" in k or "rpm" in k or "omega" in k: out["gt_"+k]=float(np.mean(g[k][mg]))
print(json.dumps(out, indent=1))
