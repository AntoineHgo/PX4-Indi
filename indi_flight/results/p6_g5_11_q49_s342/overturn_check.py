import sys,numpy as np
from pyulog import ULog
for r in sys.argv[1:]:
    u=ULog(r+"/flight.ulg"); d={x.name:x.data for x in u.data_list if x.multi_id==0}
    l=d["vehicle_local_position"]; t=l["timestamp"]/1e6
    ta={"indi1":71.2425,"pidhold1":71.18125}[r.split('/')[-1]]
    # offset of sim time vs log time: use xy_reset_counter
    rc=l["xy_reset_counter"]; i=np.nonzero(np.diff(rc))[0]
    print(r,"xy_reset_counter increments:",len(i),"final",rc[-1], "at t",t[i+1])
    t0=t[i[0]+1]
    # jumps in estimate: step between samples
    dx=np.hypot(np.diff(l["x"]),np.diff(l["y"])); big=np.nonzero(dx>0.15)[0]
    print(" estimate steps >0.15 m at t-t0:",[(round(t[b+1]-t0,2),round(dx[b],2)) for b in big])
    g=d.get("vehicle_local_position_groundtruth")
    for dt in (-1,0.5,2,5,8,11):
        k=np.searchsorted(t,t0+dt); print(" dt",dt,"est xy",round(l["x"][k],3),round(l["y"][k],3))
    if g is not None:
        gt=g["timestamp"]/1e6
        for dt in (-1,2,5,8,11):
            k=np.searchsorted(gt,t0+dt); print(" dt",dt,"truth xy",round(g["x"][k],3),round(g["y"][k],3))
