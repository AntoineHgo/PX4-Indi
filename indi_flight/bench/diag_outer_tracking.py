#!/usr/bin/env python3
"""Outer-loop tracking diagnosis from flown INDI ULogs (analysis only, no flight).

usage: diag_outer_tracking.py --out DIR [--tag TAG] [--run RUN_JSON] LOG.ulg [LOG2.ulg ...]
  scenario o1_lemniscate (run.json has "trajectory"):
    xy  split of the logged acceleration setpoint (indi_control_status.acceleration_setpoint) into the trajectory
        feed-forward (trajectory_setpoint.acceleration, zero-order hold as the module sees it) and the feedback
        (rest), harmonic line analysis, stream latency, linear closed-loop model |T(jw)| against the measured
        path/reference amplitude ratio.
    z   lag of the z acceleration behind its setpoint and stage lags of the collective path.
  scenario offb_vel_step: z excursion at the tilt transient and the stage lags there.
Writes DIR/<tag>_*.png and DIR/<tag>.json (flat files). Truth = vehicle_local_position_groundtruth (as plot_tracking.py).
Signs: NED, z down; "up" quantities are negated where it matters and the text says so.
The pure helpers (zoh, split_ff_fb, lag_xcorr, harmonic_coef, closed_loop_T) are covered by tests/test_diag_outer_tracking.py.
"""
import argparse
import json
import os
import sys

import numpy as np

G0 = 9.80665
SP, MEAS, MEAS2, MEAS3 = "#7a7a7a", "#257de0", "#f47230", "#3a9d5d"
# controller gains flown (initial params of the logs; read back from the log when present)
DEFAULT_GAINS = {"MC_INDI_XY_P": 1.2, "MC_INDI_XY_VP": 2.4, "MC_INDI_Z_P": 1.0, "MC_INDI_Z_VP": 4.0}


# ---------------------------------------------------------------- pure helpers (numpy only)
def zoh(t_src, y_src, t_q):
    """Zero-order hold of (t_src, y_src) at t_q (latest sample at or before t_q; first sample before the first)."""
    i = np.searchsorted(t_src, t_q, side="right") - 1
    return np.asarray(y_src)[np.clip(i, 0, len(t_src) - 1)]


def zp_lowpass(x, fs, fc, order=2):
    """Zero-phase low-pass by FFT with the squared magnitude of an order-n Butterworth (no phase, reflect padding)."""
    x = np.asarray(x, float)
    n = len(x)
    pad = min(n - 1, int(2 * fs / fc))
    xp = np.concatenate((2 * x[0] - x[pad:0:-1], x, 2 * x[-1] - x[-2:-pad - 2:-1])) if pad > 0 else x
    f = np.fft.rfftfreq(len(xp), 1 / fs)
    h = 1.0 / (1.0 + (f / fc) ** (2 * order))
    y = np.fft.irfft(np.fft.rfft(xp) * h, len(xp))
    return y[pad:pad + n] if pad > 0 else y


def split_ff_fb(t_c, a_c, t_sp, a_ff_sp):
    """Feed-forward seen by the module (setpoint stream held until the next sample, NaN -> 0) and the feedback rest."""
    ff = zoh(t_sp, np.nan_to_num(np.asarray(a_ff_sp, float)), t_c)
    return ff, np.asarray(a_c, float) - ff


def lag_xcorr(t, ref, sig, max_lag_s, fs=None):
    """Lag [s] by which sig is later than ref (sig(t) ~ ref(t - lag)); cross-correlation of the mean-removed signals on a
    uniform grid, parabolic peak refinement. Positive = sig lags."""
    t = np.asarray(t, float)
    fs = fs or max(1000.0, 1.0 / np.median(np.diff(t)))  # upsample to >= 1 kHz so that the parabolic refinement is not limited by the sample period
    tu = np.arange(t[0], t[-1], 1.0 / fs)
    a = np.interp(tu, t, ref)
    b = np.interp(tu, t, sig)
    a = a - a.mean()
    b = b - b.mean()
    nl = int(round(max_lag_s * fs))
    lags = np.arange(-nl, nl + 1)
    c = np.empty(len(lags))
    for j, k in enumerate(lags):  # sig shifted back by k samples against ref
        if k >= 0:
            c[j] = np.dot(a[:len(a) - k], b[k:]) / (len(a) - k)  # per-sample: no bias towards zero lag from the shrinking overlap
        else:
            c[j] = np.dot(a[-k:], b[:len(b) + k]) / (len(a) + k)
    j = int(np.argmax(c))
    if 0 < j < len(c) - 1:
        d = c[j - 1] - 2 * c[j] + c[j + 1]
        frac = 0.5 * (c[j - 1] - c[j + 1]) / d if d != 0 else 0.0
    else:
        frac = 0.0
    return float((lags[j] + frac) / fs)


def harmonic_coef(phi, y, ks):
    """Complex amplitudes Z_k of y ~ c0 + sum Re(Z_k exp(j k phi)) by least squares (Z = c - j s for s sin + c cos)."""
    ok = np.isfinite(y)
    cols = [np.ones_like(phi)]
    for k in ks:
        cols += [np.sin(k * phi), np.cos(k * phi)]
    c = np.linalg.lstsq(np.column_stack(cols)[ok], np.asarray(y)[ok], rcond=None)[0]
    return {k: complex(c[2 + 2 * i], -c[1 + 2 * i]) for i, k in enumerate(ks)}


def line_delay_s(ratio, omega):
    """Delay of a line whose complex ratio sig/ref = |r| exp(-j omega tau)."""
    return float(-np.angle(ratio) / omega)


def closed_loop_T(omega, G, kp, kv, Ep=1.0, Ev=1.0):
    """p/p_ref of the outer loop with full velocity and acceleration feed-forward, accel plant a = G a_c, the loop closed on
    the estimates Ep p, Ev v (estimator transfer at that frequency, 1 = truth):
    T = G (s^2 + kv s + kv kp) / (s^2 + G (kv Ev s + kv kp Ep)); G = Ep = Ev = 1 gives T = 1 at every frequency."""
    s = 1j * np.asarray(omega, float)
    return G * (s * s + kv * s + kv * kp) / (s * s + G * (kv * Ev * s + kv * kp * Ep))


def loop_L(omega, G, kp, kv):
    s = 1j * np.asarray(omega, float)
    return G * (kv * s + kv * kp) / (s * s)


def margins(G_fun, kp, kv, w=np.logspace(-1.5, 1.2, 4000)):
    """Gain crossover, phase margin [deg] and delay margin [s] of L = G (kv s + kv kp) / s^2."""
    L = loop_L(w, G_fun(w), kp, kv)
    m = np.abs(L)
    i = np.where((m[:-1] >= 1) & (m[1:] < 1))[0]
    if not len(i):
        return None
    i = i[0]
    wc = w[i]
    pm = 180 + np.degrees(np.angle(L[i]))
    pm = (pm + 180) % 360 - 180
    return {"wc_rad_s": float(wc), "fc_hz": float(wc / 2 / np.pi), "pm_deg": float(pm), "dm_s": float(np.radians(pm) / wc)}


# ---------------------------------------------------------------- log access
def topic(u, name, multi=0):
    for d in u.data_list:
        if d.name == name and d.multi_id == multi:
            return d.data
    raise KeyError(name)


def win(d, t0, t1):
    t = d["timestamp"].astype(np.int64)
    m = (t >= t0) & (t <= t1)
    m &= np.concatenate(([True], np.diff(t) > 0))
    return t[m], {k: v[m] for k, v in d.items()}


def find_run_json(ulg, explicit):
    if explicit:
        return explicit
    for base in (os.path.dirname(os.path.realpath(ulg)), os.path.dirname(os.path.abspath(ulg))):
        p = os.path.join(base, "run.json")
        if os.path.exists(p):
            return p
    raise SystemExit(f"no run.json for {ulg}: pass --run")


def quat_R(q):
    """Rotation matrices body->NED for (N,4) w,x,y,z."""
    w, x, y, z = q.T
    R = np.empty((len(w), 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z)
    R[:, 0, 1] = 2 * (x * y - w * z)
    R[:, 0, 2] = 2 * (x * z + w * y)
    R[:, 1, 0] = 2 * (x * y + w * z)
    R[:, 1, 1] = 1 - 2 * (x * x + z * z)
    R[:, 1, 2] = 2 * (y * z - w * x)
    R[:, 2, 0] = 2 * (x * z - w * y)
    R[:, 2, 1] = 2 * (y * z + w * x)
    R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return R


class Run:
    """Window of one flight: truth, estimate, INDI status and trajectory setpoint on common time axes [s since t_ref]."""

    def __init__(self, ulg, run_json):
        from pyulog import ULog
        self.run = json.load(open(run_json))
        r = self.run
        self.t0_us, self.t1_us = r["t_entry_us"], r["t_end_us"]
        u = ULog(ulg, ["trajectory_setpoint", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth",
                       "indi_control_status", "vehicle_local_position", "vehicle_acceleration", "vehicle_attitude"])
        self.params = u.initial_parameters
        self.gains = {k: float(self.params.get(k, v)) for k, v in DEFAULT_GAINS.items()}
        ref = self.t0_us
        self.ref_us = ref
        ts, self.sp = win(topic(u, "trajectory_setpoint"), self.t0_us, self.t1_us)
        tg, self.gt = win(topic(u, "vehicle_local_position_groundtruth"), self.t0_us, self.t1_us)
        ti, self.st = win(topic(u, "indi_control_status"), self.t0_us, self.t1_us)
        te, self.est = win(topic(u, "vehicle_local_position"), self.t0_us, self.t1_us)
        ta, self.att = win(topic(u, "vehicle_attitude_groundtruth"), self.t0_us, self.t1_us)
        tac, self.acc_meas = win(topic(u, "vehicle_acceleration"), self.t0_us, self.t1_us)
        tqe, self.att_est = win(topic(u, "vehicle_attitude"), self.t0_us, self.t1_us)
        self.tac, self.tqe = (tac - ref) / 1e6, (tqe - ref) / 1e6
        self.ts, self.tg, self.ti, self.te, self.ta = ((x - ref) / 1e6 for x in (ts, tg, ti, te, ta))
        fs = 1 / np.median(np.diff(self.tg))
        self.fs_g = fs
        # uniform grid: the log has a few missing 800 Hz samples and an FFT filter on a warped time axis biases the amplitude (9 % on 0.135 Hz)
        tu = np.arange(self.tg[0], self.tg[-1], 1 / fs)
        self.gt = {k: np.interp(tu, self.tg, v) for k, v in self.gt.items() if k != "timestamp"}
        self.tg = tu
        self.v_t = np.array([self.gt[f"v{a}"] for a in "xyz"])
        self.p_t = np.array([self.gt[a] for a in "xyz"])
        # truth acceleration: d/dt of the 30 Hz zero-phase velocity, 10 Hz zero-phase (as plot_tracking.py)
        self.a_t = np.array([zp_lowpass(np.gradient(zp_lowpass(v, fs, 30), self.tg), fs, 10) for v in self.v_t])
        self.a_c = np.array([self.st[f"acceleration_setpoint[{i}]"] for i in range(3)])
        self.a_ffsp = np.array([self.sp[f"acceleration[{i}]"] for i in range(3)])
        self.v_sp = np.array([self.sp[f"velocity[{i}]"] for i in range(3)])
        self.p_sp = np.array([self.sp[f"position[{i}]"] for i in range(3)])
        R = quat_R(np.array([self.att[f"q[{i}]"] for i in range(4)]).T)
        self.R_t = R  # at self.ta
        self.has_status_fields = {"thrust_measured", "thrust_increment", "motor_command[0]"} <= set(self.st)

    def at_status(self, t, y):
        return np.interp(self.ti, t, y)


# ---------------------------------------------------------------- lemniscate: xy budget
def lemniscate_xy(R, outdir, tag, plt):
    import metrics  # bench/metrics.py: analytic trajectory (verbatim copy of run_scenario)
    traj = R.run["trajectory"]
    t0 = traj["t0_us"]
    w, tr = traj["w"], traj["ramp_s"]
    tcr = 2 * np.pi * traj["laps"] / w - tr
    tstart = (t0 - R.ref_us) / 1e6
    kp, kv = R.gains["MC_INDI_XY_P"], R.gains["MC_INDI_XY_VP"]
    ti = R.ti
    cruise = (ti >= tstart + tr) & (ti <= tstart + tr + tcr)
    tw = ti[cruise]
    phi = np.array([metrics.traj_phase(traj, float(t - tstart)) for t in tw])
    out = {"gains": {k: R.gains[k] for k in ("MC_INDI_XY_P", "MC_INDI_XY_VP")}, "cruise_s": [float(tw[0]), float(tw[-1])],
           "omega_rad_s": float(w), "line_hz": {"x": float(w / 2 / np.pi), "y": float(2 * w / 2 / np.pi)}}
    # stream
    dts = np.diff(R.ts)
    out["stream_period_ms"] = {"median": float(np.median(dts) * 1e3), "p95": float(np.percentile(dts, 95) * 1e3)}
    # latency of the setpoint stream: logged position setpoint against the analytic one at (t_log - lag)
    m_tr = (R.ts >= tstart + tr) & (R.ts <= tstart + tr + tcr) & np.isfinite(R.p_sp[0])
    hold = np.array(R.run["hold_pos_ned"], float)

    def ana(t, comp):
        return hold[comp] + np.array([metrics.traj_pos(traj, metrics.traj_phase(traj, float(x - tstart)))[comp] for x in t])

    lags = np.arange(-0.02, 0.2001, 0.002)
    err = [np.sqrt(np.mean([(ana(R.ts[m_tr] - L, c) - R.p_sp[c][m_tr]) ** 2 for c in (0, 1)])) for L in lags]
    lat = float(lags[int(np.argmin(err))])
    out["stream_latency_s"] = lat  # arrival time of a setpoint minus the instant its analytic value belongs to
    out["stream_latency_note"] = "logged timestamp minus analytic reference time; includes the 30 ms sample-and-hold only as its mean 15 ms if sampled at send"
    # feedforward / feedback split on the status time base
    ff, fb = split_ff_fb(ti, R.a_c.T, R.ts, R.a_ffsp.T)
    ff, fb = ff.T, fb.T
    a_ach = np.array([np.interp(ti, R.tg, R.a_t[i]) for i in range(3)])
    # model of the feedback from the logged estimate and setpoints (zero-order hold, the module's own inputs)
    pe = np.array([zoh(R.te, R.est[k], ti) for k in ("x", "y", "z")])
    ve = np.array([zoh(R.te, R.est[k], ti) for k in ("vx", "vy", "vz")])
    ps = np.array([zoh(R.ts, np.nan_to_num(R.p_sp[i]), ti) for i in range(3)])
    vs = np.array([zoh(R.ts, np.nan_to_num(R.v_sp[i]), ti) for i in range(3)])
    kpv = np.array([R.gains["MC_INDI_XY_P"]] * 2 + [R.gains["MC_INDI_Z_P"]])
    kvv = np.array([R.gains["MC_INDI_XY_VP"]] * 2 + [R.gains["MC_INDI_Z_VP"]])
    fb_vel = kvv[:, None] * (vs - ve)               # velocity error incl. velocity feed-forward
    fb_pos = kvv[:, None] * kpv[:, None] * (ps - pe)  # position error through the position gain
    fb_model = fb_vel + fb_pos
    out["axes"] = {}
    for i, a in enumerate("xy"):
        rms = lambda e: float(np.sqrt(np.mean(np.square(e[cruise]))))
        d = {"rms_a_c": rms(ff[i] + fb[i]), "rms_ff": rms(ff[i]), "rms_fb": rms(fb[i]),
             "fb_over_ff_rms": rms(fb[i]) / rms(ff[i]),
             "peak_a_c": float(np.max(np.abs(ff[i] + fb[i])[cruise])), "peak_ff": float(np.max(np.abs(ff[i])[cruise])),
             "fb_model_resid_rms": rms(fb[i] - fb_model[i]), "fb_model_corr": float(np.corrcoef(fb[i][cruise], fb_model[i][cruise])[0, 1]),
             "rms_fb_from_pos_err": rms(fb_pos[i]), "rms_fb_from_vel_err": rms(fb_vel[i]),
             "a_ach_minus_a_c_rms": rms(a_ach[i] - R.a_c[i]), "a_ach_minus_a_ff_rms": rms(a_ach[i] - ff[i])}
        # lags (positive = signal later than the reference)
        for name, ref, sg in (("a_c_vs_ff", ff[i], R.a_c[i]), ("a_ach_vs_a_c", R.a_c[i], a_ach[i]), ("a_ach_vs_ff", ff[i], a_ach[i])):
            d["lag_s_" + name] = lag_xcorr(ti[cruise], ref[cruise], sg[cruise], 0.6)
        out["axes"][a] = d
    # harmonic lines: the lemniscate has x at k=1 and y at k=2 of phi
    ks = (1, 2, 3, 4)
    coefs = {}
    series = {"a_c": R.a_c, "a_ff": ff, "fb": fb, "a_ach": a_ach}
    pos_t = np.array([np.interp(ti, R.tg, R.p_t[i]) for i in range(3)])
    series["p_truth"], series["p_ref"] = pos_t, ps
    vel_t = np.array([np.interp(ti, R.tg, R.v_t[i]) for i in range(3)])
    series["v_truth"], series["v_est"], series["p_est"] = vel_t, ve, pe
    for nm, s3 in series.items():
        coefs[nm] = {a: harmonic_coef(phi, s3[i][cruise], ks) for i, a in enumerate("xy")}
    model = {}
    for i, a in enumerate("xy"):
        k = 1 if a == "x" else 2
        wk = k * w
        Z = {nm: coefs[nm][a][k] for nm in coefs}
        G_c = Z["a_ach"] / Z["a_c"]
        G_ff = Z["a_ach"] / Z["a_ff"]
        meas_ratio = Z["p_truth"] / Z["p_ref"]
        T_meas_G = closed_loop_T(wk, G_c, kp, kv)
        Ep, Ev = Z["p_est"] / Z["p_truth"], Z["v_est"] / Z["v_truth"]
        T_meas_GE = closed_loop_T(wk, G_c, kp, kv, Ep, Ev)
        # which part of G matters: gain only / delay only, and the sensitivity |S| = |1/(1+L)| that multiplies (G - 1): T - 1 = (G - 1) S
        T_gain_only = closed_loop_T(wk, abs(G_c), kp, kv, Ep, Ev)
        T_delay_only = closed_loop_T(wk, np.exp(1j * np.angle(G_c)), kp, kv, Ep, Ev)
        S_mag = abs(1 / (1 + loop_L(wk, G_c, kp, kv)))
        # model-only: pure delay equal to the measured delay margin (G2.ACCEL xy: DM 0.21 s, PM 30.5-32.8 deg at 0.40 Hz)
        T_dm = closed_loop_T(wk, np.exp(-1j * wk * 0.213), kp, kv)
        model[a] = {"line_hz": float(wk / 2 / np.pi), "ach_amp": float(abs(Z["a_ach"])), "a_c_amp": float(abs(Z["a_c"])),
                    "a_ff_amp": float(abs(Z["a_ff"])), "fb_amp": float(abs(Z["fb"])),
                    "fb_over_ff_complex": [float(np.real(Z["fb"] / Z["a_ff"])), float(np.imag(Z["fb"] / Z["a_ff"]))],
                    "G_ach_over_a_c": {"gain": float(abs(G_c)), "delay_s": line_delay_s(G_c, wk)},
                    "ach_over_ff": {"gain": float(abs(G_ff)), "delay_s": line_delay_s(G_ff, wk)},
                    "path_over_ref_measured": {"gain": float(abs(meas_ratio)), "delay_s": line_delay_s(meas_ratio, wk)},
                    "T_model_with_measured_G": {"gain": float(abs(T_meas_G)), "delay_s": line_delay_s(T_meas_G, wk)},
                    "estimator_p": {"gain": float(abs(Ep)), "delay_s": line_delay_s(Ep, wk)},
                    "estimator_v": {"gain": float(abs(Ev)), "delay_s": line_delay_s(Ev, wk)},
                    "T_model_with_measured_G_and_estimator": {"gain": float(abs(T_meas_GE)), "delay_s": line_delay_s(T_meas_GE, wk)},
                    "T_gain_part_only": float(abs(T_gain_only)), "T_phase_part_only": float(abs(T_delay_only)), "S_mag": float(S_mag),
                    "T_model_delay_0p213": {"gain": float(abs(T_dm)), "delay_s": line_delay_s(T_dm, wk)},
                    "peak_ref_m": float(abs(Z["p_ref"]))}
        # 1 - T is the error left by the feed-forward when it passes the plant: predicted vs measured error amplitude
        model[a]["err_amp_measured_m"] = float(abs(Z["p_truth"] - Z["p_ref"]))
        model[a]["err_amp_model_m"] = float(abs(1 - T_meas_G) * abs(Z["p_ref"]))
        model[a]["err_amp_model_with_estimator_m"] = float(abs(1 - T_meas_GE) * abs(Z["p_ref"]))
    # the controller's own measurement: accelerometer (vehicle_acceleration) rotated with the estimated attitude, + gravity
    qe = np.array([np.interp(ti, R.tqe, R.att_est[f"q[{i}]"]) for i in range(4)]).T
    qe /= np.linalg.norm(qe, axis=1)[:, None]
    fb_ = np.array([np.interp(ti, R.tac, R.acc_meas[f"xyz[{i}]"]) for i in range(3)]).T
    a_meas = (quat_R(qe) @ fb_[:, :, None])[:, :, 0] + np.array([0, 0, G0])
    for i, a in enumerate("xy"):
        k = 1 if a == "x" else 2
        Zm = harmonic_coef(phi, a_meas[:, i][cruise], (k,))[k]
        r_c = Zm / coefs["a_c"][a][k]
        r_t = coefs["a_ach"][a][k] / Zm
        model[a]["accelerometer_over_a_c"] = {"gain": float(abs(r_c)), "delay_s": line_delay_s(r_c, k * w)}
        model[a]["truth_over_accelerometer"] = {"gain": float(abs(r_t)), "delay_s": line_delay_s(r_t, k * w)}
    out["lines"] = model
    # loop margins of the model: unity plant, pure delay DM, and the delay that reproduces PM 31 deg at 0.40 Hz
    wgrid = np.logspace(-1.5, 1.2, 2000)
    out["loop_margins_model"] = {
        "unity_plant": margins(lambda w_: np.ones_like(w_, complex), kp, kv),
        "delay_0p213s": margins(lambda w_: np.exp(-1j * w_ * 0.213), kp, kv)}
    # frequency sweep of |T| for the figure and the number list (delay model)
    out["T_delay_model_sweep"] = {f"{f:.3f}Hz": float(abs(closed_loop_T(2 * np.pi * f, np.exp(-1j * 2 * np.pi * f * 0.213), kp, kv)))
                                  for f in (0.05, 0.1, 0.135, 0.2, 0.27, 0.4, 0.6, 1.0)}
    # tilt reconstructed from the setpoint (thrust direction of a_c - g) against the truth tilt: lag of the attitude path
    n_c = np.array([R.a_c[0], R.a_c[1], R.a_c[2] - G0])
    Rg = R.R_t
    zb = Rg[:, :, 2]  # body z in NED, thrust points along -zb
    tilt_n = lambda v: np.degrees(np.arctan2(np.hypot(v[:, 0], v[:, 1]), -v[:, 2]))
    tilt_c = tilt_n(n_c.T)
    zb_t = zb
    # direction components in the horizontal plane for x and y (signed): thrust direction n = -zb
    nx_t = np.array([np.interp(ti, R.ta, -zb[:, 0]), np.interp(ti, R.ta, -zb[:, 1])])
    nx_c = np.array([n_c[0], n_c[1]]) / np.linalg.norm(n_c.T, axis=1)  # horizontal parts of the unit demand direction
    # a_c = thrust vector part: horizontal acceleration ~ -g * n_h/n_z (NED, n = -zb pointing up-ish); tilt toward +x accel -> n_x positive
    att_lag = {}
    for i, a in enumerate("xy"):
        att_lag[a] = lag_xcorr(ti[cruise], nx_c[i][cruise], nx_t[i][cruise], 0.6)
    out["attitude_path_lag_s"] = {**att_lag, "note": "horizontal thrust direction of the truth attitude vs the direction of a_c - g (model-only reconstruction of q_d: attitude_setpoint_q is not in these logs)"}
    out["tilt_deg"] = {"max_cmd": float(np.max(tilt_c[cruise])), "max_truth": float(np.max(tilt_n(-zb)))}
    out["_series"] = dict(ti=ti, cruise=cruise, ff=ff, fb=fb, a_c=R.a_c, a_ach=a_ach, fb_pos=fb_pos, fb_vel=fb_vel, phi=phi, tw=tw)
    _fig_xy(R, out, outdir, tag, plt, kp, kv)
    return out


def _fig_xy(R, out, outdir, tag, plt, kp, kv):
    S = out["_series"]
    ti = S["ti"]
    fig, axs = plt.subplots(3, 1, figsize=(12, 8.2), constrained_layout=True)
    c = S["cruise"]
    for i, a in enumerate("xy"):
        ax = axs[i]
        ax.plot(ti[c], S["ff"][i][c], color=SP, ls="--", label="feed-forward (trajectory_setpoint.acceleration, held)")
        ax.plot(ti[c], S["fb"][i][c], color=MEAS2, label="feedback (a_c minus feed-forward)")
        ax.plot(ti[c], S["a_c"][i][c], color=MEAS3, lw=1.0, label="a_c (acceleration_setpoint)")
        ax.plot(R.tg[(R.tg >= ti[c][0]) & (R.tg <= ti[c][-1])], R.a_t[i][(R.tg >= ti[c][0]) & (R.tg <= ti[c][-1])], color=MEAS, label="achieved (truth)")
        d = out["axes"][a]
        ax.set_title(f"{a}: rms ff {d['rms_ff']:.2f}, fb {d['rms_fb']:.2f} m/s2; peak a_c {d['peak_a_c']:.2f} vs ff {d['peak_ff']:.2f}; "
                     f"achieved lags a_c by {d['lag_s_a_ach_vs_a_c']*1e3:.0f} ms, ff by {d['lag_s_a_ach_vs_ff']*1e3:.0f} ms", loc="left", fontsize=9)
        ax.set_ylabel(f"a{a} [m/s2]")
        ax.grid(color="#e6e6e6")
        if i == 0:
            ax.legend(loc="upper right", fontsize=7, ncol=2, frameon=False)
    ax = axs[2]
    f = np.logspace(-1.3, 0.3, 300)
    w = 2 * np.pi * f
    ax.semilogx(f, np.abs(closed_loop_T(w, np.exp(-1j * w * 0.213), kp, kv)), color=SP, label="model |T|, G = delay 0.213 s (= measured DM)")
    for a, col in (("x", MEAS), ("y", MEAS2)):
        L = out["lines"][a]
        ax.plot(L["line_hz"], L["path_over_ref_measured"]["gain"], "o", color=col, label=f"{a}: measured path/ref at {L['line_hz']:.3f} Hz")
        ax.plot(L["line_hz"], L["T_model_with_measured_G"]["gain"], "x", color=col, ms=9, label=f"{a}: |T| model with G measured on the log")
    ax.axhline(1, color="#bbbbbb", lw=0.8)
    ax.set_xlabel("frequency [Hz]")
    ax.set_ylabel("|p / p_ref|")
    ax.set_title("closed-loop amplitude ratio with full feed-forward (1 = no overshoot)", loc="left", fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax.grid(color="#e6e6e6", which="both")
    fig.savefig(os.path.join(outdir, f"{tag}_xy_split.png"), dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------- z / collective path
def z_chain(R, outdir, tag, plt, window, phi_fn=None):
    """Stage lags of the z / collective path inside window=(t_a, t_b) [s]. Needs thrust_measured, thrust_increment,
    motor_command/measured in indi_control_status. phi_fn(t) (lemniscate phase) adds line-based delays at the dominant lines."""
    ti = R.ti
    m = (ti >= window[0]) & (ti <= window[1])
    out = {"window_s": [float(window[0]), float(window[1])]}
    az_c = R.a_c[2]
    az_t = np.interp(ti, R.tg, R.a_t[2])
    zb = np.array([np.interp(ti, R.ta, R.R_t[:, i, 2]) for i in range(3)])  # body z in NED (points down when level)
    cos_t = zb[2] / np.linalg.norm(zb, axis=0)  # cos(tilt), truth
    n_c = np.array([R.a_c[0], R.a_c[1], R.a_c[2] - G0])
    cos_d = -n_c[2] / np.linalg.norm(n_c, axis=0)  # cos(tilt) of the demanded thrust direction (reconstructed from a_c)
    out["tilt_deg_max_truth"] = float(np.degrees(np.arccos(cos_t[m].min())))
    out["tilt_deg_max_demand"] = float(np.degrees(np.arccos(cos_d[m].min())))
    lag = lambda ref, sig, mx=0.45: lag_xcorr(ti[m], ref[m], sig[m], mx)
    out["lag_s"] = {"az_truth_vs_a_c_z": lag(az_c, az_t)}
    out["rms"] = {"a_c_z": float(np.sqrt(np.mean((az_c - az_c[m].mean())[m] ** 2))), "az_truth": float(np.sqrt(np.mean((az_t - az_t[m].mean())[m] ** 2)))}
    if R.has_status_fields:
        st = R.st
        c_cmd = st["thrust_measured"] + st["thrust_increment"]  # collective command (measured + increment), normalised
        u_cmd = np.mean([st[f"motor_command[{i}]"] for i in range(4)], axis=0)
        u_mea = np.mean([st[f"motor_measured[{i}]"] for i in range(4)], axis=0)
        thr = st["thrust_measured"]
        # vertical force per normalised thrust from the module's own hover thrust: g / MC_INDI_THR_HOV (the mean of the product is removed by the lag estimator)
        kap = G0 / float(R.params.get("MC_INDI_THR_HOV", 0.137))
        pred_up = kap * thr * cos_t
        out["force_model"] = {"kappa_m_s2_per_norm": float(kap),
                              "resid_rms_m_s2_after_mean": float(np.sqrt(np.mean(((pred_up - pred_up[m].mean()) - (-az_t + az_t[m].mean()))[m] ** 2))),
                              "az_truth_rms_m_s2": float(np.std(az_t[m]))}
        out["lag_s"].update({
            # stage 2: collective command to the measured mean rotor thrust (ACT_TC and ESC feedback delay)
            "motor_cmd_to_motor_measured": lag(u_cmd, u_mea),
            "collective_cmd_to_collective_measured": lag(c_cmd, thr),
            # stage 3: measured rotor thrust projected on the truth vertical to the truth vertical acceleration
            "vertical_thrust_meas_to_az_truth": lag(pred_up, -az_t),
            # tilt: truth vertical projection vs demanded one
            "cos_tilt_truth_vs_demand": lag(cos_d, cos_t),
        })
        # vertical force that the lag of the truth tilt behind the demanded tilt takes from (adds to) the collective:
        # command is c(cos_d)-based, delivered force c * cos_t
        surplus = kap * c_cmd * (cos_t - cos_d)
        out["vertical_force_error_from_tilt_lag"] = {
            "rms_m_s2": float(np.sqrt(np.mean(surplus[m] ** 2))), "peak_m_s2": float(np.max(np.abs(surplus[m]))),
            "note": "kappa * collective_cmd * (cos tilt truth - cos tilt demanded); demanded tilt is reconstructed from a_c (model-only, q_d not logged)"}
        out["_c_cmd"], out["_u_mea"], out["_u_cmd"], out["_surplus"], out["_pred_up"] = c_cmd, u_mea, u_cmd, surplus, pred_up
    if phi_fn is not None and R.has_status_fields:
        phi = phi_fn(ti[m])
        wk0 = phi_fn.w
        # stage table at the dominant z line (k=4 of the path phase, 0.54 Hz): every signal as vertical acceleration up [m/s2]
        stages = {"s0_a_c_z_up": G0 - az_c,
                  "s1_collective_cmd_at_demanded_tilt": kap * c_cmd * cos_d,
                  "s2_collective_cmd_at_truth_tilt": kap * c_cmd * cos_t,
                  "s3_measured_thrust_at_truth_tilt": kap * thr * cos_t,
                  "s4_az_truth_up": G0 - az_t}
        out["stage_table_k4"] = {}
        for k in (2, 4, 6):
            Z = {nm: harmonic_coef(phi, sg[m], (2, 4, 6))[k] for nm, sg in stages.items()}
            out["stage_table_k4" if k == 4 else f"stage_table_k{k}"] = {
                nm: {"amp_m_s2": float(abs(z)), "gain_vs_s0": float(abs(z / Z["s0_a_c_z_up"])),
                     "delay_vs_s0_s": line_delay_s(z / Z["s0_a_c_z_up"], k * wk0), "hz": float(k * wk0 / 2 / np.pi)} for nm, z in Z.items()}
    out["_ser"] = dict(az_c=az_c, az_t=az_t, cos_t=cos_t, cos_d=cos_d, m=m)
    return out


def _fig_z(R, zc, outdir, tag, plt, title, extra=None):
    S = zc["_ser"]
    ti, m = R.ti, S["m"]
    fig, axs = plt.subplots(4, 1, figsize=(12, 9), sharex=True, constrained_layout=True)
    axs[0].plot(ti[m], -S["az_c"][m], "--", color=SP, label="a_c,z (up positive)")
    axs[0].plot(ti[m], -S["az_t"][m], color=MEAS, label="achieved z acceleration, truth (up positive)")
    axs[0].set_ylabel("m/s2")
    axs[0].legend(fontsize=7, frameon=False, loc="upper right")
    axs[0].set_title(f"{title}; truth lags a_c,z by {zc['lag_s']['az_truth_vs_a_c_z']*1e3:.0f} ms", loc="left", fontsize=9)
    tilt_t = np.degrees(np.arccos(np.clip(S["cos_t"], -1, 1)))
    tilt_d = np.degrees(np.arccos(np.clip(S["cos_d"], -1, 1)))
    axs[1].plot(ti[m], tilt_d[m], "--", color=SP, label="tilt demanded (from a_c)")
    axs[1].plot(ti[m], tilt_t[m], color=MEAS, label="tilt truth")
    axs[1].set_ylabel("tilt [deg]")
    axs[1].legend(fontsize=7, frameon=False, loc="upper right")
    if "_c_cmd" in zc:
        axs[2].plot(ti[m], zc["_c_cmd"][m], "--", color=SP, label="collective command (measured + increment)")
        axs[2].plot(ti[m], R.st["thrust_measured"][m], color=MEAS, label="collective, measured (rpm)")
        axs[2].set_ylabel("normalised")
        axs[2].legend(fontsize=7, frameon=False, loc="upper right")
        lg = zc["lag_s"]
        axs[2].set_title("stage lags: collective cmd -> measured {:.0f} ms | motor cmd -> measured {:.0f} ms | measured vertical thrust -> az {:.0f} ms | cos(tilt) truth behind demand {:.0f} ms".format(
            lg["collective_cmd_to_collective_measured"] * 1e3, lg["motor_cmd_to_motor_measured"] * 1e3,
            lg["vertical_thrust_meas_to_az_truth"] * 1e3, lg["cos_tilt_truth_vs_demand"] * 1e3), loc="left", fontsize=9)
    tg = R.tg
    mg = (tg >= ti[m][0]) & (tg <= ti[m][-1])
    if "_surplus" in zc:
        axs[0].plot(ti[m], zc["_surplus"][m], color=MEAS3, lw=1.0, label="vertical force error from tilt lag (model)")
        axs[0].legend(fontsize=7, frameon=False, loc="upper right")
    axs[3].plot(tg[mg], -(R.p_t[2][mg] - R.p_t[2][mg][0]) * 100, color=MEAS2, label="altitude change, truth [cm] (up positive)")
    axs[3].plot(tg[mg], -R.v_t[2][mg] * 100, color=MEAS3, label="vertical speed, truth [cm/s] (up positive)")
    axs[3].legend(fontsize=7, frameon=False, loc="upper right")
    axs[3].set_xlabel("time since INDI entry [s]")
    if extra:
        for a_ in axs:
            for t_ in extra:
                a_.axvline(t_, color="#cccccc", lw=0.8)
    for a_ in axs:
        a_.grid(color="#e6e6e6")
    fig.savefig(os.path.join(outdir, f"{tag}_z_chain.png"), dpi=120)
    plt.close(fig)


def vel_step(R, outdir, tag, plt):
    ev = {e["name"]: e for e in R.run["events"]}
    ton = (ev["vstep"]["t_us"] - R.ref_us) / 1e6
    ti = R.ti
    win_ = (ton - 1.0, ton + 3.0)
    zc = z_chain(R, outdir, tag, plt, win_)
    pre = (R.tg >= ton - 1.0) & (R.tg < ton)
    z_up = -R.p_t[2]
    base = float(np.mean(z_up[pre]))
    mg = (R.tg >= ton) & (R.tg <= ton + 3.0)
    i_pk = int(np.argmax(z_up[mg]))
    out = {"t_step_s": ton, "z_excursion_up_cm": float((z_up[mg].max() - base) * 100), "t_excursion_peak_s": float(R.tg[mg][i_pk] - ton),
           "z_min_after_peak_cm": float((z_up[mg][i_pk:].min() - base) * 100),
           "vz_up_peak_m_s": float(-R.v_t[2][mg].min()), "vz_up_min_m_s": float(-R.v_t[2][mg].max()),
           "vx_peak_m_s": float(R.v_t[0][mg].max()),
           "note": "NED z is down: the excursion is measured upward"}
    out["z_chain"] = {k: v for k, v in zc.items() if not k.startswith("_")}
    # time of the tilt rise vs the time of the vertical-speed excursion
    tilt = np.degrees(np.arccos(np.clip(zc["_ser"]["cos_t"], -1, 1)))
    m = zc["_ser"]["m"]
    i10 = np.argmax(tilt[m] > 0.5 * tilt[m].max())
    out["t_tilt_half_max_s"] = float(ti[m][i10] - ton)
    out["tilt_max_deg"] = float(tilt[m].max())
    # estimate-vs-truth: what the controller sees as vz (the z loop acts on the estimate)
    ve = np.interp(R.tg, R.te, R.est["vz"])
    out["vz_est_up_peak_m_s"] = float(-ve[mg].min())
    out["vz_est_lag_behind_truth_s"] = lag_xcorr(R.tg[mg], R.v_t[2][mg], ve[mg], 0.3)
    _fig_z(R, zc, outdir, tag, plt, f"velocity step: tilt transient and z (step at {ton:.2f} s, altitude excursion {out['z_excursion_up_cm']:.1f} cm up)", extra=[ton])
    return out


def lemniscate_z(R, outdir, tag, plt):
    traj = R.run["trajectory"]
    tstart = (traj["t0_us"] - R.ref_us) / 1e6
    tr = traj["ramp_s"]
    tcr = 2 * np.pi * traj["laps"] / traj["w"] - tr
    import metrics

    def phi_fn(t):
        return np.array([metrics.traj_phase(traj, float(x - tstart)) for x in t])
    phi_fn.w = traj["w"]
    zc = z_chain(R, outdir, tag, plt, (tstart + tr, tstart + tr + tcr), phi_fn)
    out = {k: v for k, v in zc.items() if not k.startswith("_")}
    mg = (R.tg >= tstart) & (R.tg <= tstart + 2 * tr + tcr)
    out["z_dev_rms_cm"] = float(np.std(R.p_t[2][mg]) * 100)
    out["vz_peak_m_s"] = float(np.max(np.abs(R.v_t[2][mg])))
    out["z_kv_gain"] = R.gains["MC_INDI_Z_VP"]
    _fig_z(R, zc, outdir, tag, plt, "lemniscate, z and collective path (cruise)")
    return out


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ulg", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default=None, help="file prefix (default: ulg stem + scenario)")
    ap.add_argument("--run", default=None, help="run.json (default: next to the log, symlinks resolved)")
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.3})
    os.makedirs(a.out, exist_ok=True)
    for ulg in a.ulg:
        R = Run(ulg, find_run_json(ulg, a.run if len(a.ulg) == 1 else None))
        scen = R.run.get("scenario", "run")
        tag = a.tag if (a.tag and len(a.ulg) == 1) else f"{os.path.splitext(os.path.basename(ulg))[0]}"
        res = {"log": os.path.abspath(ulg), "scenario": scen, "seed": R.run.get("seed"), "gains": R.gains,
               "params": {k: float(R.params[k]) for k in sorted(R.params) if k.startswith("MC_INDI_") and k in R.params}}
        if "trajectory" in R.run and R.run["trajectory"].get("shape") == "lemniscate":
            res["xy"] = lemniscate_xy(R, a.out, tag, plt)
            res["z"] = lemniscate_z(R, a.out, tag, plt)
        elif scen == "offb_vel_step":
            res["step"] = vel_step(R, a.out, tag, plt)
        else:
            print("skip: scenario", scen)
            continue
        with open(os.path.join(a.out, f"{tag}.json"), "w") as f:
            json.dump(strip(res), f, indent=1)
        print("wrote", os.path.join(a.out, f"{tag}.json"))


if __name__ == "__main__":
    main()
