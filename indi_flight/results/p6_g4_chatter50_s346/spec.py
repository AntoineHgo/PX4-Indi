"""S346 supplementary: amplitude (RMS in +-0.7 Hz band, from Welch PSD, 4 s segments) of the motor-collective in the cruise window at 33.3 and 50 Hz, and the largest peak 10-100 Hz. Not the verdict scorer."""
import sys, numpy as np
from pyulog import ULog
from scipy.signal import welch
for name, ulg, w in [("indi_sp33_frozen", "build/p6_refly_frozen_s337/work/g4_cruise_typical_s2/flight.ulg", None), ("indi_sp50", "%s/indi_sp50/flight.ulg" % sys.argv[1], None), ("pid_sp33", "%s/pid_sp33/flight.ulg" % sys.argv[1], None), ("pid_sp50", "%s/pid_sp50/flight.ulg" % sys.argv[1], None)]:
    u = ULog(ulg, ["actuator_motors", "vehicle_status"]); d = u.get_dataset("actuator_motors").data
    v = u.get_dataset("vehicle_status").data; nav = v["nav_state"]; vt = (v["timestamp"].astype(np.int64) - u.start_timestamp) * 1e-6
    k = 23 if name.startswith("indi") else 14; t0 = vt[np.flatnonzero(nav == k)[0]] + 3 + 3
    t = (d["timestamp"].astype(np.int64) - u.start_timestamp) * 1e-6; m = np.mean([d["control[%d]" % i] for i in range(4)], axis=0)
    sel = (t >= t0) & (t <= t0 + 32); tt, mm = t[sel], m[sel]; fs = 1 / np.median(np.diff(tt))
    f, P = welch(mm - mm.mean(), fs=fs, nperseg=int(4 * fs), noverlap=int(2 * fs)); df = f[1] - f[0]
    rms = lambda c: np.sqrt(P[(f > c - .7) & (f < c + .7)].sum() * df)
    s = (f > 10) & (f < 100); i = np.argmax(P[s] * 1.0)
    print("%-18s fs=%.0f  coll RMS@33.3=%.2e  @50=%.2e  top 10-100Hz: %.1f Hz %.2e" % (name, fs, rms(33.3), rms(50.0), f[s][i], rms(f[s][i])))
