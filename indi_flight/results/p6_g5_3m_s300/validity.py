"""S300 G5.3M validity per run dir: MC_INDI_EN, plant params, nav_state set, indi_control_status rows and truth rate in the mission window, vmax time into leg. python3 validity.py RUN_DIR..."""
import json, sys, os
import numpy as np
from pyulog import ULog
for d in sys.argv[1:]:
    W = json.load(open(d + "/waypoints.json")); t0, t1 = W["window"]
    u = ULog(d + "/flight.ulg"); ds = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    g = ds["vehicle_local_position_groundtruth"]; ts = g["timestamp"] * 1e-6; w = (ts >= t0) & (ts <= t1)
    ic = ds.get("indi_control_status"); iw = int(((ic["timestamp"] * 1e-6 >= t0) & (ic["timestamp"] * 1e-6 <= t1)).sum()) if ic is not None else None
    v = np.hypot(g["vx"], g["vy"]); k = np.argmax(np.where(w, v, 0))
    leg = [i for i, l in enumerate(W["legs"]) if l["start_s"] <= ts[k]][-1]
    vs = ds["vehicle_status"]; n = (vs["timestamp"] * 1e-6 >= t0) & (vs["timestamp"] * 1e-6 <= t1)
    p = u.initial_parameters
    out = {"run": os.path.basename(d.rstrip("/")), "MC_INDI_EN": p.get("MC_INDI_EN"), "MC_INDI_W_MAX": p.get("MC_INDI_W_MAX"), "GPS_DLY": p.get("SIM_GZ_GPS_DLY"),
           "SENS_GNSS0_DELAY": p.get("SENS_GNSS0_DELAY"), "nav_states_in_window": sorted({int(a) for a in vs["nav_state"][n]}),
           "truth_rate_hz": float(w.sum() / (t1 - t0)), "indi_control_status_rows_in_window": iw, "edges_logged_as_applied": W["edges_logged_as_applied"],
           "vmax_mps": float(v[k]), "vmax_leg": leg, "vmax_s_after_leg_start": float(ts[k] - W["legs"][leg]["start_s"])}
    json.dump(out, open(d + "/validity.json", "w"), indent=1); print(out)
