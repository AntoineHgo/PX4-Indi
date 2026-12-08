#!/usr/bin/env python3
"""INDI tracking plots in nominal conditions (no wind, no failure).

outer  ULOG RUN_JSON OUT.png TITLE   position / velocity / acceleration tracking (trajectory_setpoint and
                                     indi_control_status.acceleration_setpoint vs simulator ground truth)
inner  ULOG RUN_JSON OUT.png TITLE   attitude / rate / angular-acceleration tracking; needs the diagnostic
                                     indi_control_status fields (attitude_setpoint_q, rate_setpoint, ...)
Window: run.json t_entry_us .. t_end_us (INDI active). Truth: vehicle_local_position_groundtruth,
vehicle_attitude_groundtruth, vehicle_angular_velocity_groundtruth.
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pyulog import ULog

SP = "#7a7a7a"   # reference: neutral gray, dashed
MEAS = "#257de0"  # measured: categorical slot 1
MEAS2 = "#f47230"  # second measured quantity: slot 2
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "lines.linewidth": 1.4})


def topic(u, name):
    for d in u.data_list:
        if d.name == name:
            return d.data
    raise KeyError(name)


def win(d, t0, t1, tz):
    t = d["timestamp"].astype(np.int64)  # uint64 minus a later reference would wrap
    m = (t >= t0) & (t <= t1)
    m &= np.concatenate(([True], np.diff(t) > 0))  # drop repeated stamps (np.gradient divides by dt)
    return (t[m] - int(tz)) / 1e6, {k: v[m] for k, v in d.items()}


def lpf(x, fs, fc):
    """Zero-phase low-pass: first-order IIR run forward then backward, twice (numpy only)."""
    k = 1 - np.exp(-2 * np.pi * fc / fs)
    y = np.asarray(x, float)
    for _ in range(2):
        for rev in (False, True):
            z = y[::-1] if rev else y
            o = np.empty_like(z)
            acc = z[0]
            for n, v in enumerate(z):
                acc += k * (v - acc)
                o[n] = acc
            y = o[::-1] if rev else o
    return y


def euler(q):  # q = w,x,y,z arrays -> roll, pitch, yaw [rad]
    w, x, y, z = q
    roll = np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    pitch = np.arcsin(np.clip(2 * (w * y - z * x), -1, 1))
    yaw = np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    return roll, pitch, yaw


def rms(e):
    return float(np.sqrt(np.nanmean(np.square(e))))


def legend_once(ax, **kw):
    ax.legend(loc="upper right", frameon=False, fontsize=8, ncol=2, **kw)


def outer(ulog, run, out, title):
    r = json.load(open(run))
    t0, t1 = r["t_entry_us"], r["t_end_us"]
    u = ULog(ulog, ["trajectory_setpoint", "vehicle_local_position_groundtruth", "indi_control_status"])
    ts, sp = win(topic(u, "trajectory_setpoint"), t0, t1, t0)
    tg, gt = win(topic(u, "vehicle_local_position_groundtruth"), t0, t1, t0)
    ti, st = win(topic(u, "indi_control_status"), t0, t1, t0)
    fs = 1 / np.median(np.diff(tg))
    acc = [lpf(np.gradient(lpf(gt[f"v{a}"], fs, 30), tg), fs, 10) for a in "xyz"]

    pos_sp = np.array([sp[f"position[{i}]"] for i in range(3)])
    has_pos = np.isfinite(pos_sp[0]).mean() > 0.5
    fig = plt.figure(figsize=(12, 8.6), constrained_layout=True)
    gs = fig.add_gridspec(3, 3 if has_pos else 2, width_ratios=[1, 1, 0.9] if has_pos else [1, 1])
    lines = []
    for i, a in enumerate("xyz"):
        ax = fig.add_subplot(gs[i, 0])
        if np.isfinite(pos_sp[i]).any():
            ax.plot(ts, pos_sp[i], "--", color=SP, label="setpoint")
        g = np.interp(ts, tg, gt[a])
        ax.plot(tg, gt[a], color=MEAS, label="truth")
        e = rms(g - pos_sp[i]) if np.isfinite(pos_sp[i]).any() else np.nan
        ax.set_ylabel(f"{a} [m] (NED)")
        ax.set_title(f"position {a}" + (f"  -  RMS err {e:.3f} m" if np.isfinite(e) else ""), loc="left", fontsize=9)
        if i == 0:
            legend_once(ax)
        ax = fig.add_subplot(gs[i, 1])
        vs = sp[f"velocity[{i}]"]
        if np.isfinite(vs).any():
            ax.plot(ts, vs, "--", color=SP, label="vel. setpoint")
        ax.plot(tg, gt[f"v{a}"], color=MEAS, label="vel. truth")
        ax.set_ylabel(f"v{a} [m/s]")
        ax.set_title(f"velocity {a}", loc="left", fontsize=9)
        if i == 0:
            legend_once(ax)
        lines.append((ts, vs))
    if has_pos:
        ax = fig.add_subplot(gs[0:2, 2])
        ax.plot(pos_sp[1], pos_sp[0], "--", color=SP, label="setpoint")
        ax.plot(gt["y"], gt["x"], color=MEAS, label="truth")
        ax.set_aspect("equal")
        ax.set_xlabel("y east [m]")
        ax.set_ylabel("x north [m]")
        ax.set_title("horizontal path", loc="left", fontsize=9)
        legend_once(ax)
        ax = fig.add_subplot(gs[2, 2])
        gx, gy, gz = (np.interp(ts, tg, gt[a]) for a in "xyz")
        eh = np.hypot(gx - pos_sp[0], gy - pos_sp[1])
        ax.plot(ts, eh, color=MEAS, label=f"horizontal (RMS {rms(eh):.3f} m)")
        ax.plot(ts, np.abs(gz - pos_sp[2]), color=MEAS2, label=f"|vertical| (RMS {rms(gz - pos_sp[2]):.3f} m)")
        ax.set_ylabel("error [m]")
        ax.set_title("position error", loc="left", fontsize=9)
        ax.legend(loc="upper right", frameon=False, fontsize=8)
    for ax in fig.axes:
        if ax.get_xlabel() == "":
            ax.set_xlabel("time since INDI entry [s]")
    fig.suptitle(title, fontsize=11, x=0.01, ha="left")
    fig.savefig(out, dpi=130)

    # acceleration loop (outer-loop output vs achieved) on its own figure
    fig, axs = plt.subplots(3, 1, figsize=(12, 6.4), sharex=True, constrained_layout=True)
    for i, a in enumerate("xyz"):
        ax = axs[i]
        asp = st[f"acceleration_setpoint[{i}]"]
        ax.plot(ti, asp, "--", color=SP, label="acceleration setpoint (INDI outer loop)")
        ax.plot(tg, acc[i], color=MEAS, label="achieved (truth, d/dt v, 10 Hz zero-phase)")
        e = rms(np.interp(ti, tg, acc[i]) - asp)
        ax.set_ylabel(f"a{a} [m/s²]")
        ax.set_title(f"acceleration {a}  -  RMS err {e:.2f} m/s²", loc="left", fontsize=9)
        if i == 0:
            legend_once(ax)
    axs[-1].set_xlabel("time since INDI entry [s]")
    fig.suptitle(title + " - acceleration setpoint tracking", fontsize=11, x=0.01, ha="left")
    fig.savefig(out.replace(".png", "_accel.png"), dpi=130)


def inner(ulog, run, out, title, zoom=None):
    r = json.load(open(run))
    if isinstance(r, list):  # step driver steps.json: one dict per step
        r = r[0]
    if "t_entry_us" in r:
        t0, t1 = r["t_entry_us"], r["t_end_us"]
    else:  # step: 1 s before the step to 2 s after release, time axis 0 = step onset
        t0, t1 = r["t_on_us"] - 1_000_000, r["t_release_us"] + 2_000_000
    u = ULog(ulog, ["indi_control_status", "vehicle_attitude_groundtruth", "vehicle_angular_velocity_groundtruth"])
    tz = r.get("t_on_us", t0)
    ti, st = win(topic(u, "indi_control_status"), t0, t1, tz)
    ta, att = win(topic(u, "vehicle_attitude_groundtruth"), t0, t1, tz)
    tw, w = win(topic(u, "vehicle_angular_velocity_groundtruth"), t0, t1, tz)
    m = np.isfinite(st["attitude_setpoint_q[0]"]) & (np.abs(st["attitude_setpoint_q[0]"]) > 0.1)
    ti = ti[m]
    st = {k: v[m] for k, v in st.items()}
    e_sp = np.degrees(euler([st[f"attitude_setpoint_q[{i}]"] for i in range(4)]))
    e_m = np.degrees(euler([att[f"q[{i}]"] for i in range(4)]))
    e_sp[2] = np.degrees(np.unwrap(np.radians(e_sp[2])))
    e_m[2] = np.degrees(np.unwrap(np.radians(e_m[2])))
    fs = 1 / np.median(np.diff(tw))
    wdot = [np.gradient(lpf(w[f"xyz[{i}]"], fs, 40), tw) for i in range(3)]
    if zoom:
        sel = lambda t: (t >= zoom[0]) & (t <= zoom[1])
    else:
        sel = lambda t: np.ones_like(t, bool)
    names = ["roll", "pitch", "yaw"]
    fig, axs = plt.subplots(3, 3, figsize=(13, 8.2), sharex=True, constrained_layout=True)
    for i in range(3):
        ax = axs[0, i]
        a, b = sel(ti), sel(ta)
        ax.plot(ti[a], e_sp[i][a], "--", color=SP, label="q_d (setpoint)")
        ax.plot(ta[b], e_m[i][b], color=MEAS, label="truth")
        err = np.interp(ti, ta, e_m[i]) - e_sp[i]
        ax.set_title(f"{names[i]} angle  -  RMS err {rms(err[a]):.2f}°", loc="left", fontsize=9)
        ax.set_ylabel("[deg]")
        ax = axs[1, i]
        b = sel(tw)
        ax.plot(ti[a], np.degrees(st[f"rate_setpoint[{i}]"][a]), "--", color=SP, label="rate setpoint")
        ax.plot(tw[b], np.degrees(w[f"xyz[{i}]"][b]), color=MEAS, label="truth")
        err = np.interp(ti, tw, w[f"xyz[{i}]"]) - st[f"rate_setpoint[{i}]"]
        ax.set_title(f"{names[i]} rate  -  RMS err {np.degrees(rms(err[a])):.2f}°/s", loc="left", fontsize=9)
        ax.set_ylabel("[deg/s]")
        ax = axs[2, i]
        ax.plot(tw[b], wdot[i][b], color=MEAS, alpha=0.8, label="truth d/dt ω (40 Hz)")
        ax.plot(ti[a], st[f"angular_accel_filtered[{i}]"][a], color=MEAS2, label="INDI filtered ω̇")
        ax.set_title(f"{names[i]} angular acceleration", loc="left", fontsize=9)
        ax.set_ylabel("[rad/s²]")
        ax.set_xlabel("time since step onset [s]" if "t_on_us" in r else "time since INDI entry [s]")
    for row in range(3):
        legend_once(axs[row, 0])
    fig.suptitle(title, fontsize=11, x=0.01, ha="left")
    fig.savefig(out, dpi=130)


if __name__ == "__main__":
    kind, ulog, run, out, title = sys.argv[1:6]
    zoom = tuple(map(float, sys.argv[6].split(","))) if len(sys.argv) > 6 else None
    (outer if kind == "outer" else lambda *a: inner(*a, zoom=zoom))(ulog, run, out, title)
