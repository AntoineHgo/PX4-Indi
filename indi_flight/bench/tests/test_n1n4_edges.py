"""Self-test of n1n4_edges on synthetic runs with known answers (S290). Plain asserts: `python3 test_n1n4_edges.py` (pytest also works).
Hover 0.137, entry at 8.0 s, exit at 14.0 s, motors 800 Hz, truth 700 Hz, indi status 100 Hz (first sample 40 ms after the entry)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import n1n4_edges as n  # noqa: E402

H, T_IN, T_OUT, T_END = 0.137, 8.0, 14.0, 20.0


def _quat_x(deg):
    a = np.radians(deg) / 2
    return np.stack([np.cos(a), np.sin(a), 0 * a, 0 * a], axis=1)


def make(thr_step_in=0.0, thr_step_out=0.0, dip_in=0.0, tilt_in=0.0, tilt_out=0.0, loc=False, status_after=False,
         second_publisher=False, exit_to=2, mode=23, with_indi=True, speed_in=0.0, motors_gap_after_exit=False, nan_z=False, truth_end=None, no_asp=False, armed_at_exit=True):
    """thr_step_*: collective step as fraction of hover applied at the edge; dip_in [m] drops z for 0.5 s after entry; tilt_*: deg step at the edge."""
    tm = np.arange(0, T_END, 0.00125)
    c = np.full(len(tm), H)
    c[tm >= T_IN] += thr_step_in * H
    c[tm >= T_OUT] += thr_step_out * H        # on top of the (possibly stepped) INDI level
    mot_c = np.stack([c, c, c, c], axis=1)
    mot_t = tm
    if second_publisher:                     # allocator and module both publish after the exit
        extra = tm[(tm >= T_OUT) & (tm < T_OUT + 3)] + 0.0006
        mot_t = np.sort(np.concatenate([tm, extra]))
        mot_c = np.stack([np.interp(mot_t, tm, c)] * 4, axis=1)
    if motors_gap_after_exit:
        k = (mot_t < T_OUT + 0.02) | (mot_t > T_OUT + 0.03)
        mot_t, mot_c = mot_t[k], mot_c[k]
    tt = np.arange(0, T_END, 1 / 700)
    tilt = np.zeros(len(tt))
    tilt[tt >= T_IN] = tilt_in
    tilt[tt >= T_OUT] = tilt_out
    if loc:
        tilt[(tt >= T_IN + 1.0)] = 85.0
    z = np.full(len(tt), -3.0)
    w = (tt >= T_IN) & (tt < T_IN + 0.5)
    z[w] += dip_in
    x = speed_in * tt
    pos = {"t": tt, "p": np.stack([x, 0 * tt, z], axis=1)}
    att = {"t": tt, "q": _quat_x(tilt)}
    if nan_z:                                # truth altitude NaN for 1 s after the entry
        z[(tt >= T_IN) & (tt < T_IN + 1.0)] = np.nan
        pos = {"t": tt, "p": np.stack([x, 0 * tt, z], axis=1)}
    if truth_end is not None:                # truth log truncated
        k = tt < truth_end
        pos = {"t": tt[k], "p": pos["p"][k]}
        att = {"t": tt[k], "q": att["q"][k]}
    ta = np.arange(0, T_END, 0.01)           # stock attitude setpoint: level
    asp = None if no_asp else {"t": ta, "q": _quat_x(0 * ta)}
    ts = np.array([0.0, T_IN, T_OUT, T_END - 0.01])
    ns = np.array([2, mode, exit_to, exit_to])
    status = {"t": ts, "nav_state": ns, "arming": np.array([2, 2, 2 if armed_at_exit else 1, 1])}
    indi = None
    if with_indi:
        ti = np.arange(T_IN + 0.04, T_OUT - 0.005, 0.01)
        if status_after:
            ti = np.concatenate([ti, T_OUT + 0.2 + np.arange(5) * 0.01])
        indi = {"t": ti, "mode_active": np.ones(len(ti)), "outputs_published": np.ones(len(ti))}
    return {"status": status, "indi": indi, "motors": {"t": mot_t, "c": mot_c}, "pos": pos, "att": att, "asp": asp, "truth": True, "hover": H, "t_end": T_END}


def _by(res, kind):
    return [e for e in res["edges"] if e["kind"] == kind][0]


def _failed(e):
    return sorted(k for k, v in e["criteria"].items() if not v["pass"])


def test_clean_run_passes_with_known_values():
    r = n.score(make())
    assert r["mode_id"] == 23 and r["verdict"] == "PASS" and len(r["edges"]) == 2, r
    i, o = _by(r, "entry"), _by(r, "exit")
    assert i["check"] == "N1" and o["check"] == "N4"
    assert abs(i["thrust_step"]) < 1e-9 and i["tilt_jump_deg"] < 1e-6 and i["dip_m"] == 0.0 and not i["loc"]
    assert o["status_after"] == 0 and abs(o["motor_rate_ratio"] - 1.0) < 1e-6 and o["motor_short_dt"] == 0


def test_entry_thrust_step_limit():
    ok = _by(n.score(make(thr_step_in=0.09)), "entry")
    assert ok["verdict"] == "PASS" and abs(ok["thrust_step_pct_hover"] - 9.0) < 0.01, ok["thrust_step_pct_hover"]
    bad = _by(n.score(make(thr_step_in=0.12)), "entry")
    assert bad["verdict"] == "FAIL" and _failed(bad) == ["thrust"] and abs(bad["thrust_step_pct_hover"] - 12.0) < 0.01


def test_entry_dip_limit():
    assert _by(n.score(make(dip_in=0.25)), "entry")["verdict"] == "PASS"
    bad = _by(n.score(make(dip_in=0.40)), "entry")
    assert _failed(bad) == ["dip"] and abs(bad["dip_m"] - 0.40) < 1e-9, bad


def test_entry_dip_only_counts_within_one_second():
    r = make()
    r["pos"]["p"][(r["pos"]["t"] >= T_IN + 1.2) & (r["pos"]["t"] < T_IN + 1.5), 2] += 0.5   # dip after the 1 s window
    assert _by(n.score(r), "entry")["dip_m"] == 0.0


def test_entry_tilt_jump_limit():
    assert _by(n.score(make(tilt_in=4.5)), "entry")["verdict"] == "PASS"
    bad = _by(n.score(make(tilt_in=7.0)), "entry")
    assert _failed(bad) == ["tilt"] and abs(bad["tilt_jump_deg"] - 7.0) < 1e-6, bad


def test_entry_loc_fails():
    e = _by(n.score(make(loc=True)), "entry")
    assert e["loc"] and "no_loc" in _failed(e) and e["verdict"] == "FAIL", e


def test_exit_status_silence():
    assert _by(n.score(make()), "exit")["criteria"]["status_silent"]["pass"]
    bad = _by(n.score(make(status_after=True)), "exit")
    assert bad["status_after"] == 5 and _failed(bad) == ["status_silent"] and bad["verdict"] == "FAIL", bad
    ok = _by(n.score(make(status_after=True), grace=10.0), "exit")      # grace longer than the stray samples: not counted
    assert ok["status_after"] == 0


def test_exit_second_publisher_detected_by_rate():
    bad = _by(n.score(make(second_publisher=True)), "exit")
    assert _failed(bad) == ["motors_single_publisher"] and bad["motor_rate_ratio"] > 1.4, bad


def test_exit_motor_gap_is_not_a_second_publisher():
    e = _by(n.score(make(motors_gap_after_exit=True)), "exit")      # a 10 ms logger gap lowers the count: still PASS
    assert e["verdict"] == "PASS" and e["motor_rate_ratio"] < 1.0, e


def test_exit_thrust_limit_is_20_percent():
    ok = _by(n.score(make(thr_step_out=0.18)), "exit")
    assert ok["verdict"] == "PASS" and abs(ok["thrust_step_pct_hover"] - 18.0) < 0.01
    bad = _by(n.score(make(thr_step_out=-0.25)), "exit")
    assert _failed(bad) == ["thrust"] and abs(bad["thrust_step_pct_hover"] - 25.0) < 0.01, bad
    # the same 12 % step fails at entry (10 %) and passes at exit (20 %)
    assert _by(n.score(make(thr_step_in=0.12)), "entry")["verdict"] == "FAIL"
    assert _by(n.score(make(thr_step_out=0.12)), "exit")["verdict"] == "PASS"


def test_exit_tilt_limit():
    ok = _by(n.score(make(tilt_out=4.0)), "exit")
    assert ok["verdict"] == "PASS"
    bad = _by(n.score(make(tilt_out=6.5)), "exit")
    assert _failed(bad) == ["tilt"] and abs(bad["tilt_jump_deg"] - 6.5) < 1e-6, bad


def test_overall_verdict_and_reasons():
    r = n.score(make(thr_step_in=0.2, status_after=True))
    assert r["verdict"] == "FAIL" and len(r["reasons"]) == 2, r["reasons"]


def test_mode_id_is_detected_from_mode_active_not_hardcoded():
    r = n.score(make(mode=31, exit_to=4))
    assert r["mode_id"] == 31 and r["verdict"] == "PASS" and _by(r, "exit")["to"] == 4
    assert n.score(make(mode=31, exit_to=4), mode_id=23)["verdict"] == "NOT-COMPUTED"      # override: no edge of mode 23


def test_edge_without_active_module_is_skipped_not_scored():
    d = make()
    d["status"] = {"t": np.append(d["status"]["t"][:-1], [T_END - 3, T_END - 0.01]), "nav_state": np.array([2, 23, 2, 18, 23]),
                   "arming": np.array([2, 2, 2, 2, 1])}   # disarm fallback to 23
    r = n.score(d)
    assert len(r["edges"]) == 2 and len(r["skipped"]) == 1 and r["skipped"][0]["kind"] == "entry", r["skipped"]


def test_nan_altitude_after_entry_is_not_pass():            # S290 key-2 B1
    e = _by(n.score(make(nan_z=True)), "entry")
    assert e["verdict"] != "PASS" and "dip" in e["not_computed"] and "no_loc" in e["not_computed"], e


def test_truncated_truth_is_not_pass():                       # B1: truth ends 0.2 s after entry
    r = n.score(make(truth_end=T_IN + 0.2))
    assert _by(r, "entry")["verdict"] != "PASS" and r["verdict"] != "PASS", r["reasons"]


def test_armed_skipped_entry_is_not_pass():                   # M1: module never published after an armed entry
    d = make()
    d["indi"] = {k: v[d["indi"]["t"] > T_IN + 1.2] for k, v in d["indi"].items()}
    r = n.score(d)
    assert len(r["skipped"]) == 1 and r["verdict"] == "FAIL" and any("skipped while armed" in x for x in r["reasons"]), r


def test_tilt_jump_is_truth_window_step_q40b():             # Q40b a: 6 deg step FAIL ~6, 2 deg PASS, empty window NOT-COMPUTED (invalid)
    d = make(no_asp=True)                                    # no attitude setpoint needed any more
    d["att"] = {"t": d["att"]["t"], "q": _quat_x(np.where(d["att"]["t"] >= T_IN, 6.0, 0.0))}
    bad = _by(n.score(d), "entry")
    assert _failed(bad) == ["tilt"] and abs(bad["tilt_jump_deg"] - 6.0) < 1e-6, bad
    d["att"] = {"t": d["att"]["t"], "q": _quat_x(np.where(d["att"]["t"] >= T_IN, 2.0, 0.0))}
    ok = _by(n.score(d), "entry")
    assert "tilt" not in _failed(ok) and abs(ok["tilt_jump_deg"] - 2.0) < 1e-6, ok
    d["att"] = {"t": d["att"]["t"], "q": _quat_x(np.where(d["att"]["t"] >= T_IN, 0.0, 6.0))}   # tilt drops 6 deg at the edge: abs needed
    dn = _by(n.score(d), "entry")
    assert _failed(dn) == ["tilt"] and abs(dn["tilt_jump_deg"] - 6.0) < 1e-6, dn
    m = d["att"]["t"] < T_IN                                 # no truth sample after the edge
    d["att"] = {"t": d["att"]["t"][m], "q": d["att"]["q"][m]}
    e = _by(n.score(d), "entry")
    assert e["verdict"] == "NOT-COMPUTED" and "tilt" in e["not_computed"], e


def test_missing_topic_exit_code_3():
    real = n.load_ulog
    n.load_ulog = lambda p: (_ for _ in ()).throw(KeyError("actuator_motors"))
    import io
    import contextlib
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            assert n.main(["x.ulg"]) == 3
    finally:
        n.load_ulog = real


def test_no_indi_status_means_not_computed():
    r = n.score(make(with_indi=False))
    assert r["verdict"] == "NOT-COMPUTED" and r["edges"] == []


def test_too_few_motor_samples_is_not_computed_not_pass():
    d = make()
    keep = ~((d["motors"]["t"] >= T_IN - 0.1) & (d["motors"]["t"] < T_IN))
    d["motors"] = {"t": d["motors"]["t"][keep], "c": d["motors"]["c"][keep]}
    e = _by(n.score(d), "entry")
    assert e["verdict"] == "NOT-COMPUTED" and "thrust" in e["not_computed"], e


def test_missing_hover_is_not_computed():
    d = make()
    d["hover"] = None
    assert n.score(d)["verdict"] == "NOT-COMPUTED"
    assert n.score(d, hover=H)["verdict"] == "PASS"


def test_speed_at_entry_reported():
    assert abs(_by(n.score(make(speed_in=3.0)), "entry")["speed_mps"] - 3.0) < 1e-3
    assert abs(_by(n.score(make()), "entry")["speed_mps"]) < 1e-9


def test_cli_exit_code_and_json_lines(tmp_path=None, capsys=None):
    import io
    import contextlib
    cases = {"PASS": (make(), 0), "FAIL": (make(thr_step_in=0.3), 1), "NC": (make(with_indi=False), 2)}
    for name, (d, rc) in cases.items():
        real = n.load_ulog
        n.load_ulog = lambda p, d=d: d
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                got = n.main(["x.ulg"])
        finally:
            n.load_ulog = real
        lines = [json.loads(x) for x in buf.getvalue().splitlines()]
        assert got == rc, (name, got, buf.getvalue())
        assert "overall" in lines[-1] and (name == "NC" or sum("check" in x for x in lines) == 2)


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print(k, "ok")
