"""S299 G5.3-hold validity extras per run dir: MC_INDI_EN, nav_state window, indi_control_status, truth rate, wind force (disturbance.csv). python3 validity.py RUN_DIR..."""
import json, sys, os
import numpy as np
from pyulog import ULog
for d in sys.argv[1:]:
    t0 = json.load(open(d + "/run.json"))["disturbance"]["onset_us"] * 1e-6
    u = ULog(d + "/flight.ulg"); ds = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    g = ds["vehicle_local_position_groundtruth"]; ts = g["timestamp"] * 1e-6
    w = (ts >= t0) & (ts <= t0 + 28)
    ic = ds.get("indi_control_status"); iw = (ic["timestamp"] * 1e-6 >= t0) & (ic["timestamp"] * 1e-6 <= t0 + 28) if ic is not None else None
    c = np.genfromtxt(d + "/disturbance.csv", delimiter=",", names=True)
    cw = (c["px4_time_s"] >= t0) & (c["px4_time_s"] <= t0 + 28)
    out = {"run": os.path.basename(d.rstrip("/")), "MC_INDI_EN": u.initial_parameters.get("MC_INDI_EN"), "GPS_DLY": u.initial_parameters.get("SIM_GZ_GPS_DLY"),
           "truth_rate_hz": float(w.sum() / 28.0), "indi_control_status_rows_in_window": int(iw.sum()) if ic is not None else None,
           "wind_fx_max_N": float(c["fx"][cw].max()), "wind_fx_mean_first12s_N": float(c["fx"][(c["px4_time_s"] >= t0 + 3) & (c["px4_time_s"] <= t0 + 12)].mean()),
           "wind_fx_expected_5ms_N": 0.5 * 1.225 * 0.012 * 25, "wind_fx_expected_8ms_N": 0.5 * 1.225 * 0.012 * 64}
    json.dump(out, open(d + "/validity.json", "w"), indent=1); print(out)
