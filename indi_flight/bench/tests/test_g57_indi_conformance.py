"""S334 (D-AUTO-B-G57) self-test: G5.7 scorers on the INDI-mode sequence (nav_state 23), synthetic runs with known answers.
Key 1 = g57_check.evaluate, key 2 = g55_g57_key2.indi_edge_metrics. pytest or `python3 test_g57_indi_conformance.py`.
INDI mode: no vehicle_thrust_setpoint, no new vehicle_attitude_setpoint (stale), thrust visible only in actuator_motors."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import g55_g57_key2 as k2  # noqa: E402
import g57_check as g  # noqa: E402

DT = 0.01
T_E = [7.0 + 2.0 * i for i in range(10)]
SEQ = [23, 2, 23, 4, 23, 1, 23, 15, 23, 2]       # to-states, P>I I>P P>I I>H H>I I>A A>I I>S S>I I>P
T = np.arange(0, 32.0, DT)


def _run(speed=3.0, speeds=None, tilt_step_at=None, tilt_step=0.0, brake_at=None, brake_deg=0.0, mot_step_at=None, mot_step=0.0,
         no_motors=False, seq=None, validity="all"):
    p = np.zeros((len(T), 3))
    v = np.full(len(T), speed)
    for i, s in (speeds or {}).items():                    # per edge i: speed s from edge-0.5 s to edge+0.5 s
        v[(T >= T_E[i] - 0.5) & (T < T_E[i] + 0.5)] = s
    p[:, 0] = np.cumsum(v) * DT
    p[:, 2] = -10.0
    nav = np.full(len(T), 2)
    for e, s in zip(T_E, seq or SEQ):
        nav[T >= e] = s
    in_indi = nav == 23
    thr = {"t": T[~in_indi], "c": np.full((~in_indi).sum(), 0.5)}      # stock thrust topic silent in the INDI mode
    q = np.tile([1.0, 0, 0, 0], (len(T), 1))
    tilt = np.zeros(len(T))
    if tilt_step_at is not None:                            # truth tilt steps by tilt_step deg at the edge
        tilt[T >= T_E[tilt_step_at]] += tilt_step
        tilt[T >= T_E[tilt_step_at] + 1.0] -= tilt_step
    if brake_at is not None:                                # braking: slow tilt ramp up to brake_deg over 1 s after the edge, then back
        r = np.clip((T - T_E[brake_at]) / 1.0, 0, 1) * (T < T_E[brake_at] + 1.0)
        tilt += brake_deg * r
    a = np.radians(tilt) / 2
    q = np.stack([np.cos(a), np.sin(a), 0 * a, 0 * a], axis=1)
    q_sp = np.tile([1.0, 0, 0, 0], (len(T), 1))             # stale setpoint (level)
    c = np.full(len(T), 0.5)
    mc = np.full(len(T), 0.5)
    if mot_step_at is not None:
        mc[T >= T_E[mot_step_at]] += mot_step
        mc[T >= T_E[mot_step_at] + 1.0] -= mot_step
    mot = None if no_motors else {"t": T, "c": np.tile(mc[:, None], (1, 4))}
    win = {"t_p0": 3.0, "t_end": 27.0, "t_end_end": 30.0}
    r = g.evaluate(win, {"t": T, "v": nav}, {"t": T, "p": p}, {"t": T, "q": q}, {"t": thr["t"], "c": thr["c"]}, {"t": T, "q": q_sp}, 0.5,
                   validity, mot)
    return r, dict(t=T, q=q, mot_t=T, mot_c=np.tile(mc[:, None], (1, 4)))


def test_clean_pass_and_expected_sequence():
    r, _ = _run()
    assert r["sequence"] == "indi" and r["states_ok"] and r["valid"] and r["passed"], r["invalid_reason"]
    assert all(e["indi_edge"] and e["tilt_metric"] == "N1 truth-tilt jump" for e in r["edges"])


def test_braking_with_stale_setpoint_is_not_a_tracking_error():
    r, _ = _run(brake_at=0, brake_deg=20.0)               # truth tilts 20 deg vs a stale level setpoint: old metric = ~20 deg FAIL
    assert r["edges"][0]["tilt_err_setpoint_info_deg"] > 10.0                 # the setpoint-based figure is still reported
    assert r["edges"][0]["tilt_err_deg"] < 5.0 and r["tilt_ok"] and r["passed"]   # the N1 jump is small, so PASS


def test_tilt_jump_fails():
    r, _ = _run(tilt_step_at=3, tilt_step=8.0)             # 8 deg step at the I>H edge
    assert abs(r["edges"][3]["tilt_err_deg"] - 8.0) < 0.2 and not r["tilt_ok"] and not r["passed"]
    r, _ = _run(tilt_step_at=4, tilt_step=8.0)             # and at the H>I entry
    assert not r["tilt_ok"]
    r, _ = _run(tilt_step_at=3, tilt_step=4.0)
    assert r["tilt_ok"]


def test_exit_thrust_from_motors_not_nan():
    r, _ = _run()
    ex = r["edges"][1]                                     # I>P: stock thrust has no sample before the edge (the S327 NaN)
    assert np.isfinite(ex["thrust_step_pct_hover"]) and ex["thrust_metric"].startswith("n1n4")
    r, _ = _run(mot_step_at=3, mot_step=0.15)              # 30 % of hover = 0.15 / 0.5 at I>H
    assert abs(r["edges"][3]["thrust_step_pct_hover"] - 30.0) < 1.0 and not r["thrust_ok"] and not r["passed"]


def test_no_motors_is_not_computed_and_never_passes():
    r, _ = _run(no_motors=True)
    assert r["n_edges"] == 10 and np.isnan(r["edges"][1]["thrust_step_pct_hover"]) and not r["thrust_ok"] and not r["passed"]


def test_speed_rule_only_for_p_m_sources():
    r, _ = _run(speeds={4: 0.0, 6: 0.0, 8: 0.0, 1: 0.0})   # H>I, A>I, S>I and I>P at rest: only P sources (edges 0, 2) are ruled
    assert r["valid"] and r["passed"] and r["n_speed_rule"] == 2
    assert [e["speed_rule"] for e in r["edges"]][:5] == [True, False, True, False, False] and r["edges"][4]["speed"] < 0.1
    r, _ = _run(speeds={2: 0.5})                           # P>I at 0.5 m/s: invalid
    assert not r["valid"] and not r["passed"]
    r, _ = _run(speeds={0: 0.5}, validity="leaveP")
    assert not r["valid"]


def test_wrong_sequence_invalid():
    r, _ = _run(seq=SEQ[:-1] + [4])
    assert not r["states_ok"] and not r["valid"]


def test_key2_agrees_with_key1():
    for kw in ({}, {"tilt_step_at": 3, "tilt_step": 8.0}, {"mot_step_at": 1, "mot_step": 0.1}, {"brake_at": 2, "brake_deg": 15.0}):
        r, d = _run(**kw)
        for i, e in enumerate(r["edges"]):
            s2, t2 = k2.indi_edge_metrics(T_E[i], d["mot_t"], d["mot_c"], 0.5, d["t"], d["q"])
            assert abs(s2 - e["thrust_step_pct_hover"] / 100) < 1e-6 and abs(t2 - e["tilt_err_deg"]) < 1e-6, (kw, i)


def test_key2_nan_when_window_empty():
    s2, t2 = k2.indi_edge_metrics(7.0, np.zeros(0), np.zeros((0, 4)), 0.5, T, np.tile([1.0, 0, 0, 0], (len(T), 1)))
    assert np.isnan(s2) and np.isfinite(t2)


# ---- S334 MAJOR closure: key 2 g57() end to end on a synthetic log (load() is patched, run.json is real)

def _k2_g57(speed=3.0, speeds=None, seq=None, no_motors=False, mot_step_at=None, mot_step=0.0):
    import json
    seq = seq or SEQ
    n = len(T)
    us = (T * 1e6).astype(np.uint64)
    v = np.full(n, speed)
    for i, s_ in (speeds or {}).items():
        v[(T >= T_E[i] - 0.5) & (T < T_E[i] + 0.5)] = s_
    nav = np.full(n, 2)
    for e, s_ in zip(T_E, seq):
        nav[T >= e] = s_
    in_indi = nav == 23
    mc = np.full(n, 0.5)
    if mot_step_at is not None:
        mc[T >= T_E[mot_step_at]] += mot_step
        mc[T >= T_E[mot_step_at] + 1.0] -= mot_step
    L = {
        "vehicle_local_position_groundtruth": {"timestamp": us, "x": np.cumsum(v) * DT, "y": np.zeros(n), "z": np.full(n, -10.0),
                                               "vx": v, "vy": np.zeros(n), "vz": np.zeros(n)},
        "vehicle_attitude_groundtruth": {"timestamp": us, **{"q[%d]" % i: np.full(n, float(i == 0)) for i in range(4)}},
        "vehicle_status": {"timestamp": us, "nav_state": nav, "arming_state": np.full(n, 2)},
        "vehicle_thrust_setpoint": {"timestamp": us[~in_indi], "xyz[2]": np.full((~in_indi).sum(), -0.5)},
        "vehicle_attitude_setpoint": {"timestamp": us, **{"q_d[%d]" % i: np.full(n, float(i == 0)) for i in range(4)}},
    }
    if not no_motors:
        L["actuator_motors"] = {"timestamp": us, **{"control[%d]" % i: mc for i in range(4)}}
    import tempfile
    old = k2.load
    k2.load = lambda d: L
    try:
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "run.json"), "w") as f:
                json.dump({"t_window_start_us": 3_000_000, "t_window_end_us": 27_000_000, "hover_thr_used": 0.5}, f)
            return k2.g57(d)
    finally:
        k2.load = old


def test_key2_g57_clean_indi_pass():
    ok, out = _k2_g57()
    txt = "\n".join(out)
    assert ok, txt
    assert "INDI sequence" in txt and txt.count("J\n") + txt.endswith("J") >= 10 and "VALID" in txt and "INVALID" not in txt


def test_key2_g57_sequence_without_23_fails():
    ok, out = _k2_g57(seq=SEQ[:-1] + [4])
    assert not ok and any("MISMATCH" in o for o in out)


def test_key2_g57_nan_thrust_counts_as_fail():
    ok, out = _k2_g57(no_motors=True)
    txt = "\n".join(out)
    assert not ok and "NOT COMPUTED" in txt and "max thrust step / hover" in txt
    assert [o for o in out if "max thrust step" in o][0].endswith("FAIL")


def test_key2_g57_thrust_step_fails():
    ok, out = _k2_g57(mot_step_at=3, mot_step=0.15)
    assert not ok and [o for o in out if "max thrust step" in o][0].endswith("FAIL")


def test_key2_g57_speed_rule_only_p_m():
    ok, out = _k2_g57(speeds={4: 0.0, 6: 0.0, 8: 0.0, 1: 0.0})   # H>I, A>I, S>I, I>P at rest: still VALID
    assert ok, "\n".join(out)
    ok, out = _k2_g57(speeds={2: 0.5})                              # P>I slow: INVALID
    assert not ok and any(o.strip().endswith("INVALID") for o in out)


if __name__ == "__main__":
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
