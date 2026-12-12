"""Q62 T1-T3 self-tests of the second key (bench/g3_checks_key2.py), written from results/p96_g3_amend/SPEC.md alone.
Synthetic data with a known answer. Scenario times as test_g3_q33_key2.py: event hover t0 = 23 s (= t_a), gust 35 s, hold end 111 s.
T1: item 2 (p, q, r) only on [event_t0, hold end] (indi: also the first nav_state change after event_t0). T3: grid origin = the first truth
sample at or after t_a. T2: stack indi, item 5 drops the tilt-vs-q_d term (A band and B), truth tilt gated as settledness (3 deg about the
window mean). `pre_q62=True` restores the old rules.
Break-checks: KEY2_BREAK=t1 (airborne span enters item 2), t3 (grid phase 0.75 s late), t2 (tilt vs q_d kept), t2settle (settledness off):
the tests tagged below must then fail (indi_flight/results/p96_g3_amend/README_KEY2.md).
Run: PYTHONPATH=... PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q test_g3_q62_key2.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import g3_checks_key2 as K
from test_g3_checks_key2_s226 import build, box
from test_g3_q33_key2 import rj_q33, dx, tilt, T0, GUST, H1

FS = K.FS


def rj_stack(stack, main="traj", mode=None):
    rj = rj_q33(main, mode)
    if stack: rj["stack"] = stack
    return rj


def burst(a, b, amp=20.0, hz=30.0, axis=0):
    def f(t):
        d = np.zeros((len(t), 3)); m = (t >= a) & (t < b); d[m, axis] = amp * np.sin(2 * np.pi * hz * t[m]); return d
    return f


def item2(stack="indi", bursts=(), **kw):
    fs = list(bursts)
    r = build(rj_stack(stack), "position", drate=lambda t: sum(f(t) for f in fs), **kw)["item2_oscillation"]
    return r


# ---------------------------------------------------------------- T1: window
def test_t1_takeoff_phase_burst_not_scored_both_stacks():   # break-check t1: must fail
    for st in ("indi", "pid"):
        r = item2(st, [burst(6.0, 20.0)])
        assert r["pass"] and not r["rates"]["p"]["sustained"], st
        assert r["window_s"] == [T0, H1]
    assert not item2("indi", [burst(6.0, 20.0)], pre_q62=True)["pass"]   # old rule: the airborne span includes it


def test_t1_burst_after_hold_end_not_scored():   # break-check t1: must fail
    for st in ("indi", "pid"):
        assert item2(st, [burst(H1 + 1.0, H1 + 8.0)])["pass"], st
    assert not item2("indi", [burst(H1 + 1.0, H1 + 8.0)], pre_q62=True)["pass"]


def test_t1_burst_inside_window_still_flagged_and_fields():
    for st in ("indi", "pid"):
        r = item2(st, [burst(60.0, 75.0, axis=1)])
        assert not r["pass"] and r["rates"]["q"]["sustained"] and not r["rates"]["p"]["sustained"], st
        assert abs(r["rates"]["q"]["line_hz"] - 30.0) < 0.5 and r["lines"]["q"]["sustained"]
        assert r["window_s"] == [T0, H1] and r["grid_origin_s"] == T0 and r["n_windows"] == 85 and r["nav_cap_s"] is None
        assert not item2(st, [burst(60.0, 75.0, axis=1)], pre_q62=True)["pass"]


def test_t1_indi_window_ends_at_first_nav_change_pid_does_not():   # break-check t1: must fail
    b = [burst(70.0, 85.0)]
    ri = item2("indi", b, nav_t=[60.0]); rp = item2("pid", b, nav_t=[60.0]); rn = item2(None, b, nav_t=[60.0])
    assert ri["pass"] and ri["nav_cap_s"] == 60.0 and ri["window_s"] == [T0, 60.0]
    assert not rp["pass"] and rp["window_s"] == [T0, H1] and not rn["pass"]       # PID (and no stack): no nav cap
    assert item2("indi", b, nav_t=[10.0])["window_s"] == [T0, H1]               # a change before t_a does not cap
    assert item2("indi", [burst(70.0, 85.0)], nav_t=[10.0])["pass"] is False


def test_t1_nav_skip_stays_on_inside_window():
    # nav change at 50 s (pid, no cap): windows overlapping [50, 53) are skipped; a burst only in 49..52 is not flagged, a burst 56..70 is
    r = item2("pid", [burst(49.0, 52.0)], nav_t=[50.0])
    assert r["pass"] and any("nav_state" in x["reason"] for x in r["skipped_windows"])
    assert not item2("pid", [burst(56.0, 70.0)], nav_t=[50.0])["pass"]


# ---------------------------------------------------------------- T3: grid origin = first truth sample at/after t_a
def test_t3_grid_phase_decides_a_3s_burst():   # break-check t3: both asserts flip
    on = item2("indi", [burst(40.75, 43.75, amp=10.0)])      # windows start at 23 + k: 3 consecutive windows see the burst
    off = item2("indi", [burst(40.0, 43.0, amp=10.0)])       # same burst length, other phase: no 3 flagged windows in a row
    assert on["rates"]["p"]["sustained"] and not on["pass"]
    assert not off["rates"]["p"]["sustained"] and off["pass"]


def test_t3_origin_is_first_sample_at_or_after_ta_and_first_window_skipped():
    t = np.arange(0, 120, 1 / FS); w = np.radians(np.random.default_rng(2).normal(0, 0.5, (len(t), 3)))
    res, info = K.osc_rates_q62(t, w, 23.0004, 111.0, (), (23.0004,))
    assert abs(info["grid_origin_s"] - 23.00125) < 1e-9 and info["n_samples"] == int(round((111.0 - 23.00125) * FS)) + 1
    assert res["p"]["skipped_windows"][0]["start_s"] == info["grid_origin_s"]     # the first window holds t_a (step start) although it starts 0.85 ms later
    assert abs(info["fs_hz"] - FS) < 1e-6
    res0, info0 = K.osc_rates_q62(t, w, 23.0, 111.0, (), (23.0,))
    assert info0["grid_origin_s"] == 23.0 and info0["n_windows"] == 85            # k = 0 .. 83: t_k + 4 <= 111


def test_t3_airborne_height_does_not_enter_item2():
    # first truth sample above the airborne height is ~1 s; origin must still be t_a = 23 s (grid at 23 + k, not 0.x + k)
    r = item2("indi", [])
    assert r["grid_origin_s"] == T0 and r["airborne_span_s"][0] < 5.0


# ---------------------------------------------------------------- T2: item 5 for stack indi
def ev(stack, mode="position", pre=False, **kw):
    rj = rj_stack(stack, "traj" if mode == "position" else "stick", "stabilized" if mode == "attitude" else None)
    r = build(rj, mode, pre_q62=pre, **kw)
    return r, r["item5_recovery"]["events"][0]


def test_t2_steady_wind_lean_passes_indi_fails_pid_and_old():   # break-check t2: must fail
    lean = dict(dtilt=lambda t: np.full(len(t), 4.0))      # 4 deg lean all the time, stale q_d = level
    r, e = ev("indi", **lean)
    assert e["pass"] and e["pass_a"] and e["pass_b"] and e["q62_indi_rule"] and e["b_tilt_settled"]
    assert 3.99 < e["b_truth_tilt_max_deg"] < 4.01 and e["b_tilt_dev_max_deg"] < 0.01 and e["b_max_pos_err_m"] < 0.05
    assert e["pass_a_with_qd"] is None and e["a_changed_by_dropping_qd"] is True   # old band: never within 3 deg of q_d, A fails
    for st, pre in (("pid", False), (None, False), ("indi", True)):
        r, e = ev(st, pre=pre, **lean)
        assert not e["pass"] and not e.get("pass_b", False) and not r["item5_recovery"]["pass"], (st, pre)
        assert not e.get("q62_indi_rule", False)


def test_t2_unsettled_tilt_fails_b_indi():   # break-check t2settle: must fail
    osc = dict(dtilt=lambda t: 2.0 + np.where((t >= T0 + 5.5) & (t < T0 + 9.5), 3.5 * np.sin(2 * np.pi * 1.0 * t), 0.0))
    r, e = ev("indi", **osc)
    assert not e["pass_b"] and not e["b_tilt_settled"] and e["b_tilt_dev_max_deg"] > 3.0 and e["b_max_pos_err_m"] < 0.05
    assert not e["pass"]


def test_t2_settledness_limit_is_3_deg_about_window_mean():
    # +-2.9 deg square wave about a 3 deg lean: settled; a single 3.4 deg excursion about the mean: not
    ok = dict(dtilt=lambda t: 3.0 + np.where((t >= T0 + 5.0) & (t < T0 + 10.0), 2.9 * np.sign(np.sin(2 * np.pi * 2 * t)), 0.0))
    assert ev("indi", **ok)[1]["b_tilt_settled"]
    bad = dict(dtilt=lambda t: 3.0 + box(t, T0 + 7.0, T0 + 7.2, 3.6))
    e = ev("indi", **bad)[1]
    assert not e["b_tilt_settled"] and 3.0 < e["b_tilt_dev_max_deg"] < 3.7


def test_t2_position_term_kept_for_indi():
    r, e = ev("indi", dpos=dx(T0 + 6.0, T0 + 7.0, 0.5))
    assert e["pass_a"] and not e["pass_b"] and not e["pass"] and 0.45 < e["b_max_pos_err_m"] < 0.55 and e["b_tilt_settled"]
    e = ev("indi", dpos=dx(T0 + 4.9, T0 + 5.0, 0.5))[1]              # before the B window (5 s): B clean; A sees it
    assert e["pass_b"]


def test_t2_part_a_band_drops_qd_and_reports_change():   # break-check t2: must fail
    # truth tilt 4 deg for the first 8 s after the event, then level: old band returns at 8 s (A fails), new band (position only) at 0 s
    r, e = ev("indi", dtilt=tilt(T0, T0 + 8.0, 4.0))
    assert e["pass_a"] and e["t_back_s"] < 0.1 and e["pass_a_with_qd"] is False and e["a_changed_by_dropping_qd"] is True
    assert e["t_back_with_qd_s"] > 7.9 and e["b_truth_tilt_max_deg"] > 3.99
    r, e = ev("indi", dpos=dx(T0, T0 + 3, 1.0))                        # no q_d involvement: A unchanged
    assert e["pass_a"] and e["pass_a_with_qd"] is True and e["a_changed_by_dropping_qd"] is False


def test_t2_pid_and_attitude_mode_unchanged():
    # PID: identical to Q34 (tilt 4 deg at +7 s fails B); indi in attitude mode (no position reference): old rule
    r, e = ev("pid", dtilt=tilt(T0 + 6.5, T0 + 7.5, 4.0))
    assert e["pass_a"] and not e["pass_b"] and 3.9 < e["b_max_att_err_deg"] < 4.1 and e["b_truth_tilt_max_deg"] > 3.9
    r, e = ev("indi", "attitude", dtilt=lambda t: np.full(len(t), 4.0))
    assert not e["pass"] and not e.get("q62_indi_rule", False)


def test_pre_q62_flag_restores_old_item5_fields():
    r, e = ev("indi", pre=True, dtilt=tilt(T0, T0 + 3.0, 6.0))
    assert "q62_indi_rule" not in e and "b_truth_tilt_max_deg" not in e and e["pass"]
    assert "window_s" not in r["item2_oscillation"] and "stack" not in r["windows"]
