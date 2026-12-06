import json, sys, os
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import numpy as np
from pyulog import ULog
from auto_smoke_check import takeoff_overshoot
R="/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_refly2"
W="/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p6_refly2/work"
for s in (1,2,3):
    n="n5_en1_s%d"%s; run=W+"/"+n
    sc=json.load(open("%s/%s.smoke.json"%(R,n))); g=sc["g54_other"]
    d={x.name:x.data for x in ULog(run+"/flight.ulg").data_list if x.multi_id==0}
    ts=d["takeoff_status"]; st=ts["takeoff_state"]; k=[i for i in range(1,len(st)) if st[i-1]==4 and st[i]==5]
    gt=d["vehicle_local_position_groundtruth"]; tg=gt["timestamp"]*1e-6; zu=-gt["z"]; pt=sc["phases_s"]
    z0=float(np.interp(pt["takeoff_cmd"],tg,zu))
    ov=takeoff_overshoot(tg,zu-z0,ts["timestamp"][k[0]]*1e-6,pt["takeoff_done"]+3.0,pt["hold_end"],3.0)
    td,rt=g["touchdown"],g["rtl"]
    print(n,"overshoot %.3f bounce %.3f vz %.3f tilt %.2f relift %.3f rtl %.3f"%(ov["overshoot_m"],ov["bounce_m"],td["vz_contact"],td["tilt_max_deg"],td["relift_m"],rt["max_err_m"]),
      "ok",ov["overshoot_ok"],ov["bounce_ok"],td["vz_ok"],td["tilt_ok"],td["relift_ok"],td["landed_ok"],rt["ok"])
