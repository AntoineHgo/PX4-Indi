import sys, numpy as np
from pyulog import ULog
u=ULog(sys.argv[1],["indi_control_status","vehicle_acceleration","vehicle_status","vehicle_land_detected","trajectory_setpoint"])
d={x.name:x.data for x in u.data_list}
csv=np.loadtxt(sys.argv[2],delimiter=",",skiprows=1); nz=np.flatnonzero(np.abs(csv[:,4])>1e-9); t0,t1=csv[nz[0],1],csv[nz[-1],1]
print("dist window px4 time", t0, t1)
for n in ("indi_control_status","vehicle_acceleration","trajectory_setpoint"):
    if n in d:
        t=d[n]["timestamp"]*1e-6; m=(t>=t0)&(t<t1); print(n, "rate in window %.1f Hz"%(m.sum()/(t1-t0)), "max gap ms %.1f"%(np.diff(t[m]).max()*1e3 if m.sum()>1 else -1))
    else: print(n,"missing")
vs=d["vehicle_status"]; t=vs["timestamp"]*1e-6; m=(t>=t0-1)&(t<=t1+1); print("nav_state in window +-1 s:", set(vs["nav_state"][m].tolist()))
st=d["indi_control_status"]; t=st["timestamp"]*1e-6; m=(t>=t0)&(t<t1)
print("setpoint_hold any", st["setpoint_hold"][m].any(), "mode_active all", st["mode_active"][m].all())
# onset vs first accel response: log time origin of log start
print("ulog start us", u.start_timestamp)
