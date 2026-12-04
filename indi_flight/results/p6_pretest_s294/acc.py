import sys, numpy as np
from pyulog import ULog
u=ULog(sys.argv[1]); d={x.name:x.data for x in u.data_list if x.multi_id==0}
s=d["indi_control_status"]; t=s["timestamp"]/1e6
a=np.array([s[f"acceleration_setpoint[{i}]"] for i in range(3)])
print("status t",t[0],t[-1],"n",len(t),"dt max ms",round(float(np.diff(t).max()*1e3),1),"rate",round(len(t)/(t[-1]-t[0]),1))
print("accel_sp nonzero samples", int((np.abs(a).sum(0)>0).sum()),"of",a.shape[1])
for i,n in enumerate("xyz"): print(n,"mean %.3f std %.3f minmax %.3f %.3f"%(a[i].mean(),a[i].std(),a[i].min(),a[i].max()))
# esc frozen: count consecutive identical rpm samples >0.2s per motor in INDI window
e=d["esc_status"]; te=e["timestamp"]/1e6; m=(te>61.7)&(te<86.6)
for k in range(4):
    r=e[f"esc[{k}].esc_rpm"][m]; ch=np.count_nonzero(np.diff(r)!=0); print("esc",k,"rpm mean %.0f"%r.mean(),"changes",ch,"of",len(r)-1)
print("esc rate in window", round(m.sum()/(24.9),1))
