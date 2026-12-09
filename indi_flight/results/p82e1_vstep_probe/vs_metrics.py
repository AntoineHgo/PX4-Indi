import sys,json,numpy as np
from pyulog import ULog
out={}
for tag,f,ts in [("s402_s1","/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p6_refly2/indi_offb_vel_step_s1.ulg",6.008),("setA_s1",sys.argv[1],6.011)]:
    u=ULog(f,["vehicle_local_position_groundtruth"]);d=u.get_dataset("vehicle_local_position_groundtruth").data
    t=d["timestamp"]/1e6;vx=d["vx"];vz=d["vz"]
    # step time from json is relative to log ref; use first time vx>0.1 after hover as anchor
    i0=np.argmax(vx>0.1);t0=t[i0]
    m=(t>=t0-0.3)&(t<=t0+5.0);tt=t[m]-t0;v=vx[m]
    r=lambda fr:float(tt[np.argmax(v>=fr*2)])
    rise=r(.9)-r(.1);ov=float(v.max()-2)/2*100
    out_of=np.abs(v-2)>0.1;ts_=float(tt[np.where(out_of&(tt>0.3))[0].max()]+0.0) if (out_of&(tt>0.3)).any() else 0.0
    # last time |v-2|>0.1 (settle 5%), and osc: sign changes of v-2 after 1s with amp>0.02
    e=v-2;k=(tt>1.0)&(tt<4.0);sc=int(np.sum(np.diff(np.sign(e[k]))!=0));
    out[tag]=dict(t90_s=r(.9),rise10_90_s=rise,overshoot_pct=ov,vx_peak=float(v.max()),settle_5pct_s=ts_,err_pp_1to4s=float(np.ptp(e[k])),zero_crossings_1to4s=sc,vz_up_peak=float(-vz[m].min()),vz_dip_min=float(-vz[m].max()))
print(json.dumps(out,indent=1))
json.dump(out,open("/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p82e1_vstep_probe/vel_step_metrics.json","w"),indent=1)
