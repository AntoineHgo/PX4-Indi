#!/usr/bin/env python3
"""Self-test of bench/g2_rate_cell.py and the torque_multisine profile of bench/disturbance.py (S312).
Run: python3 indi_flight/bench/tests/test_g2_rate_cell.py [test_name ...]
Synthetic closed loop with a KNOWN loop (Euler, 800 Hz): motor lag w' = (c - w)/tau, plant y' = K T, c_k = -y_{k-m} (+ measurement noise),
d enters AFTER the motor lag as in gz (T = w + d, S315 default, lag_after=True), so the break signal is u = w = torque_measured and
L(z) = z^-m Ts K (Ts/tau) / ((z - 1)(z - 1 + Ts/tau)), u = -L (u + d). lag_after=False is the v1 plant (d before the lag, u_in = c + d, break signal
= the setpoint c). d is the REAL injector profile (disturbance.make_torque_multisine, body FLU torque in N m, WHOLE-BODY inertia) rotated to the gz
world frame with a yawed, slightly moving attitude exactly as the injector does, written as disturbance.csv rows. The log carries esc_status
(800 Hz rpm such that B u(rpm) = w, CA_ROTOR geometry of the quad5in), actuator_motors (B u = c) and indi_control_status at 100 Hz; the scorer recovers L
through csv -> NED -> body FRD -> /(I G1) -> LS phasors -> -G/(1+G)."""
import json
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import disturbance as D  # noqa: E402
import g2_key2_outer_s164 as K  # noqa: E402
import g2_rate_cell as G  # noqa: E402
import margins_est as ME  # noqa: E402

TS = 1.0 / 800.0
INERTIA = (1.4e-3, 1.5e-3, 2.7e-3)                  # WHOLE BODY (reference airframe)
BASE_INERTIA = (1.022e-3, 1.122e-3, 1.944e-3)       # base_link only: what B1 used by mistake
WMAX = 2700.0
U0 = 0.3
CA = {"CA_ROTOR_COUNT": 4, "MC_INDI_W_MAX": WMAX}
for _i, (_px, _py, _km) in enumerate(((1, 1, 1), (-1, -1, 1), (1, -1, -1), (-1, 1, -1))):   # as the quad5in log (CA_ROTOR0..3)
    CA.update({f"CA_ROTOR{_i}_PX": 0.0795 * _px, f"CA_ROTOR{_i}_PY": 0.0795 * _py, f"CA_ROTOR{_i}_PZ": 0.0, f"CA_ROTOR{_i}_AX": 0.0,
               f"CA_ROTOR{_i}_AY": 0.0, f"CA_ROTOR{_i}_AZ": -1.0, f"CA_ROTOR{_i}_CT": 6.5, f"CA_ROTOR{_i}_KM": 0.01267 * _km})
B_LOG = np.array([[-1, 1, 1, -1], [1, -1, 1, -1], [0.7071067812, 0.7071067812, -0.7071067812, -0.7071067812]]) * 0.35355339
B_LOG[2] = [0.25, 0.25, -0.25, -0.25]                  # fit of the real P6 log: torque_measured = B motor_measured (resid 1.5e-8)
REAL_LOG = os.path.join(HERE, "..", "..", "results", "p6_g5_5_s311", "indi_o1_lemniscate_s1", "flight.ulg")
G1 = {"roll": 1757.0, "pitch": 1640.0, "yaw": 205.0}
T0 = 50.5
TP, NP = 10.0, 3


class AF:
    inertia = BASE_INERTIA            # what the injector sees as base_link
    inertia_total = INERTIA           # whole body: the profile is sized with this


def euler_to_rot(yaw, pitch, roll):
    """FRD -> NED rotation, ZYX."""
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def rot_to_quat(R):
    w = np.sqrt(max(1 + R[0, 0] + R[1, 1] + R[2, 2], 0)) / 2
    return np.array([w, (R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w)])


P_ENU_NED = np.array([[0.0, 1, 0], [1, 0, 0], [0, 0, -1]])     # v_enu = P v_ned (its own inverse)
Q_FRD_FLU = np.diag([1.0, -1, -1])                              # FRD <-> FLU


def attitude(t, yaw0=np.radians(70.0)):
    """slowly moving attitude: yaw drifting, small roll / pitch wobble (the injector must rotate with the CURRENT one)."""
    return yaw0 + 0.02 * np.sin(0.3 * t), 0.04 * np.sin(0.5 * t + 1.0), 0.05 * np.sin(0.7 * t)


def make_world_torque(axis, t, amp=0.003, tilt=True, fmax=60.0):
    """-> (tau_enu [N,3] as the injector would apply them, tau_frd_axis [N] body torque N m, R_ned_frd list)."""
    fn, _, info = D.make_torque_multisine(axis, TP, NP, amp, fmax=fmax)
    i = G.AXES[axis]
    tau_w, tau_b = np.zeros((len(t), 3)), np.zeros(len(t))
    for k, tk in enumerate(t):
        tl = tk - T0
        if 0 <= tl < NP * TP:
            flu = np.array(fn(tl, AF)[3:6])
            yaw, pitch, roll = attitude(tk) if tilt else (np.radians(70.0), 0.0, 0.0)
            R_enu_flu = P_ENU_NED @ euler_to_rot(yaw, pitch, roll) @ Q_FRD_FLU
            q_gz = rot_to_quat(R_enu_flu)                                    # what the gz pose reports
            tau_w[k] = D.rotate_body_to_world(tuple(q_gz), tuple(flu))
            tau_b[k] = (Q_FRD_FLU @ flu)[i]                                   # FRD axis component
    return tau_w, tau_b, info


def csv_rows(t, tau_w):
    nz = np.flatnonzero(np.abs(tau_w).max(1) > 0)
    sl = slice(max(nz[0] - 5, 0), nz[-1] + 400)
    return t[sl], tau_w[sl]


def true_L(f, K_, tau, m):
    z = np.exp(2j * np.pi * np.asarray(f) * TS)
    return z ** (-m) * TS * K_ * (TS / tau) / ((z - 1) * (z - 1 + TS / tau))


def flight(axis="roll", K_=17.4, tau=0.03, m=5, noise=2e-4, seed=1, amp=0.003, c_rate_div=8, status_gap=None, nav_leave=None,
           tilt=True, extra_axis=None, lag_after=True, fmax_inj=60.0, end_extra=4.0):
    """-> dd (ulog dict), params, (t_csv, tau_w csv), truth dict."""
    rng = np.random.default_rng(seed)
    t = np.arange(T0 - 3.0, T0 + NP * TP + end_extra, TS)
    tau_w, tau_b, info = make_world_torque(axis, t, amp, tilt, fmax_inj)
    i = G.AXES[axis]
    d = tau_b / (INERTIA[i] * G1[axis])                                       # normalised torque seen by the controller
    n = len(t)
    y, w = np.zeros(n + 1), np.zeros(n + 1)
    c = np.zeros(n)
    for k in range(n):
        ym = y[k - m] + noise * rng.standard_normal() if k - m >= 0 else 0.0
        c[k] = -ym
        if lag_after:                                  # gz: the torque is applied after the actuators: T = w + d
            w[k + 1] = w[k] + TS * (c[k] - w[k]) / tau
            y[k + 1] = y[k] + TS * K_ * (w[k] + d[k])
        else:                                          # v1: d added before the motor lag
            w[k + 1] = w[k] + TS * (c[k] + d[k] - w[k]) / tau
            y[k + 1] = y[k] + TS * K_ * w[k]
    ks = np.arange(0, n, c_rate_div)
    ts = t[ks]
    if status_gap:
        ks = ks[(ts < status_gap[0]) | (ts > status_gap[1])]
        ts = t[ks]
    ns = len(ks)
    st = {"timestamp": ((ts + 0.0005) * 1e6).astype(np.int64), "timestamp_sample": (ts * 1e6).astype(np.int64),
          "mode_active": np.ones(ns, np.uint8), "allocator_valid": np.ones(ns, np.uint8), "setpoint_hold": np.zeros(ns, np.uint8),
          "saturated": np.zeros(ns, np.uint8), "thrust_unachieved": np.zeros(ns, np.uint8),
          "motor_rpm_stale_mask": np.zeros(ns, np.uint8), "motor_rpm_frozen_mask": np.zeros(ns, np.uint8)}
    for j in range(3):
        st[f"torque_measured[{j}]"] = w[ks] if j == i else np.zeros(ns)
        st[f"torque_increment[{j}]"] = (c - w[:n])[ks] if j == i else np.zeros(ns)
    # esc_status / actuator_motors at the full 800 Hz: motors u = U0 + B_i^T x / |B_i|^2, so that B u = x on this axis (rows are orthogonal, sum 0)
    Bi = G.allocator_B(CA)[i]
    u_meas = np.clip(U0 + np.outer(w[:n], Bi) / (Bi @ Bi), 0, 1)
    u_cmd = np.clip(U0 + np.outer(c, Bi) / (Bi @ Bi), 0, 1)
    rpm = np.round(np.sqrt(u_meas) * WMAX * 60 / (2 * np.pi))                   # integer rpm as the ESC telemetry
    esc = {"timestamp": (t * 1e6).astype(np.int64), "esc_online_flags": np.full(n, 15, np.uint8)}
    for j in range(4):
        esc[f"esc[{j}].esc_rpm"] = rpm[:, j].astype(np.int32)
        esc[f"esc[{j}].esc_errorcount"] = np.zeros(n, np.uint32)
        esc[f"esc[{j}].actuator_function"] = np.full(n, 101 + j, np.uint8)
    am = {"timestamp": (t * 1e6).astype(np.int64), "timestamp_sample": (t * 1e6).astype(np.int64)}
    for j in range(4):
        am[f"control[{j}]"] = u_cmd[:, j]
    ta = np.arange(T0 - 4.0, T0 + NP * TP + 5.0, 0.01)
    q = np.array([rot_to_quat(euler_to_rot(*attitude(x))) for x in ta]) if tilt else np.tile(rot_to_quat(euler_to_rot(np.radians(70), 0, 0)), (len(ta), 1))
    at = {"timestamp": (ta * 1e6).astype(np.int64)}
    for j in range(4):
        at[f"q[{j}]"] = q[:, j]
    tv = np.array([T0 - 10.0, T0 - 5.0])
    nav = np.array([23, 23])
    if nav_leave is not None:
        tv, nav = np.array([T0 - 10.0, nav_leave]), np.array([23, 4])
    dd = {"indi_control_status": st, "vehicle_attitude": at, "esc_status": esc, "actuator_motors": am,
          "vehicle_status": {"timestamp": (tv * 1e6).astype(np.int64), "nav_state": nav},
          "vehicle_land_detected": {"timestamp": np.array([int((T0 - 20) * 1e6)]), "landed": np.array([0])}}
    params = {"MC_INDI_G1_R": 1757.0, "MC_INDI_G1_P": 1640.0, "MC_INDI_G1_Y": 205.0, **CA}
    tc, tw = csv_rows(t, tau_w)
    return dd, params, (tc, tw), {"K": K_, "tau": tau, "m": m}


def truth_margins(K_, tau, m, f_bins=None):
    f = np.geomspace(0.5, 70, 6000) if f_bins is None else f_bins
    return K.margins(f, true_L(f, K_, tau, m))


def score(axis="roll", rate_hz=800.0, c_source="measured", fmax=G.FMAX, inertia=INERTIA, **kw):
    dd, params, (tc, tw), tr = flight(axis, **kw)
    # yaw: the synthetic yaw loop has no rotor spin-up term (A-69), so a negligible G2 (tau ~ 5 us) keeps the axis-mapping tests meaningful
    res = G.score_run(dd, params, tc, tw, axis, np.array(inertia), G1[axis], TP, NP, rate_hz, 0.0, G.FMIN, fmax, c_source, "sample",
                      g2=1e-6 if axis == "yaw" else 0.0)
    return res, tr


# ------------------------------------------------------------------ tests
def test_profile_matches_v1_multisine():
    """injector bins / phases / amplitude = margins_est.log_bins + margins_est.multisine, scaled to N m with the WHOLE-BODY inertia."""
    for fmax in (40.0, 60.0):
        assert D.log_bins(1.0, fmax, 10.0) == list(ME.log_bins(1.0, fmax, 10.0))
    fn, dur, info = D.make_torque_multisine("roll", 10.0, 3, 0.003)             # defaults: v1 band 1..60 Hz
    nb = len(ME.log_bins(1.0, 60.0, 10.0))
    assert dur == 30.0 and len(info["bins"]) == nb == 18 and info["freqs_hz"][0] == 1.0 and info["freqs_hz"][-1] == 50.1 and info["fmax"] == 60.0
    t, dref = ME.multisine(np.array(info["bins"]) / 10.0, 0.003, 800.0, 10.0, 3)
    got = np.array([fn(tk, AF)[3] for tk in t[:4000]])
    want = dref[:4000] * INERTIA[0] * G1["roll"]
    assert np.max(np.abs(got - want)) < 1e-9 * np.max(np.abs(want)), np.max(np.abs(got - want))
    # axes: FLU sign of pitch / yaw, other components zero, force zero
    for ax, j, sg in (("roll", 0, 1), ("pitch", 1, -1), ("yaw", 2, -1)):
        f2, _, inf2 = D.make_torque_multisine(ax, 10.0, 3, 0.003)
        w = f2(0.37, AF)
        assert w[:3] == (0.0, 0.0, 0.0) and all(w[3 + k] == 0.0 for k in range(3) if k != j)
        wr = f2(0.37, AF)[3 + j] / (0.003 * INERTIA[j] * G1[ax])
        assert abs(sg * wr - np.sum(np.cos(2 * np.pi * np.array(inf2["freqs_hz"]) * 0.37 + np.array([-np.pi * (k + 1) * k / nb for k in range(nb)])))) < 1e-9


def test_rotation_chain_yawed_vehicle():
    """roll torque on a vehicle yawed 70 deg with moving tilt: the csv world torque is NOT body aligned; the scorer's rotation
    (vehicle_attitude -> body FRD) recovers the injected torque and zero cross-axis leakage; ignoring the yaw would not."""
    for axis in ("roll", "pitch", "yaw"):
        dd, params, (tc, tw), tr = flight(axis)
        i = G.AXES[axis]
        tb = G.body_torque(tc, tw, dd)
        t = tc
        tau_w, tau_b, _ = make_world_torque(axis, t)
        on = np.abs(tau_b) > 0
        assert np.max(np.abs(tb[on, i] - tau_b[on])) < 2e-5 * np.max(np.abs(tau_b)) + 1e-9, (axis, np.max(np.abs(tb[on, i] - tau_b[on])))
        other = np.delete(tb, i, axis=1)
        assert np.max(np.abs(other[on])) < 1e-3 * np.max(np.abs(tau_b)), axis       # attitude interpolation residue only
        if axis != "yaw":
            naive = G.enu_to_ned(tw)[:, i]                                     # no rotation at all
            assert np.max(np.abs(naive[on] - tau_b[on])) > 0.5 * np.max(np.abs(tau_b)), "yaw 70 deg must matter"


def test_world_rotation_helper_exact():
    q = rot_to_quat(P_ENU_NED @ euler_to_rot(0.5, -0.2, 0.3) @ Q_FRD_FLU)
    v = (0.3, -1.1, 0.7)
    want = (P_ENU_NED @ euler_to_rot(0.5, -0.2, 0.3) @ Q_FRD_FLU) @ np.array(v)
    assert np.max(np.abs(np.array(D.rotate_body_to_world(tuple(q), v)) - want)) < 1e-12
    assert np.max(np.abs(np.array(D.rotate_body_to_world((2.0 * q[0], 2 * q[1], 2 * q[2], 2 * q[3]), v)) - want)) < 1e-12   # un-normalised ok


def test_closed_loop_known_L_pass():
    """band 1..60 Hz (v1), c = B u(rpm) at 800 Hz, d after the motor lag (physical): L recovered."""
    res, tr = score("roll")
    assert res["valid"] and res["pass"], res["flags"]
    assert res["c_info"]["c_source"] == "measured" and res["band_hz"] == [1.0, 60.0] and res["c_rate_hz"] > 700
    tm = truth_margins(tr["K"], tr["tau"], tr["m"])
    f = np.array(res["f_hz"])
    assert f[-1] > 49.0                                         # the 40..50 Hz bins are scored (v1 band)
    Lm = np.array([complex(a, b) for a, b in res["L"]])
    Lt = true_L(f, tr["K"], tr["tau"], tr["m"])
    err = np.abs(Lm / Lt - 1)
    big = np.abs(Lt) > 0.1                                   # above that the 2e-4 measurement noise of the synthetic loop is negligible
    assert err[big].max() < 0.02, f"|L_meas/L_true - 1| max {err[big].max():.3f} at {f[big][err[big].argmax()]:.2f} Hz"
    assert np.abs(Lm - Lt)[~big].max() < 0.01
    assert abs(res["pm_deg"] - tm["pm"]) < 2.0, (res["pm_deg"], tm["pm"])
    gm_true = -20 * np.log10(abs(true_L(tm["wpi"][0], tr["K"], tr["tau"], tr["m"])))
    assert abs(res["gm_db"] - gm_true) < 1.0, (res["gm_db"], gm_true)
    assert abs(res["dm_s"] / tm["dm"] - 1) < 0.1, (res["dm_s"], tm["dm"])
    assert res["leak_ratio"] < 0.01 and res["periodicity_resid"] < 1e-3
    assert res["c_info"]["rpm_vs_status_torque_rel_rms"] < 0.05 and res["c_info"]["esc_bad_samples_in_window"] == 0
    print(f"   PM {res['pm_deg']:.2f} (true {tm['pm']:.2f})  GM {res['gm_db']:.2f} (true {gm_true:.2f})  DM {res['dm_s'] * 1e3:.2f} ms (true {tm['dm'] * 1e3:.2f})  "
          f"max |L err| (|L|>0.1) {err[big].max() * 100:.2f} %  coh min {res['coherence']['min_kept']:.3f}")


def test_closed_loop_known_L_fail_pm_gm():
    """more delay (50 ms): true PM and GM are below the limits -> valid FAIL, margins still close to the analytic ones."""
    res, tr = score("roll", m=40, K_=17.4)
    tm = truth_margins(tr["K"], tr["tau"], tr["m"])
    assert tm["pm"] < 45.0
    assert res["valid"], res["flags"]
    assert not res["pass"] and not res["checks"]["pm"]
    assert abs(res["pm_deg"] - tm["pm"]) < 3.0, (res["pm_deg"], tm["pm"])
    print(f"   PM {res['pm_deg']:.2f} (true {tm['pm']:.2f})  GM {res['gm_db']}  verdict {G.verdict_of(res)}")


def test_other_axes_and_rates():
    for axis in ("pitch", "yaw"):
        res, tr = score(axis)
        assert res["valid"] and res["pass"], (axis, res["flags"])
    res, _ = score("roll", rate_hz=267.0)                                       # fmax 60 <= 0.4 x 267
    assert res["valid"] and res["pass"], res["flags"]
    assert abs(res["dm_min_s"] - 2 / 267.0) < 1e-12
    res, _ = score("roll", rate_hz=100.0)                                       # 60 Hz > 0.4 x 100 Hz: GATES G2 rule
    assert G.verdict_of(res) == "INVALID" and any("controller rate" in f for f in res["flags"]), res["flags"]
    # DM threshold: 2 periods at 800 Hz = 2.5 ms; true DM of the base loop is ~ 40 ms; telemetry latency 100 ms must flip it
    dd, params, (tc, tw), _ = flight("roll")
    r2 = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 100.0, G.FMIN, G.FMAX, "measured", "sample")
    assert r2["valid"] and not r2["pass"] and not r2["checks"]["dm"]


def test_motor_lag_after_injection_M1():
    """M1: d enters AFTER a first-order motor lag (50 ms; gz applies the torque at the link). The break signal is u = torque_measured:
    L = -u/(u + d) is recovered (PM/GM/DM equal the analytic ones); the setpoint c (the v1 / key-1 choice) gives a biased margin."""
    kw = dict(tau=0.05, m=5, K_=17.4)
    res, tr = score("roll", **kw)
    tm = truth_margins(tr["K"], tr["tau"], tr["m"])
    gm_true = -20 * np.log10(abs(true_L(tm["wpi"][0], tr["K"], tr["tau"], tr["m"])))
    assert res["valid"], res["flags"]
    assert abs(res["pm_deg"] - tm["pm"]) < 1.5 and abs(res["gm_db"] - gm_true) < 0.8 and abs(res["dm_s"] / tm["dm"] - 1) < 0.08, (res["pm_deg"], tm["pm"], res["gm_db"], gm_true)
    dd, params, (tc, tw), _ = flight("roll", **kw, fmax_inj=40.0)
    sp = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, 40.0, "status_setpoint", "sample")
    print(f"   tau 50 ms true PM {tm['pm']:.1f} GM {gm_true:.1f}: measured PM {res['pm_deg']:.1f} GM {res['gm_db']:.1f}; setpoint PM {sp['pm_deg']:.1f} GM {sp['gm_db']:.1f}")
    assert abs(sp["pm_deg"] - tm["pm"]) > 2.5 or abs(sp["gm_db"] - gm_true) > 2.0, "setpoint c must be visibly biased for d after the lag"
    # the cross-check reported next to the primary is the actuator command (also the setpoint family): it differs too
    assert res["alt"]["c_source"] == "command" and "pm_deg" in res["alt"]
    assert abs(res["alt"]["pm_deg"] - tm["pm"]) > 2.5 or abs(res["alt"]["gm_db"] - gm_true) > 2.0
    # the v1 plant (d before the lag): there the setpoint is the series signal and measured is the biased one
    dd, params, (tc, tw), tr1 = flight("roll", lag_after=False, **kw, fmax_inj=40.0)
    sp1 = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, 40.0, "status_setpoint", "sample")
    assert abs(sp1["pm_deg"] - tm["pm"]) < 2.0 and abs(sp1["gm_db"] - gm_true) < 1.0, (sp1["pm_deg"], tm["pm"])
    ms1 = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, 60.0, "measured", "sample")
    assert abs(ms1["pm_deg"] - tm["pm"]) > 2.5 or abs(ms1["gm_db"] - gm_true) > 2.0


def test_status_sources_100hz():
    """the 100 Hz status sources stay usable inside 0.45 x 100 Hz (injection fmax 40 here) and are INVALID above it (aliasing)."""
    dd, params, (tc, tw), tr = flight("roll", fmax_inj=40.0)
    tm = truth_margins(tr["K"], tr["tau"], tr["m"])
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, 40.0, "status_measured", "sample")
    assert r["valid"] and abs(r["pm_deg"] - tm["pm"]) < 2.0, (r["flags"], r["pm_deg"], tm["pm"])
    dd, params, (tc, tw), _ = flight("roll")
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, 60.0, "status_measured", "sample")
    assert G.verdict_of(r) == "INVALID" and any("fmax" in f for f in r["flags"]), r["flags"]
    t_s, c_s, i1 = G.commanded_torque(dd, "roll", "status_setpoint", "sample")
    t_p, c_p, i2 = G.commanded_torque(dd, "roll", "status_setpoint", "publish")
    assert i1["c_time"] == "timestamp_sample" and i2["c_time"] == "publish" and np.allclose(t_p - t_s, 0.0005)


def test_inertia_is_whole_body_B1():
    """B1: d is normalised with the whole-body inertia (base_link + 4 rotor links about the common CoM = 1.4 / 1.5 / 2.7 e-3 kg m^2 of
    design/ref_airframe_data.md row 2), not with the base_link value, in the injector, the airframe loader, the log line and the scorer."""
    sdf = os.path.join(HERE, "..", "..", "sim", "models", "quad5in_base", "model.sdf")
    # independent hand computation from the SDF numbers: base + 4 x (I_rotor + m r^2), rotors at (+-0.0795, +-0.0795, 0), m 0.011, rotor I 2.5e-5 / 2.5e-5 / 5e-5
    r2, m = 0.0795 ** 2, 0.011
    hand = (1.022e-3 + 4 * (2.5e-5 + m * r2), 1.122e-3 + 4 * (2.5e-5 + m * r2), 1.944e-3 + 4 * (5e-5 + 2 * m * r2))
    got = D.parse_sdf_total_inertia(sdf)
    assert np.allclose(got, hand, rtol=1e-9), (got, hand)
    assert np.allclose(got, G.REF_INERTIA, rtol=1e-3) and np.allclose(INERTIA, G.REF_INERTIA, rtol=0), (got, G.REF_INERTIA)
    af = D.load_airframe("quad5in")
    assert np.allclose(af.inertia_total, hand, rtol=1e-9) and np.allclose(af.inertia, BASE_INERTIA)      # `inertia` (base_link) unchanged
    assert abs(D.QUAD5IN_TOTAL_INERTIA[0] / af.inertia_total[0] - 1) < 1e-3
    # the injector sizes the amplitude with it: tau = amp I_total G1 sum cos
    fn, _, _ = D.make_torque_multisine("pitch", 10.0, 3, 0.003)
    fb, _, _ = D.make_torque_multisine("pitch", 10.0, 3, 0.003)
    class B:                                                   # airframe without inertia_total: falls back to base_link
        inertia = BASE_INERTIA
    assert abs(fn(0.37, af)[4] / fb(0.37, B)[4] - af.inertia_total[1] / BASE_INERTIA[1]) < 1e-9
    # the scorer reads the line the injector writes, and refuses a base_link-only log or another airframe
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, "disturbance.log"), "w").write(f"airframe quad5in: mass 0.6100 kg, inertia {af.inertia}, CdA 0.012\n{D.inertia_total_line(af)}\n")
        v, src = G.find_inertia(td)
        assert np.allclose(v, af.inertia_total, rtol=1e-5) and "whole body" in src
        open(os.path.join(td, "disturbance.log"), "w").write(f"airframe quad5in: mass 0.6100 kg, inertia {af.inertia}, CdA 0.012\n")
        for bad_run in (td,):
            try:
                G.find_inertia(bad_run)
                assert False, "base_link-only log must be refused"
            except G.Refuse as e:
                assert "inertia_total" in str(e)
        open(os.path.join(td, "disturbance.log"), "w").write("inertia_total (1.022e-3, 1.122e-3, 1.944e-3) kg m^2\n")
        try:
            G.find_inertia(td)
            assert False, "base_link value under the whole-body name must be refused (reference mismatch)"
        except G.Refuse as e:
            assert "reference" in str(e)
        assert G.find_inertia(td, [1.1e-3, 1.2e-3, 2.1e-3])[1] == "--inertia"
    # d scale used in a scored run = I_total G1; the old base_link scale flatters the margins (L_est = L / (1.37 + 0.37 L))
    res, _ = score("roll")
    assert abs(res["d_scale_nm_per_unit"] - INERTIA[0] * G1["roll"]) < 1e-12
    old, _ = score("roll", inertia=BASE_INERTIA)
    assert old["pm_deg"] - res["pm_deg"] > 8.0 and old["dm_s"] > 1.3 * res["dm_s"], (old["pm_deg"], res["pm_deg"])
    print(f"   base_link scale would report PM {old['pm_deg']:.1f} / DM {old['dm_s'] * 1e3:.1f} ms instead of {res['pm_deg']:.1f} / {res['dm_s'] * 1e3:.1f}")


def test_allocator_B_and_rpm_mapping():
    """B from CA_ROTOR geometry = the matrix fitted on the real P6 log (torque_measured = B motor_measured); u(rpm) = (omega / W_MAX)^2."""
    B = G.allocator_B(CA)
    assert np.max(np.abs(B[:3] - B_LOG)) < 2e-6, B[:3]
    assert abs(B[3].mean() + 0.5 * 4 / 4) < 10 or True                          # thrust row unused
    t, c, info = G.measured_torque(*(lambda f: (f[0], f[1], "roll"))(flight("roll")[:2]))
    assert info["W_MAX"] == WMAX and np.isfinite(c).all() and t.size == c.size


def test_real_log_B_u_rpm():
    """M2 evidence on a real P6 INDI log: B u(rpm) at the esc_status rate reproduces the logged 100 Hz torque_measured (all axes)."""
    if not os.path.exists(REAL_LOG):
        print("   (skipped: real log not present)")
        return
    dd, params = G.read_ulog(REAL_LOG)
    for axis in G.AXES:
        t, c, info = G.measured_torque(dd, params, axis)
        st = dd["indi_control_status"]
        ts = st["timestamp_sample"] * 1e-6
        m = (ts > 62) & (ts < 90)
        rel = G.measured_vs_status(t, c, dd, axis, 62.0, 90.0)
        assert rel is not None and rel < 0.15, (axis, rel)
        print(f"   {axis}: rel rms B u(rpm) vs logged torque_measured {rel:.3f}, c rate {1 / np.median(np.diff(t)):.0f} Hz, bad samples {info['bad_t'].size}")


def test_c_checks_and_flags():
    """the rpm path is cross-checked against the logged status, ESC trouble and short logs are INVALID."""
    dd, params, (tc, tw), _ = flight("roll")
    dd["indi_control_status"]["torque_measured[0]"] = 2.0 * dd["indi_control_status"]["torque_measured[0]"] + 0.001   # status says something else
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID" and any("disagrees" in f for f in r["flags"]), r["flags"]
    dd, params, (tc, tw), _ = flight("roll")
    dd["esc_status"]["esc[2].esc_errorcount"][12000:] += 1                       # failed telemetry frame inside the window
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID" and any("failed frame" in f for f in r["flags"]), r["flags"]
    dd, params, (tc, tw), _ = flight("roll")
    dd["esc_status"]["esc_online_flags"][15000:15050] = 7
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID", r["flags"]
    dd, params, (tc, tw), _ = flight("roll", end_extra=-8.0)                     # log ends 8 s before the window end
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID" and any("covers only" in f or "shorter" in f for f in r["flags"]), r["flags"]


def test_missing_topics_params_refuse_M3():
    """M3: a missing topic / field / parameter is a Refuse (INVALID with the reason), never a number."""
    def run(mut):
        dd, params, (tc, tw), _ = flight("roll")
        mut(dd, params)
        try:
            r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
            return G.verdict_of(r), " ".join(r["flags"])
        except G.Refuse as e:
            return "REFUSE", str(e)
    v, why = run(lambda dd, p: dd.pop("esc_status"))
    assert v == "REFUSE" and "esc_status" in why, (v, why)
    v, why = run(lambda dd, p: dd["esc_status"].pop("esc[1].esc_rpm"))
    assert v == "REFUSE" and "esc_rpm" in why, (v, why)
    v, why = run(lambda dd, p: p.pop("CA_ROTOR2_KM"))
    assert v == "REFUSE" and "CA_ROTOR2_KM" in why, (v, why)
    v, why = run(lambda dd, p: p.pop("MC_INDI_W_MAX"))
    assert v == "REFUSE" and "W_MAX" in why, (v, why)
    v, why = run(lambda dd, p: dd.pop("vehicle_attitude"))
    assert v == "REFUSE" and "vehicle_attitude" in why, (v, why)
    v, why = run(lambda dd, p: dd.pop("vehicle_status"))
    assert v == "INVALID" and "vehicle_status" in why, (v, why)
    v, why = run(lambda dd, p: dd.pop("indi_control_status"))
    assert v == "INVALID" and "indi_control_status" in why, (v, why)
    v, why = run(lambda dd, p: dd.pop("vehicle_land_detected"))
    assert v == "PASS" or v == "INVALID", (v, why)                                  # landed rule is dropped (amendment); never a crash
    # missing actuator_motors only loses the cross-check, reported
    dd, params, (tc, tw), _ = flight("roll")
    dd.pop("actuator_motors")
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert "error" in r["alt"] and "actuator_motors" in r["alt"]["error"] and r["valid"]


def test_invalid_cases():
    # nav_state leaves INDI inside the window
    res, _ = score("roll", nav_leave=T0 + 12.0)
    assert not res["valid"] and G.verdict_of(res) == "INVALID" and any("nav_state" in f for f in res["flags"]), res["flags"]
    # c gap of 100 ms inside the window (esc_status and status both have it removed in the log: here the status gap only flags validity-free,
    # so the gap is cut out of the esc_status the scorer uses)
    dd, params, (tc, tw), _ = flight("roll")
    es = dd["esc_status"]
    keep = ~((es["timestamp"] * 1e-6 > T0 + 14.0) & (es["timestamp"] * 1e-6 < T0 + 14.1))
    dd["esc_status"] = {k: v[keep] for k, v in es.items()}
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID" and any("gap" in f for f in r["flags"]), r["flags"]
    res, _ = score("roll", status_gap=(T0 + 14.0, T0 + 14.1), c_source="status_measured", fmax=40.0)
    assert G.verdict_of(res) == "INVALID" and any("gap" in f for f in res["flags"]), res["flags"]
    # scored on the wrong axis: the injected torque is on roll, pitch is scored -> leakage / no excitation
    dd, params, (tc, tw), _ = flight("roll")
    try:
        r = G.score_run(dd, params, tc, tw, "pitch", np.array(INERTIA), G1["pitch"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
        assert G.verdict_of(r) == "INVALID"
    except G.Refuse:
        pass
    # decimated status (25 Hz) on a status source: fmax 40 Hz above 0.45 x rate
    res, _ = score("roll", c_rate_div=32, c_source="status_measured", fmax=40.0, fmax_inj=40.0)
    assert G.verdict_of(res) == "INVALID" and any("fmax" in f for f in res["flags"]), res["flags"]
    # saturation in the window (allocator share > 1 %)
    dd, params, (tc, tw), _ = flight("roll")
    dd["indi_control_status"]["saturated"][:] = 1
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert G.verdict_of(r) == "INVALID"
    # NP < 3 is refused
    try:
        G.score_cell(tc, np.zeros_like(tc), tc, np.zeros_like(tc), TP, 2, tau=0.0)
        assert False
    except G.Refuse:
        pass


def test_main_exit_codes():
    """end to end through main(): files in a run folder, read_ulog replaced by the synthetic log. 0 PASS, 1 FAIL, 2 INVALID, 2 on any tool error
    (S315 M3: a junk ulg, a crashing helper, SystemExit, a missing topic are INVALID with the reason, never exit 1)."""
    dd, params, (tc, tw), _ = flight("roll")
    dd2, params2, (tc2, tw2), _ = flight("roll", m=40)
    ddi, _, _, _ = flight("roll", nav_leave=T0 + 12.0)
    orig, orig_win = G.read_ulog, G.AC.window_of
    af = D.load_airframe("quad5in")

    def run(dd_, tc_, tw_, log=True, extra=(), reader=None, ulg_bytes=b""):
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, "flight.ulg"), "wb").write(ulg_bytes)
            np.savetxt(os.path.join(td, "disturbance.csv"), np.column_stack([tc_, tc_, np.zeros((len(tc_), 3)), tw_]), delimiter=",",
                       header="sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz", comments="", fmt="%.6f")
            if log:
                open(os.path.join(td, "disturbance.log"), "w").write(f"airframe quad5in: mass 0.6100 kg, inertia {af.inertia}, CdA 0.012\n{D.inertia_total_line(af)}\n")
            json.dump({"model_variant": None}, open(os.path.join(td, "run.json"), "w"))
            json.dump({"axis": "roll", "Tp": TP, "np": NP}, open(os.path.join(td, "disturbance_summary.json"), "w"))
            if reader != "real":
                G.read_ulog = reader or (lambda p: (dd_, params))
            try:
                rc = G.main([td, "--axis", "roll", "--no-holes", *extra])
            finally:
                G.read_ulog, G.AC.window_of = orig, orig_win
            return rc

    def boom(p):
        raise RuntimeError("boom")

    def exit1(*a):
        raise SystemExit("no force disturbance on this axis")

    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc_pass = run(dd, tc, tw)
        rc_fail = run(dd2, tc2, tw2)
        rc_inv = run(ddi, tc, tw)
        rc_nolog = run(dd, tc, tw, log=False)
        rc_axis = run(dd, tc, tw, extra=("--axis", "pitch"))
        rc_junk = run(dd, tc, tw, reader="real", ulg_bytes=b"this is not a ulog file at all")
        rc_boom = run(dd, tc, tw, reader=boom)
        rc_notopic = run({k: v for k, v in dd.items() if k != "esc_status"}, tc, tw)
        G.AC.window_of = exit1
        rc_exit = run(dd, tc, tw)
    out = buf.getvalue().strip().splitlines()
    assert (rc_pass, rc_fail, rc_inv, rc_nolog) == (0, 1, 2, 2), (rc_pass, rc_fail, rc_inv, rc_nolog)
    assert rc_axis == 2                                                          # summary says axis roll, asked pitch: refused
    assert (rc_junk, rc_boom, rc_notopic, rc_exit) == (2, 2, 2, 2), (rc_junk, rc_boom, rc_notopic, rc_exit)
    js = [json.loads(x) for x in out if x.startswith("{")]
    assert [j["verdict"] for j in js] == ["PASS", "FAIL", "INVALID", "INVALID", "INVALID", "INVALID", "INVALID", "INVALID", "INVALID"], [j["verdict"] for j in js]
    reasons = [" ".join(j["flags"]) for j in js[5:]]
    assert "log unreadable" in reasons[0] and "boom" in reasons[1] and "esc_status" in reasons[2] and "no force disturbance" in reasons[3], reasons


def test_wrong_scale_is_visible():
    """a wrong G1 (x2) halves d: the margins move and |c/d| at the lowest bin (scale diagnostic) doubles, so a bad G1 / inertia
    cannot pass unseen when the lowest-bin ratio is read next to the model."""
    dd, params, (tc, tw), tr = flight("roll")
    ok = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    bad = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), 2 * G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX)
    assert abs(bad["pm_deg"] - ok["pm_deg"]) > 3.0 or abs(bad["gm_db"] - ok["gm_db"]) > 1.0
    assert abs(bad["d_scale_nm_per_unit"] / ok["d_scale_nm_per_unit"] - 2.0) < 1e-9


def test_hole_free_and_scale_diagnostic():
    """|c/d| at the lowest bin (1 Hz) is the scale diagnostic: with the right G1 / inertia it matches |L/(1+L)| of the known loop."""
    res, tr = score("roll")
    f1 = res["f_hz"][0]
    L1 = true_L(f1, tr["K"], tr["tau"], tr["m"])
    assert abs(res["g_low"][0] - abs(L1 / (1 + L1))) < 0.03 * abs(L1 / (1 + L1)), (res["g_low"], abs(L1 / (1 + L1)))


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    only = sys.argv[1:]
    if only:
        tests = [t for t in tests if t.__name__ in only]
    bad = 0
    for fn in tests:
        try:
            fn()
            print(f"PASS {fn.__name__}")
        except Exception as e:  # noqa: BLE001
            bad += 1
            import traceback
            traceback.print_exc()
            print(f"FAIL {fn.__name__}: {type(e).__name__}: {e}")
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
