"""P8.2.e3 per-flight metrics. Reason it exists: g55_check / metrics.error_stats give RMS only; max error, z max, tilt max, hover RMS and
the vel-step rise/overshoot/settle (logic copied from p82e1_vstep_probe/vs_metrics.py, which has hard-coded paths) are needed.
P8.4.b copy of p84a_pretest/track_metrics.py plus branches corner_square (reference from corner_path.py) and gust_x (hover, step-gust window).
usage: track_metrics.py LOG.ulg RUN.json OUT.json   (truth = metrics.truth_local_position, as g55_check)"""
import sys, json, os
import numpy as np
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import metrics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corner_path
from pyulog import ULog
log, rj, out = sys.argv[1:4]
run = json.load(open(rj)); u = ULog(log)
ev = {e["name"]: e for e in run["events"]}
gt, src = metrics.truth_local_position(u)
t_us = gt["timestamp"].astype(float); t = t_us * 1e-6
att = [d for d in u.data_list if d.name == "vehicle_attitude_groundtruth"][0].data
ta = att["timestamp"].astype(float)
q = np.column_stack([att["q[%d]" % i] for i in range(4)])
tilt = np.degrees(np.arccos(np.clip(1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2), -1, 1)))
def tilt_max(a, b): m = (ta >= a) & (ta <= b); return float(tilt[m].max())
res = {"log": os.path.abspath(log), "scenario": run["scenario"], "seed": run["seed"], "truth_source": src}
sc = run["scenario"]
if sc in ("o1_lemniscate", "traj_lemniscate", "o2_circle_z", "lem_slow"):   # e4: held-out path scenarios, same metrics
    t0 = ev["traj"]["t_us"]; t1 = t0 + ev["traj"]["dur_s"] * 1e6
    m = (t_us >= t0) & (t_us < t1)
    pos = np.column_stack([gt[k][m] for k in ("x", "y", "z")])
    ref = metrics.analytic_reference(run["trajectory"], run["trajectory"]["t0_us"], run["hold_pos_ned"], t_us[m])
    d = pos - ref; dh = np.hypot(d[:, 0], d[:, 1])
    res.update(h_rms=float(np.sqrt(np.mean(dh ** 2))), h_max=float(dh.max()), z_rms=float(np.sqrt(np.mean(d[:, 2] ** 2))),
               z_max=float(np.abs(d[:, 2]).max()), tilt_max_deg=tilt_max(t0, t1))
elif sc == "corner_square":
    t0 = ev["traj"]["t_us"]; t1 = t0 + ev["traj"]["dur_s"] * 1e6
    m = (t_us >= t0) & (t_us < t1); hp = np.array(run["hold_pos_ned"])
    tt = (t_us[m] - run["trajectory"]["t0_us"]) * 1e-6
    ref = np.array([corner_path.ref(x)[0] for x in tt]) + hp
    pos = np.column_stack([gt[k][m] for k in ("x", "y", "z")])
    d = pos - ref; dh = np.hypot(d[:, 0], d[:, 1])
    # corner overshoot: max horizontal distance from the reference corner point in the 1.5 s after each arrival (leg end)
    ov = []
    for k in range(4 * corner_path.LAPS):
        te = (k + 1) * corner_path.LEG_T; mk = (tt >= te) & (tt < te + 1.5)
        if mk.any(): ov.append(float(dh[mk].max()))
    res.update(h_rms=float(np.sqrt(np.mean(dh ** 2))), h_max=float(dh.max()), z_rms=float(np.sqrt(np.mean(d[:, 2] ** 2))),
               z_max=float(np.abs(d[:, 2]).max()), corner_err_max_1p5s=max(ov), tilt_max_deg=tilt_max(t0, t1))
elif sc == "gust_x":
    t0 = ev["dist"]["t_us"]; t1 = t0 + 28e6; hp = np.array(run["hold_pos_ned"]); w = run["wind"]
    m = (t_us >= t0) & (t_us < t1)
    dx = gt["x"][m] - hp[0]; dy = gt["y"][m] - hp[1]; dz = gt["z"][m] - hp[2]; tt = t[m] - t0 * 1e-6; dh = np.hypot(dx, dy)
    tg = 12.0; after = tt >= tg   # gust starts 2 s ramp + 10 s hold after onset (disturbance.py)
    bad = np.where(after & (dh > 0.3))[0]
    res.update(wind=w, dh_max=float(dh.max()), dx_max=float(dx.max()), dy_absmax=float(np.abs(dy).max()), dz_absmax=float(np.abs(dz).max()),
               dh_before_gust_max=float(dh[tt < tg].max()), t_dh_max_after_gust_s=float(tt[np.argmax(np.where(after, dh, -1))] - tg),
               last_t_over_0p3m_after_gust_s=float(tt[bad].max() - tg) if len(bad) else 0.0, tilt_max_deg=tilt_max(t0, t1))
elif sc == "offb_vel_step":
    ts = ev["vstep"]["t_us"]; m = (t_us >= ts - 0.3e6) & (t_us <= ts + 5.0e6)
    vx = gt["vx"]; vz = gt["vz"]
    i0 = np.argmax(vx > 0.1); t00 = t[i0]
    mm = (t >= t00 - 0.3) & (t <= t00 + 5.0); tt = t[mm] - t00; v = vx[mm]
    r = lambda fr: float(tt[np.argmax(v >= fr * 2)])
    e = v - 2; bad = (np.abs(e) > 0.1) & (tt > 0.3) & (tt < 4.8)  # step lasts 5 s, then setpoint returns to 0
    ms = (t_us >= ts) & (t_us < ts + 5e6)   # P8.4.b: vx error RMS vs the 2 m/s step reference over the 5 s step
    res.update(vx_err_rms=float(np.sqrt(np.mean((gt['vx'][ms] - 2.0) ** 2))), t90_s=r(.9), rise_10_90_s=r(.9) - r(.1), overshoot_pct=float((v.max() - 2) / 2 * 100), vx_peak=float(v.max()),
               settle_s=float(tt[np.where(bad)[0].max()]) if bad.any() else 0.0, vz_up_peak=float(-vz[mm].min()), vz_dip_min=float(-vz[mm].max()),
               tilt_max_deg=tilt_max(t00 * 1e6, (t00 + 5) * 1e6))
    z_up = -gt["z"]; base = np.mean(z_up[(t_us >= ts - 0.5e6) & (t_us < ts)])
    sm = (t_us >= ts) & (t_us <= ev["vhold"]["t_us"] + 4e6)
    res.update(z_up_excursion_cm=float((z_up[sm] - base).max() * 100), z_down_excursion_cm=float((base - z_up[sm]).max() * 100),
               z_absmax_cm=float(np.abs(z_up[sm] - base).max() * 100))
elif sc == "hover":
    t0 = ev["hold"]["t_us"]; t1 = t0 + 30e6
    m = (t_us >= t0) & (t_us < t1); hp = np.array(run["hold_pos_ned"])
    dx = gt["x"][m] - hp[0]; dy = gt["y"][m] - hp[1]; dz = gt["z"][m] - hp[2]
    res.update(window_s=30.0, xy_rms=float(np.sqrt(np.mean(dx ** 2 + dy ** 2))), z_rms=float(np.sqrt(np.mean(dz ** 2))),
               xy_rms_about_mean=float(np.sqrt(np.var(dx) + np.var(dy))), z_rms_about_mean=float(np.std(dz)), tilt_max_deg=tilt_max(t0, t1))
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res))
