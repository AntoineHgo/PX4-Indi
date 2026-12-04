import sys, glob, os, numpy as np
from pyulog import ULog
f = sorted(glob.glob(sys.argv[1]+"/rootfs/fs/log/*/*.ulg"), key=lambda p: -os.path.getsize(p))[0]
print(f)
u = ULog(f); d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
vs = d["vehicle_status"]; ns = vs["nav_state"]; t = vs["timestamp"]/1e6
print("nav edges", [(round(t[0],2), int(ns[0]))]+[(round(t[i],3), int(ns[i-1]), int(ns[i])) for i in range(1,len(ns)) if ns[i]!=ns[i-1]])
print("failsafe any", vs["failsafe"].max() if "failsafe" in vs else None)
E1=[t[i] for i in range(1,len(ns)) if ns[i]==23 and ns[i-1]!=23][0]
aos=vs["accepts_offboard_setpoints"]; m=ns==23
print("accepts_offboard in INDI min/max", aos[m].min(), aos[m].max(), "outside max", aos[~m].max())
ts=d["trajectory_setpoint"]; tt=ts["timestamp"]/1e6
for a,b,n in ((E1,E1+10,"hold10"),(E1+10,E1+30,"leg"),(E1+30,E1+40,"post")):
    k=(tt>=a)&(tt<b); print("trajectory_setpoint",n,k.sum()/(b-a),"Hz")
    if k.any(): print("  x,y,z first/last", [round(float(ts[c][k][0]),2) for c in("position[0]","position[1]","position[2]")],[round(float(ts[c][k][-1]),2) for c in("position[0]","position[1]","position[2]")])
for nm in ("vehicle_local_position_groundtruth","vehicle_local_position"):
    p=d[nm]; tp=p["timestamp"]/1e6
    def at(a,b): k=(tp>=a)&(tp<b); return np.array([p["x"][k],p["y"][k],p["z"][k]])
    h=at(E1+8,E1+10).mean(1); tg=h+np.array([5,0,0])
    print(nm,"hold pt",h.round(3),"target",tg.round(3))
    for a,b,n in ((E1+10,E1+30,"leg"),(E1+25,E1+30,"last5s leg"),(E1+30,E1+40,"post10")):
        x=at(a,b); e=np.linalg.norm(x-tg[:,None],axis=0); print("  ",n,"dist to target min/mean/max",e.min().round(3),e.mean().round(3),e.max().round(3),"x range",x[0].min().round(3),x[0].max().round(3))
    x=at(E1+30,E1+40); print("  post drift: start->end",np.linalg.norm(x[:,-1]-x[:,0]).round(3),"max excursion from start",np.linalg.norm(x-x[:,[0]],axis=0).max().round(3))
q=d["vehicle_attitude"]; w,x,y,z=[q[f"q[{i}]"] for i in range(4)]; tq=q["timestamp"]/1e6
tilt=np.degrees(np.arccos(np.clip(1-2*(x*x+y*y),-1,1))); k=(tq>=E1)&(tq<E1+40); print("max tilt in INDI window deg",tilt[k].max().round(2))
st=d["indi_control_status"]; bad=[c for c,v in st.items() if v.dtype.kind=="f" and np.isnan(v).any()]
print("indi_control_status samples",len(st["timestamp"]),"fields with NaN",bad, "setpoint_hold min/max",st["setpoint_hold"].min(),st["setpoint_hold"].max())
tsx=st["timestamp"]/1e6
for a,b,n in ((E1,E1+10,"hold10"),(E1+10,E1+30,"leg"),(E1+30,E1+40,"post")):
    k=(tsx>=a)&(tsx<b); print("setpoint_hold mean",n,st["setpoint_hold"][k].mean().round(3))
