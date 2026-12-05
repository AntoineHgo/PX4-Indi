"""S319 per-flight checks: entry edge, INDI active through window, accel vibration, logged rates. usage: checks.py RUNDIR -> prints t_entry t_end json"""
import sys, json, numpy as np
from pyulog import ULog
d = sys.argv[1]
u = ULog(d + "/flight.ulg", ["vehicle_status", "sensor_accel", "esc_status", "actuator_motors", "indi_control_status", "vehicle_local_position"])
T0 = u.start_timestamp
g = lambda n, i=0: u.get_dataset(n, i).data
vs = g("vehicle_status"); tv = (vs["timestamp"].astype(np.int64) - T0) * 1e-6; nav = vs["nav_state"]
idx = np.flatnonzero(nav == 23); te, tl = float(tv[idx[0]]), float(tv[idx[-1]])
exitidx = np.flatnonzero((tv > te) & (nav != 23)); tx = float(tv[exitidx[0]]) if exitidx.size else None
m = (tv >= te + 0.3) & (tv <= tx if tx else True); nonindi = int(np.sum(nav[m] != 23))
r = {"t_entry": te, "t_exit": tx, "nav23_samples_after_entry+0.3_to_exit_not23": nonindi}
ic = g("indi_control_status"); ti = (ic["timestamp"].astype(np.int64) - T0) * 1e-6
r["indi_status_rate_hz"] = float(np.sum((ti > te) & (ti < tx)) / (tx - te)); r["indi_status_first_last"] = [float(ti[ti > te][0]), float(ti[ti < tx][-1])]
sa = g("sensor_accel"); ts = (sa["timestamp"].astype(np.int64) - T0) * 1e-6; w = (ts > te + 5) & (ts < tx - 2)
from scipy.signal import butter, filtfilt
fs = 1 / np.median(np.diff(ts[w])); b, a = butter(4, 30 / (fs / 2), "high")
r["sensor_accel_rate_hz"] = float(fs)
r["accel_hp30_rms_m_s2"] = [float(np.std(filtfilt(b, a, sa[k][w]))) for k in ("x", "y", "z")]
for n, i in (("esc_status", 1), ("actuator_motors", 0)):
    dd = g(n, i); t = (dd["timestamp"].astype(np.int64) - T0) * 1e-6; r[n + "_rate_hz"] = float(1 / np.median(np.diff(t[(t > te) & (t < tx)])))
lp = g("vehicle_local_position"); r["z_end_window"] = float(lp["z"][np.searchsorted((lp["timestamp"].astype(np.int64) - T0) * 1e-6, tx) - 1])
print(json.dumps(r, indent=1))
