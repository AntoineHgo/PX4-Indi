#!/usr/bin/env python3
"""S336 creep-cause test: does drag (d = c*v) explain the tilt rising during the acceleration hold?
usage: python3 step_creep.py FLIGHT_DIR [...]   (read-only; uses step_score.score_flight for t_on/t_end)"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import step_score as ss
from pyulog import ULog
G = ss.G

def sm_deriv(t, v, w=0.15):
    """local linear fit slope over +-w s (least squares), per sample"""
    out = np.empty_like(v)
    for i in range(len(t)):
        m = np.abs(t - t[i]) <= w
        out[i] = np.polyfit(t[m], v[m], 1)[0] if m.sum() > 3 else np.nan
    return out

def run(path):
    res = ss.score_flight(path); st = json.load(open(os.path.join(path, "steps.json")))
    ul = ULog(os.path.join(path, "flight.ulg"))
    ned = np.array(st["a_ned_xy"]); ia = int(np.argmax(np.abs(ned))); sg = np.sign(ned[ia])
    t_on = res["t_on_us"]; t_end = t_on + 1.5e6
    lp = ul.get_dataset("vehicle_local_position_groundtruth").data
    t = lp["timestamp"].astype(float); m = (t >= t_on - 0.3e6) & (t <= t_end + 0.3e6)
    ts = (t[m] - t_on) / 1e6
    v = sg * lp["vy" if ia else "vx"][m]
    a = sm_deriv(ts, v)
    aup = sm_deriv(ts, -lp["vz"][m])
    q = ul.get_dataset("vehicle_attitude_groundtruth").data
    qq = np.stack([q["q[%d]" % k] for k in range(4)], 1)
    r, p, y = ss.g2.euler_zyx_deg(qq)
    tr = r if st["axis"] == "roll" else -p
    base = np.median(tr[(q["timestamp"] >= t_on - 1e6) & (q["timestamp"] < t_on)])
    tilt = np.interp(t[m], q["timestamp"], (tr - base))  # step_score convention: step-positive already (sign +1)
    f = (G + aup) * np.tan(np.radians(tilt))
    d = f - a
    h = (ts >= 0.4) & (ts <= 1.5)          # after the tilt has formed, until release
    c, c0 = np.polyfit(v[h], d[h], 1)       # d = c*v + c0
    c1 = float(np.sum(v[h] * d[h]) / np.sum(v[h] ** 2))   # through origin
    R2 = lambda dd, pred: 1 - np.sum((dd - pred) ** 2) / np.sum((dd - dd.mean()) ** 2)
    st_ = ul.get_dataset("indi_control_status").data; ts2 = (st_["timestamp"] - t_on) / 1e6; h2 = (ts2 >= 0.4) & (ts2 <= 1.5)
    va = ul.get_dataset("vehicle_acceleration").data; tv = (va["timestamp"] - t_on) / 1e6; hv = (tv >= 0.4) & (tv <= 1.5)
    ab = va["xyz[%d]" % (1 if st["axis"] == "roll" else 0)][hv]
    if os.environ.get('TABLE'):
        for tt in np.arange(0, 1.6, 0.2):
            i = int(np.argmin(abs(ts - tt))); print('t=%.1f v=%.2f a=%.2f tilt=%.1f f=%.2f d=%.2f' % (ts[i], v[i], a[i], tilt[i], f[i], d[i]))
    e = lambda x: (round(float(x), 3))
    return dict(flight=os.path.basename(path.rstrip("/")), tune=st["tune"], c_origin=e(c1), R2_origin=e(R2(d[h], c1 * v[h])),
                c_affine=e(c), c0=e(c0), R2_affine=e(R2(d[h], c * v[h] + c0)), v_end=e(v[ts <= 1.5][-1]), a_truth_mean=e(a[h].mean()),
                a_truth_0p4_1p5=[e(a[h][0]), e(a[h][-1])], f_mean=e(f[h].mean()), d_mean=e(d[h].mean()), tilt_0p4=e(np.interp(0.4, ts, tilt)),
                tilt_1p4=e(np.interp(1.4, ts, tilt)), peak=e(res["peak_deg"]),
                a_sp_indi_mean=e(sg * st_["acceleration_setpoint[%d]" % ia][h2].mean()),
                bodyaccel_mean_abs=e(abs(ab.mean())), thrust_measured_mean=e(st_["thrust_measured"][h2].mean()),
                aup_mean=e(aup[h].mean()), vz_mean=e(lp["vz"][m][h].mean()))

if __name__ == "__main__":
    for pth in sys.argv[1:]:
        print(json.dumps(run(pth)))
