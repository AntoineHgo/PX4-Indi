"""P8.2.e3 per-flight metrics. Reason it exists: g55_check / metrics.error_stats give RMS only; max error, z max, tilt max, hover RMS and
the vel-step rise/overshoot/settle (logic copied from p82e1_vstep_probe/vs_metrics.py, which has hard-coded paths) are needed.
usage: track_metrics.py LOG.ulg RUN.json OUT.json   (truth = metrics.truth_local_position, as g55_check)
usage: track_metrics.py --selftest   (vel-step window self-test, numpy only)

S421 fix (Q59 owner item 1, scorer defect, reason iv "measures the wrong quantity"): the vel-step window used to run to t00 + 5.0 s with
t00 = first vx > 0.1, i.e. 0.23-0.25 s PAST the step-down setpoint edge (the setpoint steps 2 -> 0 m/s at ~t00 + 4.77 s). The vx spike that follows
the down-edge (non-minimum-phase response, vx 2.06-2.12 m/s on both stacks) was reported as "overshoot" (3.4-6.0 %). The window now ends at the
step-down edge read from trajectory_setpoint (event vhold as fallback) for overshoot, vx_peak and settle; the old values are kept as *_old."""
import sys, json, os
import numpy as np


def step_down_edge_s(t_sp, v_sp, t_up_s, fallback_s):
    """Time (s) of the first setpoint sample after t_up_s whose velocity is below half of the step; fallback_s if none."""
    m = (t_sp > t_up_s) & (v_sp < 0.5 * np.nanmax(v_sp))
    return float(t_sp[np.argmax(m)]) if m.any() else float(fallback_s)


def vstep_core(tt, v, t_end_peak, t_end_settle, step=2.0):
    """Rise / overshoot / settle of a velocity step response v(tt), tt = time since the first vx > 0.1. Overshoot and peak over
    tt in [0, t_end_peak]; 5 % settle = last time |v - step| > 5 % step inside (0.3, t_end_settle)."""
    r = lambda fr: float(tt[np.argmax(v >= fr * step)])
    w = (tt >= 0) & (tt <= t_end_peak)
    bad = (np.abs(v - step) > 0.05 * step) & (tt > 0.3) & (tt < t_end_settle)
    return dict(t90_s=r(.9), rise_10_90_s=r(.9) - r(.1), overshoot_pct=float((v[w].max() - step) / step * 100), vx_peak=float(v[w].max()),
                settle_s=float(tt[np.where(bad)[0].max()]) if bad.any() else 0.0)


def _selftest():
    dt = 0.005
    t = np.arange(-0.3, 5.3, dt)  # tt, 5 s step starting at t = -0.25
    up, dn = -0.25, 4.75

    def sim(os_pct):  # underdamped-ish response with a given overshoot, then a down step with a +6 % non-minimum-phase spike at the edge
        v = np.zeros_like(t)
        a = os_pct / 100.0
        tau = 0.25
        for i, x in enumerate(t):
            if x >= up and x < dn:
                e = x - up
                v[i] = 2 * (1 - np.exp(-e / tau) * (1 + e / tau)) + 2 * a * np.exp(-((e - 2.5) / 0.8) ** 2)
            elif x >= dn:
                e = x - dn
                v[i] = 2 + 0.12 * np.sin(np.pi * e / 0.12) if e < 0.12 else 2 * np.exp(-(e - 0.12) / 0.3)
        return v
    m = t >= 0
    for os_true in (0.0, 3.0):
        v = sim(os_true)
        old = vstep_core(t[m], v[m], 5.0, 4.8)
        new = vstep_core(t[m], v[m], dn, dn)
        assert old["overshoot_pct"] > 5.0, old  # old window sees the down-edge spike (~6 %)
        assert abs(new["overshoot_pct"] - os_true) < 0.4, (os_true, new)  # new window: the true step overshoot only
        assert new["overshoot_pct"] < old["overshoot_pct"] - 2.0
    # edge detection from a setpoint stream: 0 -> 2 at 0, 2 -> 0 at 5.0 (sample period 0.03), fallback when no down edge
    ts = np.arange(-1.0, 6.0, 0.03)
    vs = np.where((ts >= 0) & (ts < 5.0), 2.0, 0.0)
    e = step_down_edge_s(ts, vs, 0.0, 99.0)
    assert 5.0 <= e < 5.03, e
    assert step_down_edge_s(ts[ts < 4.0], vs[ts < 4.0], 0.0, 99.0) == 99.0
    print("selftest OK: old window overshoot %.1f %% (spike), fixed window %.1f %% for true %.1f %%; down edge found at %.2f s"
          % (old["overshoot_pct"], new["overshoot_pct"], os_true, e))


if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
    _selftest()
    sys.exit(0)
sys.path.insert(0, "/home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench")
import metrics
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
if sc == "o1_lemniscate":
    t0 = ev["traj"]["t_us"]; t1 = t0 + ev["traj"]["dur_s"] * 1e6
    m = (t_us >= t0) & (t_us < t1)
    pos = np.column_stack([gt[k][m] for k in ("x", "y", "z")])
    ref = metrics.analytic_reference(run["trajectory"], run["trajectory"]["t0_us"], run["hold_pos_ned"], t_us[m])
    d = pos - ref; dh = np.hypot(d[:, 0], d[:, 1])
    res.update(h_rms=float(np.sqrt(np.mean(dh ** 2))), h_max=float(dh.max()), z_rms=float(np.sqrt(np.mean(d[:, 2] ** 2))),
               z_max=float(np.abs(d[:, 2]).max()), tilt_max_deg=tilt_max(t0, t1))
elif sc == "offb_vel_step":
    ts = ev["vstep"]["t_us"]; m = (t_us >= ts - 0.3e6) & (t_us <= ts + 5.0e6)
    vx = gt["vx"]; vz = gt["vz"]
    i0 = np.argmax(vx > 0.1); t00 = t[i0]
    sp = [d for d in u.data_list if d.name == "trajectory_setpoint"][0].data
    t_sp = sp["timestamp"].astype(float) * 1e-6
    t_up = float(t_sp[np.argmax(sp["velocity[0]"] > 0.5 * np.nanmax(sp["velocity[0]"]))])
    t_edge = step_down_edge_s(t_sp, sp["velocity[0]"], t_up, ev["vhold"]["t_us"] * 1e-6)
    t_end = t_edge - t00  # step-down setpoint edge, seconds after t00
    mm = (t >= t00 - 0.3) & (t <= t00 + 5.0); tt = t[mm] - t00; v = vx[mm]
    new = vstep_core(tt, v, t_end, t_end); old = vstep_core(tt, v, 5.0, 4.8)
    res.update(new)
    res.update(step_down_edge_after_t00_s=float(t_end), overshoot_pct_old=old["overshoot_pct"], vx_peak_old=old["vx_peak"], settle_s_old=old["settle_s"],
               vz_up_peak=float(-vz[mm].min()), vz_dip_min=float(-vz[mm].max()), tilt_max_deg=tilt_max(t00 * 1e6, (t00 + 5) * 1e6))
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
