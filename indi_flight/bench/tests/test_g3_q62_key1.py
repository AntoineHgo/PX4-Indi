"""Self-test of key 1 (bench/g3_checks.py) for the owner amendment 2026-12-12 (Q62 T1-T3, spec results/p96_g3_amend/SPEC.md).
Synthetic truth (helpers of test_g3_q33_key1), no flights. Each test passes only with the new rule.

    PYTHONPATH=/tmp/f1_pydeps:<pytest dir> python3 -m pytest indi_flight/bench/tests/test_g3_q62_key1.py

T1  item 2 sees only [event hover start, hold end]: a sustained line before the event hover (take-off phase) or after the window end no
    longer fails item 2; a line inside the window still fails (the rule is not a blanket pass).
T1  the INDI window end is cut at the first nav_state change after the start (end of nav_state 23); PID is not.
T2  INDI item 5 part B: stale-q_d tilt does not fail B (position error and truth tilt reported); position error still fails B; PID unchanged.
T3  the 4 s / 1 s grid starts at the first truth sample of the window (grid_origin_s, first skipped window = the one at the event start).
"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g3_checks as G  # noqa: E402
from test_g3_q33_key1 import GUST, HOLD0, HOLD_DUR, T0, make, run_json  # noqa: E402

win = lambda a, b: (lambda t: np.where((t >= a) & (t < b), 1.0, 0.0))   # noqa: E731
HOLD1 = HOLD0 + HOLD_DUR


ORIG_EVALUATE = G.evaluate


def with_kw(monkeypatch, **extra):   # make() calls G.evaluate; this adds the Q62 keywords (a later call replaces an earlier one)
    monkeypatch.setattr(G, "evaluate", lambda *a, **k: ORIG_EVALUATE(*a, **{**k, **extra}))


def item2(r):
    o = r["item2_oscillation"]
    return o["pass"], {a: o[a]["sustained"] for a in "pqr"}


# ---- T1: item 2 window ------------------------------------------------------------------------------------------------------------------
def test_t1_line_before_event_hover_is_not_scored(monkeypatch):
    r_old, _ = make(burst=(4.0, 14.0, 10.0))                      # 30 Hz line on p during take-off / climb, event hover starts at 20 s
    assert not item2(r_old)[0] and item2(r_old)[1]["p"], "pre-Q62 whole-span detector must see the line"
    iw = G.windows_from_run_json(run_json(), 0.0)["item2_win"]
    assert iw == pytest.approx([T0, HOLD1])
    with_kw(monkeypatch, item2_win=iw)
    r_new, _ = make(burst=(4.0, 14.0, 10.0))
    assert item2(r_new)[0], item2(r_new)
    assert r_new["item2_window"]["start_s"] == pytest.approx(T0, abs=1e-2)


def test_t1_line_after_window_end_is_not_scored_and_line_inside_still_fails(monkeypatch):
    r_old, _ = make(burst=(70.0, 82.0, 10.0))
    assert not item2(r_old)[0]
    with_kw(monkeypatch, item2_win=[T0, 60.0])                    # window ends at 60 s: the line at 70-82 s lies after it
    r_new, _ = make(burst=(70.0, 82.0, 10.0))
    assert item2(r_new)[0] and r_new["item2_window"]["end_s"] == pytest.approx(60.0, abs=1e-2)
    r_in, _ = make(burst=(40.0, 52.0, 10.0))                      # inside the window: still sustained
    assert not item2(r_in)[0] and item2(r_in)[1]["p"]


def test_t1_window_end_stack_rule():
    w = G.windows_from_run_json({**run_json(), "stack": "indi"}, 0.0)
    assert G.q62_item2_window(w, [10.0, 70.0, 98.0]) == pytest.approx([T0, 70.0])           # INDI: cut at the end of nav_state 23
    assert G.q62_item2_window(w, [10.0, 98.0]) == pytest.approx([T0, HOLD1])                # change after the hold end: hold end binds
    wp = G.windows_from_run_json({**run_json(), "stack": "pid"}, 0.0)
    assert G.q62_item2_window(wp, [10.0, 70.0, 98.0]) == pytest.approx([T0, HOLD1])         # PID: no nav cap


# ---- T2: item 5 part B, INDI mode ---------------------------------------------------------------------------------------------------------
def late_tilt(t):    # truth tilt 4 deg during B (wind tilt, q_d stale at 0 deg); back in band at the event, so A passes
    return 4.0 * win(T0 + 5.0, T0 + 11.0)(t) + 4.0 * win(GUST + 5.0, GUST + 11.0)(t)


def test_t2_indi_b_drops_qd_tilt_pid_keeps_it(monkeypatch):
    r_pid, _ = make(tilt=late_tilt)                               # drop_qd_b False = PID and --pre-q62
    for e in r_pid["item5_recovery"]["events"]:
        assert e["pass_a"] and not e["pass_b"] and e["b_tilt_term"] == "scored" and e["b_max_tilt_truth_deg"] is None, e
    assert not r_pid["item5_recovery"]["pass"]
    with_kw(monkeypatch, drop_qd_b=True)
    r_indi, _ = make(tilt=late_tilt)
    for e in r_indi["item5_recovery"]["events"]:
        assert e["pass_a"] and e["pass_b"] and e["b_tilt_term"].startswith("dropped"), e
        assert e["b_max_tilt_truth_deg"] == pytest.approx(4.0, abs=1e-3) and e["b_max_tilt_deg"] is None and e["b_max_pos_m"] < 0.3
    assert r_indi["item5_recovery"]["pass"]


def test_t2_indi_b_still_fails_on_position(monkeypatch):
    with_kw(monkeypatch, drop_qd_b=True)
    r, _ = make(pos_err=lambda t: 0.4 * win(T0 + 7.0, T0 + 7.5)(t), tilt=late_tilt)
    e = r["item5_recovery"]["events"][0]
    assert e["pass_a"] and not e["pass_b"] and e["b_max_pos_m"] == pytest.approx(0.4) and not r["item5_recovery"]["pass"]


# ---- T3: grid origin ------------------------------------------------------------------------------------------------------------------------
def test_t3_grid_starts_at_window_start(monkeypatch):
    with_kw(monkeypatch, item2_win=[T0, HOLD1])
    r, _ = make()
    o = r["item2_window"]
    assert o["grid_origin_s"] == pytest.approx(T0, abs=1.0 / 800)
    sk = r["item2_skipped_windows"]
    assert sk[0]["start_s"] == pytest.approx(T0, abs=1.0 / 800) and "step start" in sk[0]["reason"]   # first window holds the event start
    with_kw(monkeypatch, item2_win=[T0 + 0.37, HOLD1])                                                  # follows the window start, not the airborne one
    r2, _ = make()
    assert r2["item2_window"]["grid_origin_s"] == pytest.approx(T0 + 0.37, abs=1.0 / 800)


def test_skiptol_step_start_one_sample_before_origin_skips_window0(monkeypatch):   # D-P96-K2-SKIPTOL
    with_kw(monkeypatch, item2_win=[T0 + 0.0005, HOLD1])   # origin = first truth sample >= start = T0 + 1 sample; event start T0 is 1 sample before it
    r, _ = make()
    assert r["item2_window"]["grid_origin_s"] == pytest.approx(T0 + 1.0 / 800, abs=1e-6)
    sk = r["item2_skipped_windows"]
    assert sk[0]["start_s"] == pytest.approx(T0 + 1.0 / 800, abs=1e-6) and "step start" in sk[0]["reason"]
    with_kw(monkeypatch, item2_win=[T0 + 0.0030, HOLD1])    # 3+ samples before the origin: not held, window 0 not skipped for the step
    r2, _ = make()
    assert not any(abs(w["start_s"] - (T0 + 0.0030)) < 0.01 and "step start" in w["reason"] for w in r2["item2_skipped_windows"])


# ---- T2 (a) settledness gate and (b) part A without q_d (orchestrator S439) ---------------------------------------------------------------
def test_t2a_indi_steady_lean_passes_oscillating_tilt_fails(monkeypatch):
    with_kw(monkeypatch, drop_qd_b=True)
    r, _ = make(tilt=late_tilt)                                   # steady 4 deg lean in [e + 5, e + 10]: deviation from its mean 0
    for e in r["item5_recovery"]["events"]:
        assert e["pass_b"] and e["b_max_tilt_dev_deg"] == pytest.approx(0.0, abs=1e-3), e
    osc = lambda t: (4.0 + 4.0 * np.sin(2 * np.pi * 1.0 * t)) * (win(T0 + 5.0, T0 + 11.0)(t) + win(GUST + 5.0, GUST + 11.0)(t))   # 0..8 deg, mean 4
    r, _ = make(tilt=osc)
    for e in r["item5_recovery"]["events"]:
        assert e["pass_a"] and not e["pass_b"] and not e["pass"] and e["b_max_tilt_dev_deg"] > 3.0 and e["b_max_pos_m"] < 0.3, e
    assert not r["item5_recovery"]["pass"]


def test_t2b_indi_part_a_band_is_position_only(monkeypatch):
    lean = lambda t: 4.0 * win(T0, GUST + 11.0)(t)                # stale q_d (0 deg) vs 4 deg truth lean from the event on; position stays on the hover point
    r_pid, _ = make(tilt=lean)                                    # with the q_d term: never back in band within 5 s
    assert all(not e["pass_a"] for e in r_pid["item5_recovery"]["events"]), r_pid["item5_recovery"]
    with_kw(monkeypatch, drop_qd_b=True)
    r, _ = make(tilt=lean)
    for e in r["item5_recovery"]["events"]:
        assert e["pass_a"] and e["pass_b"] and e["pass_a_with_qd"] is False and e["t_recover_s"] == pytest.approx(0.0, abs=0.01), e
    assert r["item5_recovery"]["pass"]
