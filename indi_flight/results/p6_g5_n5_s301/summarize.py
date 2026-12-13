"""P6.G5.N5: per-run table. Calls the existing G5.4 scorer bench/auto_smoke_check.py (--json score.json, run beforehand) and its
takeoff_overshoot() function (the scorer skips the overshoot when no INDI ramp topic exists; the edge here is the stock takeoff_status rampup->flight)."""
import json, sys, glob, os
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import numpy as np
from pyulog import ULog
from auto_smoke_check import takeoff_overshoot
here = os.path.dirname(os.path.abspath(__file__)); rows = []
for run in sorted(glob.glob(here + "/en?_s?")):
    s = json.load(open(run + "/score.json")); n = json.load(open(run + "/never_entered.json")); g = s["g54_other"]
    d = {x.name: x.data for x in ULog(run + "/flight.ulg").data_list if x.multi_id == 0}
    ts = d["takeoff_status"]; st = ts["takeoff_state"]; k = [i for i in range(1, len(st)) if st[i - 1] == 4 and st[i] == 5]
    gt = d["vehicle_local_position_groundtruth"]; tg = gt["timestamp"] * 1e-6; zu = -gt["z"]; pt = s["phases_s"]
    z0 = float(np.interp(pt["takeoff_cmd"], tg, zu))
    ov = takeoff_overshoot(tg, zu - z0, ts["timestamp"][k[0]] * 1e-6, pt["takeoff_done"] + 3.0, pt["hold_end"], 3.0)
    td, rt = g["touchdown"], g["rtl"]
    r = dict(run=os.path.basename(run), overshoot_m=ov["overshoot_m"], bounce_m=ov["bounce_m"], td_vz=td["vz_contact"], tilt_deg=td["tilt_max_deg"], relift_m=td["relift_m"],
             rtl_err_m=rt["max_err_m"], never_entered=n["ok"], nav=n["nav_states_seen"], rate_ratio=n["rate_ratio"], indi_status_samples=n["indi_control_status_samples"])
    r["pass"] = bool(ov["overshoot_ok"] and ov["bounce_ok"] and td["vz_ok"] and td["tilt_ok"] and td["relift_ok"] and td["landed_ok"] and rt["ok"] and n["ok"])
    rows.append(r); json.dump(r, open(run + "/n5_row.json", "w"), indent=1)
    print("| %(run)s | %(overshoot_m).3f | %(td_vz).3f | %(tilt_deg).2f | %(rtl_err_m).3f | %(never_entered)s (nav %(nav)s, ratio %(rate_ratio).4f, status n=%(indi_status_samples)d) | %(pass)s |" % r)
