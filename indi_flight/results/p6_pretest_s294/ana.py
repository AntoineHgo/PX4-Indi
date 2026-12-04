import sys, glob, numpy as np
from pyulog import ULog
f = sorted(glob.glob(sys.argv[1]+"/rootfs/fs/log/*/*.ulg"), key=lambda p: -__import__("os").path.getsize(p))[0]
print(f)
u = ULog(f); d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
print({k: len(v["timestamp"]) for k, v in d.items() if k in ("vehicle_status","indi_control_status","actuator_motors","esc_status","trajectory_setpoint","vehicle_local_position")})
vs = d["vehicle_status"]; ns = vs["nav_state"]; t = vs["timestamp"]/1e6
edges = [(round(t[0],2), int(ns[0]))] + [(round(t[i],3), int(ns[i-1]), int(ns[i])) for i in range(1,len(ns)) if ns[i]!=ns[i-1]]
print("nav_state edges", edges)
if "indi_control_status" in d:
    s = d["indi_control_status"]["timestamp"]/1e6; print("indi_status t", s[0], s[-1], len(s), list(d["indi_control_status"].keys())[:30])
print("---- checks")
E1, E2 = [e[0] for e in edges if len(e)==3 and e[2]==23][0], [e[0] for e in edges if len(e)==3 and e[1]==23][0]
print("E1,E2",E1,E2)
def rate(name, a, b):
    t = d[name]["timestamp"]/1e6; m = (t>=a)&(t<b); return round(m.sum()/(b-a),1)
for nm in ("actuator_motors","vehicle_torque_setpoint","vehicle_thrust_setpoint","esc_status","trajectory_setpoint","indi_control_status"):
    if nm in d: print(nm, "rate Hz pre/in/post(98-104)", rate(nm,E1-12,E1-0.2), rate(nm,E1+0.3,E2-0.3), rate(nm,E2+0.3,E2+6))
st = d["indi_control_status"]
for k in ("mode_active","outputs_published","setpoint_hold","allocator_valid","saturated","thrust_unachieved","motor_rpm_stale_mask","motor_rpm_frozen_mask"):
    v = st[k]; print(k, "min/max/mean", v.min(), v.max(), round(float(v.mean()),3))
print("thrust_scale min", st["thrust_scale"].min(), "yaw_scale min", st["yaw_scale"].min(), "rp_scale min", st["roll_pitch_scale"].min())
am = d["actuator_motors"]; ta = am["timestamp"]/1e6
mean = np.mean([am[f"control[{i}]"] for i in range(4)], axis=0)
q = d["vehicle_attitude"]; tq = q["timestamp"]/1e6
w,x,y,z = [q[f"q[{i}]"] for i in range(4)]
tilt = np.degrees(np.arccos(np.clip(1-2*(x*x+y*y),-1,1)))
lp = d["vehicle_local_position"]; tl = lp["timestamp"]/1e6; h = -lp["z"]
def med(t,v,a,b): m=(t>=a)&(t<b); return float(np.median(v[m])) if m.any() else float("nan")
for name,E in (("entry",E1),("exit",E2)):
    tb, ta_ = med(ta,mean,E-0.5,E-0.05), med(ta,mean,E+0.05,E+0.5)
    print(name, "mean motor cmd before/after", round(tb,4), round(ta_,4), "step % of before", round(100*(ta_-tb)/tb,1))
    mm = (ta>=E-0.5)&(ta<=E+1.0); print(name, "max |motor mean - before| in +-1s %:", round(100*np.max(np.abs(mean[mm]-tb))/tb,1))
    tt = med(tq,tilt,E-0.5,E-0.05), med(tq,tilt,E+0.05,E+0.5)
    m2 = (tq>=E-0.2)&(tq<=E+1.0); print(name, "tilt deg before/after", [round(v,2) for v in tt], "max tilt jump vs before", round(float(np.max(np.abs(tilt[m2]-tt[0]))),2))
    hb = med(tl,h,E-1,E-0.05); m3=(tl>=E)&(tl<=E+3); print(name,"height before",round(hb,3),"min in 3s after",round(float(h[m3].min()),3),"dip",round(hb-float(h[m3].min()),3))
mi=(tl>=E1+3)&(tl<=E2-0.5); print("INDI hold height mean/std", round(float(h[mi].mean()),3), round(float(h[mi].std()),3))
for ax in ("x","y"):
    v = lp[ax][mi]; print("hold", ax, "std", round(float(v.std()),3), "range", round(float(v.max()-v.min()),3))
# stock-vs-module samples: actuator_motors with stock torque_setpoint activity
ts = d["vehicle_torque_setpoint"]["timestamp"]/1e6
print("torque_setpoint last time before 97:", round(float(ts[ts<E2].max()),3), "in-window count", int(((ts>E1+0.2)&(ts<E2-0.2)).sum()))
ac = d["esc_status"]; print("esc_status keys", [k for k in ac.keys()][:12])

print("---- setpoint_hold, tracking")
sh=st["setpoint_hold"]; print("setpoint_hold min/max/mean", sh.min(), sh.max(), round(float(sh.mean()),3), "keys", [k for k in st.keys() if "err" in k or "pos" in k or "sp" in k][:12])
if "trajectory_setpoint" in d: print("trajectory_setpoint n", len(d["trajectory_setpoint"]["timestamp"]))
x0=lp["x"][(tl>=E1-1)&(tl<E1)].mean(); y0=lp["y"][(tl>=E1-1)&(tl<E1)].mean()
mi=(tl>=E1)&(tl<=E2); print("pos wrt entry point: x mean/maxabs", round(float((lp["x"][mi]-x0).mean()),3), round(float(np.abs(lp["x"][mi]-x0).max()),3), "y", round(float((lp["y"][mi]-y0).mean()),3), round(float(np.abs(lp["y"][mi]-y0).max()),3), "h max dev", round(float(np.abs(h[mi]-hb_e).max()),3) if False else "")
