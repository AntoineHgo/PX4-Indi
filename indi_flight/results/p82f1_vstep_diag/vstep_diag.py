#!/usr/bin/env python3
"""Velocity-step stall diagnosis (Q59 owner item 1, S418). No flight, logs only.

usage:
  vstep_diag.py LABEL=LOG.ulg [LABEL=LOG.ulg ...] [--fig out.png] [--grid 0.05] [--json out.json]
  vstep_diag.py --selftest

Per run it builds one time base (t - t0, t0 = first trajectory_setpoint sample with vx_sp > 0.95 of the step) and
prints, on a grid:  vx (truth, estimate), commanded accel a_c (indi_control_status.acceleration_setpoint) and its
feed-forward / feedback split, delivered accel (truth derivative, accelerometer rotated by the estimated attitude),
tilt demand (from a_c, and from the controller attitude setpoint when the log has it) vs achieved tilt, z chain
(altitude, vz, a_c z, delivered a z), collective (mean motor command, thrust_increment), saturation flags.
Then a summary: the stall interval (delivered accel small while a_c is not and vx is below the step), the delivered/
commanded ratio inside it, the tilt gap, and the timing of the altitude dip relative to the stall.

Definitions (all stated, nothing implied):
  feed-forward = trajectory_setpoint.acceleration (NaN counts as 0); feedback = a_c - feed-forward.
  pure_fb_resid = a_c,x - Kv*(vx_sp - vx_est) with Kv given by --kv (default 2.4); small => a_c is the stock velocity P law.
  tilt_x = atan2(thrust direction x, thrust direction up) of the body z axis (positive = thrust towards +x/north).
  tilt demand from a_c = atan2(a_c,x, g + a_c,z(up)): the kinematic tilt that delivers a_c with no drag and no INDI
  increment; the controller attitude setpoint q_d (B logs only) additionally contains t_f - a_f (the increment).
  stall: first contiguous interval (>0.05 s) after the peak delivered accel where a_c,x > 0.3 m/s2 and the delivered
  accel (truth derivative) is below half of a_c,x while vx < 0.97*step. A smooth first-order approach to the step
  never satisfies it (delivered = commanded); the self-test checks both cases.
"""
import argparse
import json
import sys

import numpy as np

G = 9.80665


# ----------------------------------------------------------------------------------------------- numerics
def smooth(y, n):
    """Centred moving average over n samples (odd), edge-padded."""
    n = max(int(n) | 1, 1)
    if n == 1:
        return np.asarray(y, float)
    p = np.pad(np.asarray(y, float), (n // 2, n // 2), mode="edge")
    return np.convolve(p, np.ones(n) / n, mode="valid")


def deriv(t, y, win_s):
    """Central-difference derivative of y(t) on a uniform resample, smoothed over win_s."""
    dt = np.median(np.diff(t))
    ys = smooth(y, round(win_s / dt))
    return np.gradient(ys, t)


def resample(t_src, y_src, t_dst):
    return np.interp(t_dst, t_src, y_src)


def quat_zb(q):
    """Body z axis in the world (NED) frame, columns q = [w x y z]."""
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    return np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], axis=1)


def quat_to_dcm(q):
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    r = np.empty((len(q), 3, 3))
    r[:, 0, 0] = 1 - 2 * (y * y + z * z)
    r[:, 0, 1] = 2 * (x * y - w * z)
    r[:, 0, 2] = 2 * (x * z + w * y)
    r[:, 1, 0] = 2 * (x * y + w * z)
    r[:, 1, 1] = 1 - 2 * (x * x + z * z)
    r[:, 1, 2] = 2 * (y * z - w * x)
    r[:, 2, 0] = 2 * (x * z - w * y)
    r[:, 2, 1] = 2 * (y * z + w * x)
    r[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return r


def tilt_x_deg(zb):
    """Signed tilt of the thrust axis (-z_b) towards +x, degrees."""
    return np.degrees(np.arctan2(-zb[:, 0], zb[:, 2]))


def tilt_total_deg(zb):
    return np.degrees(np.arccos(np.clip(zb[:, 2], -1, 1)))


# ----------------------------------------------------------------------------------------------- analysis (pure)
def analyse(s, step=2.0, stall_acc=0.3):
    """s: dict of equal-length arrays on one time base t (relative to t0). Required: t, vx, vx_est, a_c, a_gt, tilt_dem,
    tilt_ach, z_up, a_cz, a_gtz. Optional (NaN allowed): a_ff, a_sens, tilt_sp, coll. Returns a dict of summary numbers."""
    t = s["t"]
    out = {}
    vx, a_gt, a_c = s["vx"], s["a_gt"], s["a_c"]
    pre = t < -0.05
    ok = (t >= 0.0) & (t <= 2.5)

    # delivered accel peak, then stall interval
    i_pk = int(np.argmax(np.where(ok, a_gt, -np.inf)))
    out["a_gt_peak"] = float(a_gt[i_pk])
    out["t_a_gt_peak"] = float(t[i_pk])
    low = (a_c > stall_acc) & (a_gt < 0.5 * a_c) & (vx < 0.97 * step) & (t > t[i_pk]) & (t < 3.0)
    stall = None
    idx = np.where(low)[0]
    if len(idx):
        i0 = idx[0]
        i1 = i0
        while i1 + 1 < len(t) and low[i1 + 1]:
            i1 += 1
        if t[i1] - t[i0] > 0.05:
            stall = (float(t[i0]), float(t[i1]))
    out["stall"] = stall
    if stall:
        m = (t >= stall[0]) & (t <= stall[1])
        out["stall_vx_mean"] = float(np.mean(vx[m]))
        out["stall_a_c_mean"] = float(np.mean(a_c[m]))
        out["stall_a_gt_mean"] = float(np.mean(a_gt[m]))
        out["stall_tilt_dem_mean"] = float(np.mean(s["tilt_dem"][m]))
        out["stall_tilt_ach_mean"] = float(np.mean(s["tilt_ach"][m]))
        if np.any(np.isfinite(s.get("tilt_sp", np.full_like(t, np.nan))[m])):
            out["stall_tilt_sp_mean"] = float(np.nanmean(s["tilt_sp"][m]))
        out["stall_a_cz_mean"] = float(np.mean(s["a_cz"][m]))
        out["stall_a_gtz_mean"] = float(np.mean(s["a_gtz"][m]))
    # drag identified from steady flight at the step (t 2.5..4.5 s: a ~ 0): a_gt = g tan(tilt) - k vx
    st = (t > 2.5) & (t < 4.5)
    k = float(np.mean(G * np.tan(np.radians(s["tilt_ach"][st])) / s["vx"][st]))
    out["drag_k"] = k
    out["steady_vx"] = float(np.mean(vx[st]))
    out["steady_tilt"] = float(np.mean(s["tilt_ach"][st]))
    tilt_req = np.degrees(np.arctan((a_c + k * vx) / G))  # tilt that would deliver a_c against drag k*vx
    s["tilt_req"] = tilt_req
    if stall:
        out["stall_tilt_req_mean"] = float(np.mean(tilt_req[m]))
        out["stall_tilt_short_deg"] = float(np.mean(tilt_req[m] - s["tilt_ach"][m]))
        out["stall_tilt_short_ms2"] = float(np.mean(G * (np.tan(np.radians(tilt_req[m])) - np.tan(np.radians(s["tilt_ach"][m])))))
    # integrals: speed gained from delivered accel above / below commanded accel over [0,1.5] s
    w = (t >= 0) & (t <= 1.5)
    dtm = float(np.median(np.diff(t)))
    out["int_a_gt"] = float(np.sum(a_gt[w]) * dtm)
    out["int_a_c"] = float(np.sum(a_c[w]) * dtm)
    # altitude chain
    z0 = float(np.mean(s["z_up"][pre])) if pre.any() else float(s["z_up"][0])
    dz = s["z_up"] - z0
    win = (t >= 0) & (t <= 2.5)
    i_min = int(np.argmin(np.where(win, dz, np.inf)))
    i_max = int(np.argmax(np.where(win, dz, -np.inf)))
    out["z_dip_cm"] = float(dz[i_min] * 100)
    out["t_z_min"] = float(t[i_min])
    out["z_up_cm"] = float(dz[i_max] * 100)
    out["t_z_max"] = float(t[i_max])
    vz = deriv(t, s["z_up"], 0.05)
    i_vz = int(np.argmin(np.where(win, vz, np.inf)))
    out["vz_min"] = float(vz[i_vz])
    out["t_vz_min"] = float(t[i_vz])
    # vx samples
    for tt in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2):
        out["vx@%.1f" % tt] = float(np.interp(tt, t, vx))
    # first time vx reaches 0.95/1.0 of the step; peak
    for lev in (0.9, 0.95, 1.0):
        j = np.where(ok & (vx >= lev * step))[0]
        out["t_vx_%d" % round(lev * 100)] = float(t[j[0]]) if len(j) else None
    out["vx_peak"] = float(np.max(vx[ok]))
    # peak tilt
    out["tilt_ach_max"] = float(np.max(s["tilt_ach"][ok]))
    out["tilt_dem_max"] = float(np.max(s["tilt_dem"][ok]))
    if np.any(np.isfinite(s.get("tilt_sp", np.full_like(t, np.nan)))):
        out["tilt_sp_max"] = float(np.nanmax(s["tilt_sp"][ok]))
    return out


def lag_s(t, ref, sig, lo=-0.05, hi=0.4):
    """Delay of sig behind ref (s) by cross-correlation of the zero-mean series over [0,1.5] s."""
    m = (t >= 0) & (t <= 1.5)
    dt = np.median(np.diff(t))
    a = ref[m] - np.mean(ref[m])
    best, bl = -np.inf, 0.0
    for k in range(int(lo / dt), int(hi / dt) + 1):
        b = np.roll(sig, -k)[m] - np.mean(sig[m])
        c = float(np.dot(a, b))
        if c > best:
            best, bl = c, k * dt
    return bl


# ----------------------------------------------------------------------------------------------- loading
def _topic(ulog, name):
    for d in ulog.data_list:
        if d.name == name and d.multi_id == 0:
            return d.data
    return None


def load(path, kv=2.4):
    from pyulog import ULog
    u = ULog(path)
    tp = lambda n: _topic(u, n)
    ts, ic = tp("trajectory_setpoint"), tp("indi_control_status")
    pid = ic is None  # PID stack: no indi_control_status; use the position-controller output + attitude setpoint
    if pid:
        lps, asp = tp("vehicle_local_position_setpoint"), tp("vehicle_attitude_setpoint")
    gt, est = tp("vehicle_local_position_groundtruth"), tp("vehicle_local_position")
    qg, qe = tp("vehicle_attitude_groundtruth"), tp("vehicle_attitude")
    va, am = tp("vehicle_acceleration"), tp("actuator_motors")
    t_ts = ts["timestamp"] * 1e-6
    vsp = ts["velocity[0]"]
    j = np.where(vsp > 0.95 * np.nanmax(vsp))[0]
    step = float(np.nanmax(vsp))
    t0 = float(t_ts[j[0]])
    # uniform grid at 400 Hz over [t0-1, t0+3.5]
    dt = 1 / 400.0
    t = np.arange(t0 - 1.0, t0 + 3.5, dt)
    s = {"t": t - t0, "step": step, "t0_abs": t0}
    rs = lambda ts_, y: resample(ts_, y, t)
    if pid:
        t_ic = lps["timestamp"] * 1e-6
        s["a_c"] = rs(t_ic, lps["acceleration[0]"])
        s["a_cz"] = -rs(t_ic, lps["acceleration[2]"])
        s["thrust_inc"] = np.full_like(t, np.nan)
        s["flag_sat"] = s["flag_unach"] = np.full_like(t, np.nan)
        ic = {}
    else:
        t_ic = ic["timestamp"] * 1e-6
        s["a_c"] = rs(t_ic, ic["acceleration_setpoint[0]"])
        s["a_cz"] = -rs(t_ic, ic["acceleration_setpoint[2]"])  # NED -> up positive
        s["thrust_inc"] = rs(t_ic, ic["thrust_increment"])
        s["flag_sat"] = rs(t_ic, ic["saturated"].astype(float))
        s["flag_unach"] = rs(t_ic, ic["thrust_unachieved"].astype(float))
    # feed-forward from the setpoint stream (zero order hold)
    a_ff = np.nan_to_num(ts["acceleration[0]"], nan=0.0)
    k = np.clip(np.searchsorted(t_ts, t, side="right") - 1, 0, len(t_ts) - 1)
    s["a_ff"] = a_ff[k]
    s["vsp"] = np.where(np.isnan(vsp[k]), 0.0, vsp[k])
    s["z_sp_finite"] = float(np.mean(np.isfinite(ts["position[2]"])))
    s["xy_pos_sp_finite"] = float(np.mean(np.isfinite(ts["position[0]"][(t_ts > t0 - 0.2) & (t_ts < t0 + 4.5)])))
    # truth and estimate
    t_gt = gt["timestamp"] * 1e-6
    s["vx"] = rs(t_gt, gt["vx"])
    s["z_up"] = -rs(t_gt, gt["z"])
    s["a_gt"] = deriv(t, s["vx"], 0.04)
    s["a_gtz"] = deriv(t, -rs(t_gt, gt["vz"]), 0.04)
    t_e = est["timestamp"] * 1e-6
    s["vx_est"] = rs(t_e, est["vx"])
    s["fb_resid"] = s["a_c"] - kv * (s["vsp"] - s["vx_est"])
    # attitude: truth for the achieved tilt, estimate to rotate the accelerometer
    t_qg = qg["timestamp"] * 1e-6
    qgt = np.stack([resample(t_qg, qg["q[%d]" % i], t) for i in range(4)], axis=1)
    qgt /= np.linalg.norm(qgt, axis=1, keepdims=True)
    s["tilt_ach"] = tilt_x_deg(quat_zb(qgt))
    s["tilt_ach_total"] = tilt_total_deg(quat_zb(qgt))
    s["tilt_dem"] = np.degrees(np.arctan2(s["a_c"], G + s["a_cz"]))  # a_cz is up-positive
    if pid:
        ta_ = asp["timestamp"] * 1e-6
        qsp = np.stack([rs(ta_, asp["q_d[%d]" % i]) for i in range(4)], axis=1)
        qsp /= np.linalg.norm(qsp, axis=1, keepdims=True)
        s["tilt_sp"] = tilt_x_deg(quat_zb(qsp))
    elif "attitude_setpoint_q[0]" in ic:
        qsp = np.stack([rs(t_ic, ic["attitude_setpoint_q[%d]" % i]) for i in range(4)], axis=1)
        qsp /= np.linalg.norm(qsp, axis=1, keepdims=True)
        s["tilt_sp"] = tilt_x_deg(quat_zb(qsp))
    else:
        s["tilt_sp"] = np.full_like(t, np.nan)
    t_qe = qe["timestamp"] * 1e-6
    qes = np.stack([resample(t_qe, qe["q[%d]" % i], t) for i in range(4)], axis=1)
    qes /= np.linalg.norm(qes, axis=1, keepdims=True)
    t_va = va["timestamp"] * 1e-6
    f = np.stack([resample(t_va, va["xyz[%d]" % i], t) for i in range(3)], axis=1)
    a_world = np.einsum("nij,nj->ni", quat_to_dcm(qes), f) + np.array([0, 0, G])
    s["a_sens"] = smooth(a_world[:, 0], round(0.04 / dt))
    s["a_sensz"] = -smooth(a_world[:, 2], round(0.04 / dt))
    # collective: mean of the four motor commands
    t_am = am["timestamp"] * 1e-6
    mc = np.mean([resample(t_am, am["control[%d]" % i], t) for i in range(4)], axis=0)
    mx = np.max([resample(t_am, am["control[%d]" % i], t) for i in range(4)], axis=0)
    mn = np.min([resample(t_am, am["control[%d]" % i], t) for i in range(4)], axis=0)
    s["coll"], s["motor_max"], s["motor_min"] = mc, mx, mn
    s["stack"] = "pid" if pid else "indi"
    s["params"] = {k_: round(v, 3) for k_, v in u.initial_parameters.items()
                   if k_ in ("MC_ROLL_P", "MPC_XY_P", "MPC_XY_VEL_P_ACC", "MPC_Z_P", "MPC_Z_VEL_P_ACC", "MC_INDI_ROLL_P", "MC_INDI_PITCH_P", "MC_INDI_XY_P", "MC_INDI_XY_VP", "MC_INDI_Z_P",
                             "MC_INDI_Z_VP", "MC_INDI_K_R", "MC_INDI_TILT_MAX", "MC_INDI_THR_MIN")}
    return s


# ----------------------------------------------------------------------------------------------- output
def report(label, s, grid=0.05):
    t = s["t"]
    r = analyse(s, step=s["step"])
    print("=== %s  t0=%.3f  params %s" % (label, s["t0_abs"], s["params"]))
    print("   xy position setpoint finite in step window: %.2f   z position setpoint finite: %.2f" %
          (s["xy_pos_sp_finite"], s["z_sp_finite"]))
    m = (t > 0.05) & (t < 1.5)
    print("   feed-forward accel x in step window: max|a_ff| %.3f ; pure velocity-P residual a_c - Kv*(vsp-vest): "
          "rms %.3f, max %.3f m/s2" % (np.max(np.abs(s["a_ff"][m])), np.sqrt(np.mean(s["fb_resid"][m] ** 2)),
                                       np.max(np.abs(s["fb_resid"][m]))))
    print("   flags over [0,3] s: saturated max %.0f, thrust_unachieved max %.0f, motor cmd range [%.3f, %.3f]" %
          (np.max(s["flag_sat"][t >= 0]), np.max(s["flag_unach"][t >= 0]),
           np.min(s["motor_min"][(t >= 0) & (t <= 3)]), np.max(s["motor_max"][(t >= 0) & (t <= 3)])))
    print("   delay of delivered accel (truth deriv) behind a_c: %.0f ms ; delay of achieved tilt behind tilt demand: %.0f ms"
          % (lag_s(t, s["a_c"], s["a_gt"]) * 1e3, lag_s(t, s["tilt_dem"], s["tilt_ach"]) * 1e3))
    hdr = "    t     vx   vxest  a_c   a_ff  a_gt  a_sens | tilt_dem tilt_req tilt_sp tilt_ach | a_cz  a_gtz  z_cm | coll  thr_inc"
    print(hdr)
    for x in np.arange(0.0, 1.61, grid):
        i = int(np.argmin(np.abs(t - x)))
        print("%5.2f %6.3f %6.3f %5.2f %5.2f %5.2f %5.2f | %7.2f %7.2f %7.2f %7.2f | %5.2f %5.2f %6.2f | %.4f %7.4f" % (
            x, s["vx"][i], s["vx_est"][i], s["a_c"][i], s["a_ff"][i], s["a_gt"][i], s["a_sens"][i],
            s["tilt_dem"][i], s["tilt_req"][i], s["tilt_sp"][i], s["tilt_ach"][i], s["a_cz"][i], s["a_gtz"][i],
            (s["z_up"][i] - np.mean(s["z_up"][t < -0.05])) * 100, s["coll"][i], s["thrust_inc"][i]))
    print("   summary:", json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
    return r


def figure(runs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(9, 11), sharex=True)
    cols = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#8c564b", "#7f7f7f"]
    for n, (lab, s) in enumerate(runs):
        c = cols[n % len(cols)]
        t = s["t"]
        ax[0].plot(t, s["vx"], color=c, label=lab)
        ax[1].plot(t, s["a_c"], color=c, ls="--", lw=1.0)
        ax[1].plot(t, s["a_gt"], color=c, lw=1.2)
        ax[2].plot(t, s["tilt_req"], color=c, ls="--", lw=1.0)
        ax[2].plot(t, s["tilt_ach"], color=c, lw=1.2)
        ax[3].plot(t, (s["z_up"] - np.mean(s["z_up"][t < -0.05])) * 100, color=c)
    ax[0].axhline(2.0, color="k", lw=0.5)
    ax[0].set_ylabel("vx truth [m/s]")
    ax[0].legend(fontsize=8, ncol=3)
    ax[1].set_ylabel("x accel [m/s2]\ndashed a_c, solid delivered")
    ax[2].set_ylabel("tilt x [deg]\ndashed needed for a_c vs drag, solid truth")
    ax[3].set_ylabel("altitude change [cm]")
    ax[3].set_xlabel("time since step command [s]")
    for a in ax:
        a.set_xlim(-0.1, 2.0)
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


# ----------------------------------------------------------------------------------------------- self-test
def _synthetic(stall=True, dt=1 / 400.0):
    """First-order vx response to a_c = 2.4*(2 - vx) with delivered accel = a_c, plus, if stall, a 0.3 s window
    (0.7..1.0 s) in which only 10 % of a_c is delivered; altitude dips 5 cm centred at 0.8 s."""
    t = np.arange(-1.0, 3.5, dt)
    vx = np.zeros_like(t)
    a_c = np.zeros_like(t)
    a = np.zeros_like(t)
    for i in range(1, len(t)):
        if t[i] >= 0:
            a_c[i] = 2.4 * (2.0 - vx[i - 1])
            a[i] = a_c[i] * (0.1 if (stall and 0.7 <= t[i] < 1.0) else 1.0)
        vx[i] = vx[i - 1] + a[i] * dt
    z = -0.05 * np.exp(-((t - 0.8) / 0.15) ** 2) * (t >= 0)
    tilt = np.degrees(np.arctan2(a, G))
    return {"t": t, "vx": vx, "vx_est": vx, "a_c": a_c, "a_gt": a, "tilt_dem": np.degrees(np.arctan2(a_c, G)),
            "tilt_ach": tilt, "tilt_sp": np.full_like(t, np.nan), "z_up": z, "a_cz": np.zeros_like(t),
            "a_gtz": np.zeros_like(t), "step": 2.0}


def selftest():
    s = _synthetic(stall=True)
    r = analyse(s)
    assert r["stall"] is not None, r
    assert abs(r["stall"][0] - 0.7) < 0.05 and abs(r["stall"][1] - 1.0) < 0.06, r["stall"]
    assert abs(r["stall_a_gt_mean"] / r["stall_a_c_mean"] - 0.1) < 0.03, r
    assert abs(r["z_dip_cm"] + 5.0) < 0.2 and abs(r["t_z_min"] - 0.8) < 0.05, r
    s0 = _synthetic(stall=False)
    r0 = analyse(s0)
    assert r0["stall"] is None, r0["stall"]  # smooth first-order approach: delivered accel falls below the threshold only
    # near the end where vx > 0.97*step, which does not count
    # known-answer drag: plant a = g tan(tilt) - k vx with k = 0.5 -> tilt_ach built from a_gt; stall shortfall is known analytically
    k0 = 0.5
    s2 = dict(s)
    s2["tilt_ach"] = np.degrees(np.arctan((s["a_gt"] + k0 * s["vx"]) / G))
    r2 = analyse(s2)
    assert abs(r2["drag_k"] - k0) < 0.02, r2["drag_k"]
    sm = (s["t"] >= r2["stall"][0]) & (s["t"] <= r2["stall"][1])
    short = np.mean(G * (np.tan(np.radians(np.degrees(np.arctan((s["a_c"] + r2["drag_k"] * s["vx"]) / G)))) - np.tan(np.radians(s2["tilt_ach"])))[sm])
    assert abs(r2["stall_tilt_short_ms2"] - short) < 1e-6 and abs(r2["stall_tilt_short_ms2"] - 0.9 * r["stall_a_c_mean"]) < 0.15, r2
    assert abs(lag_s(s["t"], s["a_c"], np.roll(s["a_c"], 40)) - 0.1) < 0.01  # 40 samples at 400 Hz = 100 ms
    # helpers
    zb = quat_zb(np.array([[np.cos(np.radians(15)), 0.0, np.sin(np.radians(15)), 0.0]]))  # 30 deg nose up (about +y)
    assert abs(tilt_x_deg(zb)[0] + 30.0) < 1e-6 and abs(tilt_total_deg(zb)[0] - 30.0) < 1e-6
    d = deriv(np.arange(0, 1, 0.001), 3 * np.arange(0, 1, 0.001), 0.02)
    assert np.allclose(d[12:-12], 3.0, atol=1e-6)
    print("selftest OK: stall %.2f-%.2f s found, ratio %.2f, no false stall on the smooth response, z dip %.1f cm at %.2f s"
          % (r["stall"][0], r["stall"][1], r["stall_a_gt_mean"] / r["stall_a_c_mean"], r["z_dip_cm"], r["t_z_min"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--fig")
    ap.add_argument("--grid", type=float, default=0.05)
    ap.add_argument("--kv", type=float, default=2.4)
    ap.add_argument("--json")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    runs, res = [], {}
    for r in a.runs:
        lab, p = r.split("=", 1)
        s = load(p, a.kv)
        runs.append((lab, s))
        res[lab] = report(lab, s, a.grid)
    if a.fig:
        figure(runs, a.fig)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
