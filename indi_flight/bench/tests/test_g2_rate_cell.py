#!/usr/bin/env python3
"""Self-test of bench/g2_rate_cell.py and the torque_multisine profile of bench/disturbance.py (S312).
Run: python3 indi_flight/bench/tests/test_g2_rate_cell.py [test_name ...]
Synthetic closed loop with a KNOWN loop: plant y' = K w, w' = (u - w)/tau (Euler, 800 Hz), u = c + d, c_k = -y_{k-m} (+ measurement
noise), i.e. L(z) = z^-m Ts K (Ts/tau) / ((z - 1)(z - 1 + Ts/tau)), c = -L (c + d). d is the REAL injector profile (disturbance.
make_torque_multisine, body FLU torque in N m) rotated to the gz world frame with a yawed, slightly moving attitude exactly as the
injector does, written as disturbance.csv rows; c is logged at 100 Hz (timestamp_sample + 0.5 ms publish) in indi_control_status
(torque_measured + torque_increment); the scorer recovers L through csv -> NED -> body FRD -> /(I G1) -> LS phasors -> -G/(1+G)."""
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
INERTIA = (1.022e-3, 1.122e-3, 1.944e-3)
G1 = {"roll": 1757.0, "pitch": 1640.0, "yaw": 205.0}
T0 = 50.5
TP, NP = 10.0, 3


class AF:
    inertia = INERTIA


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


def make_world_torque(axis, t, amp=0.003, tilt=True):
    """-> (tau_enu [N,3] as the injector would apply them, tau_frd_axis [N] body torque N m, R_ned_frd list)."""
    fn, _, info = D.make_torque_multisine(axis, TP, NP, amp)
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
           tilt=True, extra_axis=None):
    """-> dd (ulog dict), params, (t_csv, tau_w csv), truth dict."""
    rng = np.random.default_rng(seed)
    t = np.arange(T0 - 3.0, T0 + NP * TP + 4.0, TS)
    tau_w, tau_b, info = make_world_torque(axis, t, amp, tilt)
    i = G.AXES[axis]
    d = tau_b / (INERTIA[i] * G1[axis])                                       # normalised torque seen by the controller
    n = len(t)
    y, w = np.zeros(n + 1), np.zeros(n + 1)
    c = np.zeros(n)
    for k in range(n):
        ym = y[k - m] + noise * rng.standard_normal() if k - m >= 0 else 0.0
        c[k] = -ym
        u = c[k] + d[k]
        w[k + 1] = w[k] + TS * (u - w[k]) / tau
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
        st[f"torque_measured[{j}]"] = 0.5 * c[ks] if j == i else 0.01 * rng.standard_normal(ns)
        st[f"torque_increment[{j}]"] = 0.5 * c[ks] if j == i else np.zeros(ns)
    ta = np.arange(T0 - 4.0, T0 + NP * TP + 5.0, 0.01)
    q = np.array([rot_to_quat(euler_to_rot(*attitude(x))) for x in ta]) if tilt else np.tile(rot_to_quat(euler_to_rot(np.radians(70), 0, 0)), (len(ta), 1))
    at = {"timestamp": (ta * 1e6).astype(np.int64)}
    for j in range(4):
        at[f"q[{j}]"] = q[:, j]
    tv = np.array([T0 - 10.0, T0 - 5.0])
    nav = np.array([23, 23])
    if nav_leave is not None:
        tv, nav = np.array([T0 - 10.0, nav_leave]), np.array([23, 4])
    dd = {"indi_control_status": st, "vehicle_attitude": at,
          "vehicle_status": {"timestamp": (tv * 1e6).astype(np.int64), "nav_state": nav},
          "vehicle_land_detected": {"timestamp": np.array([int((T0 - 20) * 1e6)]), "landed": np.array([0])}}
    params = {"MC_INDI_G1_R": 1757.0, "MC_INDI_G1_P": 1640.0, "MC_INDI_G1_Y": 205.0}
    tc, tw = csv_rows(t, tau_w)
    return dd, params, (tc, tw), {"K": K_, "tau": tau, "m": m}


def truth_margins(K_, tau, m, f_bins=None):
    f = np.geomspace(0.5, 45, 4000) if f_bins is None else f_bins
    return K.margins(f, true_L(f, K_, tau, m))


def score(axis="roll", rate_hz=800.0, c_source="setpoint", **kw):
    dd, params, (tc, tw), tr = flight(axis, **kw)
    res = G.score_run(dd, params, tc, tw, axis, np.array(INERTIA), G1[axis], TP, NP, rate_hz, 0.0, G.FMIN, G.FMAX, c_source, "sample")
    return res, tr


# ------------------------------------------------------------------ tests
def test_profile_matches_v1_multisine():
    """injector bins / phases / amplitude = margins_est.log_bins + margins_est.multisine, scaled to N m."""
    for fmax in (40.0, 60.0):
        assert D.log_bins(1.0, fmax, 10.0) == list(ME.log_bins(1.0, fmax, 10.0))
    fn, dur, info = D.make_torque_multisine("roll", 10.0, 3, 0.003)
    assert dur == 30.0 and len(info["bins"]) == 17 and info["freqs_hz"][0] == 1.0 and info["freqs_hz"][-1] == 39.8
    t, dref = ME.multisine(np.array(info["bins"]) / 10.0, 0.003, 800.0, 10.0, 3)
    got = np.array([fn(tk, AF)[3] for tk in t[:4000]])
    want = dref[:4000] * INERTIA[0] * G1["roll"]
    assert np.max(np.abs(got - want)) < 1e-9 * np.max(np.abs(want)), np.max(np.abs(got - want))
    # axes: FLU sign of pitch / yaw, other components zero, force zero
    for ax, j, sg in (("roll", 0, 1), ("pitch", 1, -1), ("yaw", 2, -1)):
        f2, _, _ = D.make_torque_multisine(ax, 10.0, 3, 0.003)
        w = f2(0.37, AF)
        assert w[:3] == (0.0, 0.0, 0.0) and all(w[3 + k] == 0.0 for k in range(3) if k != j)
        wr = f2(0.37, AF)[3 + j] / (0.003 * INERTIA[j] * G1[ax])
        assert abs(sg * wr - np.sum(np.cos(2 * np.pi * np.array(info["freqs_hz"]) * 0.37 + np.array([-np.pi * (k + 1) * k / 17 for k in range(17)])))) < 1e-9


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
    res, tr = score("roll")
    assert res["valid"] and res["pass"], res["flags"]
    tm = truth_margins(tr["K"], tr["tau"], tr["m"])
    f = np.array(res["f_hz"])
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
    res, _ = score("roll", rate_hz=267.0)                                       # fmax 40 <= 0.4 x 267
    assert res["valid"] and res["pass"], res["flags"]
    assert abs(res["dm_min_s"] - 2 / 267.0) < 1e-12
    # DM threshold: 2 periods at 800 Hz = 2.5 ms; true DM of the base loop is ~ 40 ms; telemetry latency 100 ms must flip it
    dd, params, (tc, tw), _ = flight("roll")
    r2 = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 100.0, G.FMIN, G.FMAX, "setpoint", "sample")
    assert r2["valid"] and not r2["pass"] and not r2["checks"]["dm"]


def test_c_sources_and_time():
    """setpoint = measured + increment (primary); the measured-only cross-check is reported and differs (here measured = c / 2)."""
    res, _ = score("roll")
    assert res["alt"]["c_source"] == "measured" and "pm_deg" in res["alt"]
    res_m, _ = score("roll", c_source="measured")
    assert res_m["alt"]["c_source"] == "setpoint"
    assert abs(res_m["pm_deg"] - res["pm_deg"]) > 0.5 or abs(res_m["gm_db"] - res["gm_db"]) > 0.5     # c/2: different L, sums matter
    # publish stamp (0.5 ms late) shifts the phase by 360 f 0.5 ms: ~0.7 deg at 4 Hz, visible but small
    dd, params, (tc, tw), _ = flight("roll")
    t_s, c_s, i1 = G.commanded_torque(dd, "roll", "setpoint", "sample")
    t_p, c_p, i2 = G.commanded_torque(dd, "roll", "setpoint", "publish")
    assert i1["c_time"] == "timestamp_sample" and i2["c_time"] == "publish" and np.allclose(t_p - t_s, 0.0005)


def test_invalid_cases():
    # nav_state leaves INDI inside the window
    res, _ = score("roll", nav_leave=T0 + 12.0)
    assert not res["valid"] and G.verdict_of(res) == "INVALID" and any("nav_state" in f for f in res["flags"]), res["flags"]
    # status gap of 100 ms inside the window
    res, _ = score("roll", status_gap=(T0 + 14.0, T0 + 14.1))
    assert G.verdict_of(res) == "INVALID" and any("gap" in f for f in res["flags"]), res["flags"]
    # scored on the wrong axis: the injected torque is on roll, pitch is scored -> leakage / no excitation
    dd, params, (tc, tw), _ = flight("roll")
    try:
        r = G.score_run(dd, params, tc, tw, "pitch", np.array(INERTIA), G1["pitch"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX, "setpoint", "sample")
        assert G.verdict_of(r) == "INVALID"
    except G.Refuse:
        pass
    # decimated status (25 Hz): fmax 40 Hz above 0.45 x rate
    res, _ = score("roll", c_rate_div=32)
    assert G.verdict_of(res) == "INVALID" and any("fmax" in f for f in res["flags"]), res["flags"]
    # saturation in the window (allocator share > 1 %)
    dd, params, (tc, tw), _ = flight("roll")
    dd["indi_control_status"]["saturated"][:] = 1
    r = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX, "setpoint", "sample")
    assert G.verdict_of(r) == "INVALID"
    # NP < 3 is refused
    try:
        G.score_cell(tc, np.zeros_like(tc), tc, np.zeros_like(tc), TP, 2)
        assert False
    except G.Refuse:
        pass


def test_main_exit_codes():
    """end to end through main(): files in a run folder, read_ulog replaced by the synthetic log. 0 PASS, 1 FAIL, 2 INVALID."""
    dd, params, (tc, tw), _ = flight("roll")
    dd2, params2, (tc2, tw2), _ = flight("roll", m=40)
    ddi, _, _, _ = flight("roll", nav_leave=T0 + 12.0)
    orig = G.read_ulog

    def run(dd_, tc_, tw_, log=True, extra=()):
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, "flight.ulg"), "wb").close()
            np.savetxt(os.path.join(td, "disturbance.csv"), np.column_stack([tc_, tc_, np.zeros((len(tc_), 3)), tw_]), delimiter=",",
                       header="sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz", comments="", fmt="%.6f")
            if log:
                open(os.path.join(td, "disturbance.log"), "w").write(f"airframe quad5in: mass 0.6100 kg, inertia {INERTIA}, CdA 0.012\n")
            json.dump({"model_variant": None}, open(os.path.join(td, "run.json"), "w"))
            json.dump({"axis": "roll", "Tp": TP, "np": NP}, open(os.path.join(td, "disturbance_summary.json"), "w"))
            G.read_ulog = lambda p: (dd_, params)
            try:
                rc = G.main([td, "--axis", "roll", "--no-holes", *extra])
            finally:
                G.read_ulog = orig
            return rc

    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc_pass = run(dd, tc, tw)
        rc_fail = run(dd2, tc2, tw2)
        rc_inv = run(ddi, tc, tw)
        rc_nolog = run(dd, tc, tw, log=False)
        rc_axis = run(dd, tc, tw, extra=("--axis", "pitch"))
    out = buf.getvalue().strip().splitlines()
    assert (rc_pass, rc_fail, rc_inv, rc_nolog) == (0, 1, 2, 2), (rc_pass, rc_fail, rc_inv, rc_nolog)
    assert rc_axis == 2                                                          # summary says axis roll, asked pitch: refused
    js = [json.loads(x) for x in out if x.startswith("{")]
    assert [j["verdict"] for j in js] == ["PASS", "FAIL", "INVALID", "INVALID", "INVALID"], [j["verdict"] for j in js]


def test_wrong_scale_is_visible():
    """a wrong G1 (x2) halves d: the margins move and |c/d| at the lowest bin (scale diagnostic) doubles, so a bad G1 / inertia
    cannot pass unseen when the lowest-bin ratio is read next to the model."""
    dd, params, (tc, tw), tr = flight("roll")
    ok = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX, "setpoint", "sample")
    bad = G.score_run(dd, params, tc, tw, "roll", np.array(INERTIA), 2 * G1["roll"], TP, NP, 800.0, 0.0, G.FMIN, G.FMAX, "setpoint", "sample")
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
