"""P8.4.b pre-test check that a cell does what it claims, from flight.ulg (sim ground truth).
usage: check_cell.py RUN_DIR [BASELINE_RUN_DIR]. Prints: mean/max tilt and mean ground-truth world velocity in the scored window,
mean motor command (actuator_motors, mean of 4) in the POSCTL hover before offboard (payload check) and in the window, and
for wind runs the wind block. Baseline = same-stack unwind/unloaded flight (p84a h1_indi)."""
import sys, json, numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import metrics
from pyulog import ULog
def go(d):
    run = json.load(open(d + "/run.json")); u = ULog(d + "/flight.ulg"); gt, _ = metrics.truth_local_position(u)
    t = gt["timestamp"] * 1e-6
    ev = {e["name"]: e for e in run["events"]}; seg = "traj" if "traj" in ev else "dist"
    t0 = ev[seg]["t_us"] * 1e-6; t1 = t0 + ev[seg]["dur_s"]
    m = (t >= t0) & (t < t1)
    att = [x for x in u.data_list if x.name == "vehicle_attitude_groundtruth"][0].data
    q = np.column_stack([att["q[%d]" % i] for i in range(4)]); ta = att["timestamp"] * 1e-6
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2), -1, 1))); ma = (ta >= t0) & (ta < t1)
    am = [x for x in u.data_list if x.name == "actuator_motors"][0].data; tm = am["timestamp"] * 1e-6
    thr = np.mean([am["control[%d]" % i] for i in range(4)], axis=0)
    te = run["t_entry_us"] * 1e-6; mh = (tm >= te - 10) & (tm < te - 1)   # POSCTL hover before offboard entry (wind not yet on)
    out = dict(run=d.split("/")[-1], mean_vx=float(gt["vx"][m].mean()), mean_vy=float(gt["vy"][m].mean()), max_vx=float(gt["vx"][m].max()),
               tilt_mean=float(tilt[ma].mean()), tilt_max=float(tilt[ma].max()), motor_hover_pre=float(thr[mh].mean()),
               motor_mean_window=float(thr[(tm >= t0) & (tm < t1)].mean()), wind=run.get("wind"), mass=(run.get("model_variant") or {}).get("mass"))
    return out
for d in sys.argv[1:]: print(json.dumps(go(d)))
