"""P6.G5.N5: INDI mode never entered. usage: check_never_entered.py RUN_DIR... ; writes RUN_DIR/never_entered.json.
nav_state 23 = INDI external mode. Module publishes: indi_control_status (never logged if the module never published it) and actuator_motors
(same topic as control_allocator's; as n1n4_edges.py, a second publisher shows as a higher sample rate / short dt: ratio = n*median_dt/span)."""
import json, sys, numpy as np
from pyulog import ULog
for run in sys.argv[1:]:
    u = ULog(run + "/flight.ulg"); d = {x.name: x.data for x in u.data_list if x.multi_id == 0}
    nav = sorted(int(x) for x in set(d["vehicle_status"]["nav_state"]))
    ics = d.get("indi_control_status"); n_ics = 0 if ics is None else len(ics["timestamp"])
    n_pub = 0 if ics is None or "outputs_published" not in ics else int(np.sum(ics["outputs_published"] > 0))
    t = d["actuator_motors"]["timestamp"] * 1e-6; dt = np.diff(t); med = float(np.median(dt))
    ratio = float(len(t) * med / (t[-1] - t[0])); short = int(np.sum(dt < 0.5 * med))
    en = u.initial_parameters.get("MC_INDI_EN")
    r = {"MC_INDI_EN": en, "nav_states_seen": nav, "never_nav_23": 23 not in nav, "indi_control_status_samples": n_ics, "outputs_published_true": n_pub,
         "actuator_motors_n": int(len(t)), "median_dt_ms": med * 1e3, "rate_ratio": ratio, "short_dt_samples_info_only": short}
    r["ok"] = bool(r["never_nav_23"] and n_pub == 0 and n_ics == 0 and 0.95 <= ratio <= 1.05)
    json.dump(r, open(run + "/never_entered.json", "w"), indent=1); print(run, r)
