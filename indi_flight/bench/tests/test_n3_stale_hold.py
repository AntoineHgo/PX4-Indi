#!/usr/bin/env python3
"""Self-test of bench/n3_stale_hold.py (S291). Run: python3 indi_flight/bench/tests/test_n3_stale_hold.py
Synthetic logs (topic dicts exactly as pyulog gives them) with known answers: hover hold pass, moving at 1 m/s braking pass
with analytic overshoot, drift fail, yaw fail, tilt fail, late engagement fail, missing truth -> INVALID, short window ->
INVALID, entry-capture flag only -> no event -> INVALID, no status topic -> sp_gap marker gives the same instant."""
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import n3_stale_hold as N  # noqa: E402

T_LAST = 10.0                  # last fresh trajectory_setpoint [s]; stale at T_LAST + 0.2
T_STALE = T_LAST + 0.2
XREF = np.array([5.0, 2.0, -3.0])
PARAMS = {"MPC_TILTMAX_AIR": 45.0}


def quat(yaw, tilt_deg=0.0):
    """q = qz(yaw) * qx(tilt), w x y z, (N,4)."""
    yaw = np.asarray(yaw, float)
    th = np.radians(tilt_deg) * np.ones_like(yaw)
    cz, sz, cx, sx = np.cos(yaw / 2), np.sin(yaw / 2), np.cos(th / 2), np.sin(th / 2)
    return np.stack([cz * cx, cz * sx, sz * sx, sz * cx], 1)


def build(pos_fun, yaw_fun=None, tilt_fun=None, t_end=30.0, flag_delay=0.0, truth=True, att=True, status=True, entry_only=False,
          fresh_resume=None):
    """pos_fun(t) -> (N,3) truth NED, yaw_fun(t) rad, tilt_fun(t) deg.  Truth 250 Hz, status 100 Hz, setpoints 10 Hz to T_LAST."""
    tt = np.arange(0.0, t_end, 0.004)
    p = pos_fun(tt)
    v = np.gradient(p, tt, axis=0)
    us = lambda x: (np.asarray(x) * 1e6).astype(np.int64)
    T = {}
    if truth:
        T["vehicle_local_position_groundtruth"] = {"timestamp": us(tt), "timestamp_sample": us(tt), "x": p[:, 0], "y": p[:, 1],
                                                   "z": p[:, 2], "vx": v[:, 0], "vy": v[:, 1], "vz": v[:, 2]}
    if att:
        yaw = np.full_like(tt, 0.5) if yaw_fun is None else yaw_fun(tt)
        tilt = np.zeros_like(tt) if tilt_fun is None else tilt_fun(tt)
        q = quat(yaw, tilt)
        T["vehicle_attitude_groundtruth"] = {"timestamp": us(tt), "timestamp_sample": us(tt),
                                             **{f"q[{i}]": q[:, i] for i in range(4)}}
    spt = np.arange(2.0, T_LAST + 1e-9, 0.1)
    if fresh_resume is not None:
        spt = np.concatenate([spt, [fresh_resume]])
    T["trajectory_setpoint"] = {"timestamp": us(spt)}
    ts = np.arange(0.0, t_end, 0.01)
    hold = (ts >= T_STALE + flag_delay).astype(int)
    if fresh_resume is not None:
        hold[ts >= fresh_resume] = 0
    hold[ts < 2.0] = 1                       # entry capture: flag 1 until the first fresh setpoint, not an event
    if entry_only:
        hold[:] = 1
    if status:
        T["indi_control_status"] = {"timestamp": us(ts), "timestamp_sample": us(ts), "setpoint_hold": hold,
                                    "mode_active": np.ones_like(hold)}
    T["vehicle_status"] = {"timestamp": us(np.array([0.0, 1.0])), "nav_state": np.array([2, 23])}
    return T


def hover(t, dev=None):
    p = np.tile(XREF, (len(t), 1))
    return p if dev is None else p + dev(t)


def score(T, **kw):
    return N.analyse(T, PARAMS, [], **kw)


class N3Test(unittest.TestCase):
    def test_hover_hold_passes(self):
        # sits at the captured point with 3 cm / 0.2 deg wobble; reference yaw 179.5 deg crosses the +-180 wrap
        wob = lambda t: 0.03 * np.sin(2 * np.pi * 0.7 * t)[:, None] * np.array([1.0, 0.5, 0.2])
        T = build(lambda t: hover(t, wob), yaw_fun=lambda t: np.radians(179.5 + 0.8 * np.sin(2 * np.pi * 0.5 * t)))
        r = score(T)
        e = r["events"][0]
        self.assertEqual(len(r["events"]), 1, "entry-capture flag must not be an event")
        self.assertEqual(r["verdict"], "PASS", e)
        self.assertEqual(e["marker"], "status")
        self.assertAlmostEqual(e["t_stale"], T_STALE, delta=0.011)
        self.assertAlmostEqual(e["marker_minus_expected_s"], 0.0, delta=0.011)
        self.assertLess(e["max_horiz_dev_m"], 0.0675)     # wobble 3 cm x (1, 0.5): at most 2 x 3 cm about a mid-wobble reference
        self.assertLess(e["max_yaw_dev_deg"], 1.7)       # 0.8 deg amplitude, reference taken mid-wobble
        self.assertGreater(e["win_s"], 14.9)
        self.assertEqual(e["end_why"], "15 s")

    def test_moving_1ms_braking_passes_with_analytic_overshoot(self):
        # straight line at 1 m/s (north) to the stale instant, then x - xref = v0 (t-ts) exp(-w (t-ts)), w = 2: peak v0/(w e) at 1/w
        v0, w = 1.0, 2.0

        def pos(t):
            tau = t - T_STALE
            dx = np.where(tau < 0, v0 * tau, v0 * tau * np.exp(-w * np.clip(tau, 0, None)))
            return XREF + np.stack([dx, 0 * dx, 0 * dx], 1)
        r = score(build(pos))
        e = r["events"][0]
        self.assertEqual(r["verdict"], "PASS", e)
        np.testing.assert_allclose(e["ref_pos_ned"], XREF, atol=2e-3)          # reference = truth AT the stale instant
        self.assertAlmostEqual(e["speed_stale_m_s"], 1.0, delta=0.01)
        self.assertAlmostEqual(e["max_horiz_dev_m"], v0 / (w * np.e), delta=0.004)
        self.assertAlmostEqual(e["t_max_dev_s"], 1 / w, delta=0.02)
        self.assertAlmostEqual(e["hold_rms_3d_m"], 0.0456, delta=0.004)     # sqrt(v0^2 / (4 w)^... = integral tau^2 e^-4tau / 15 s)
        self.assertLess(e["settled_rms_3d_m"], 1e-3)
        self.assertTrue(0.3 < e["t_speed_below_s"] < 0.5, e["t_speed_below_s"])  # (1-2t) e^-2t = 0.1 near t = 0.39
        self.assertLess(e["settled_speed_max_m_s"], 1e-3)

    def test_drift_fails(self):
        r = score(build(lambda t: hover(t, lambda tt: np.where(tt > T_STALE, 0.12 * (tt - T_STALE), 0.0)[:, None] * np.array([1.0, 0, 0]))))
        e = r["events"][0]
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("excursion_1m", e["advisory_exceeded"])     # 0.12 m/s * 15 s = 1.8 m, reported only
        self.assertFalse(e["checks"]["hold_rms"]["ok"])
        self.assertTrue(e["checks"]["tilt"]["ok"])

    def test_slow_creep_fails_on_hold_rms(self):
        # 0.05 m/s: max 0.75 m (< 1 m, no advisory), full-window RMS 0.43 m (> 0.3 m)
        r = score(build(lambda t: hover(t, lambda tt: np.where(tt > T_STALE, 0.05 * (tt - T_STALE), 0.0)[:, None] * np.array([0, 1.0, 0]))))
        e = r["events"][0]
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(e["advisory_exceeded"], [])
        self.assertFalse(e["checks"]["hold_rms"]["ok"])

    def test_yaw_drift_is_reported_only(self):
        # yaw walks 0.8 deg/s after the stale instant: 12 deg at the end of the window, position perfect
        r = score(build(hover, yaw_fun=lambda t: 0.5 + np.radians(0.8) * np.clip(t - T_STALE, 0, None)))
        e = r["events"][0]
        self.assertEqual(r["verdict"], "PASS")
        self.assertIn("yaw_5deg", e["advisory_exceeded"])
        self.assertAlmostEqual(e["max_yaw_dev_deg"], 0.8 * 15.0, delta=0.2)

    def test_tilt_fail(self):
        r = score(build(hover, tilt_fun=lambda t: np.where(t > T_STALE + 1.0, 52.0, 0.0)))     # MPC_TILTMAX_AIR 45 + 5 = 50
        e = r["events"][0]
        self.assertEqual(r["verdict"], "FAIL")
        self.assertFalse(e["checks"]["tilt"]["ok"])
        self.assertAlmostEqual(e["tilt_limit_deg"], 50.0)

    def test_late_engagement_fails(self):
        r = score(build(hover, flag_delay=1.5))
        e = r["events"][0]
        self.assertEqual(r["verdict"], "FAIL")
        self.assertAlmostEqual(e["engage_delay_s"], 1.5, delta=0.011)
        self.assertFalse(e["checks"]["engaged"]["ok"])

    def test_missing_truth_is_invalid_not_pass(self):
        r = score(build(hover, truth=False))
        self.assertEqual(r["verdict"], "INVALID")
        self.assertNotEqual(r["events"][0]["verdict"], "PASS")
        r = score(build(hover, att=False))
        self.assertEqual(r["verdict"], "INVALID")

    def test_short_window_is_invalid(self):
        r = score(build(hover, t_end=T_STALE + 4.0))      # only 4 s after the stale instant, settle needs 5 s + 2 s
        self.assertEqual(r["verdict"], "INVALID")
        self.assertEqual(r["events"][0]["end_why"], "end of truth log")

    def test_reentry_after_gap_is_not_an_event(self):
        # two mode entries in one log: the second starts at 25 s (flag 1 = entry capture) long after the last setpoint (10 s)
        T = build(hover, t_end=40.0)
        st = T["indi_control_status"]
        ts = st["timestamp"] * 1e-6
        keep = ~((ts >= 15.0) & (ts < 25.0))
        hold = st["setpoint_hold"].copy()
        hold[(ts >= 14.9) & (ts < 15.0)] = 0
        T["indi_control_status"] = {k: (hold if k == "setpoint_hold" else v)[keep] for k, v in st.items()}
        r = score(T)
        self.assertEqual([round(e["t_stale"], 1) for e in r["events"]], [T_STALE], r["notes"])
        self.assertTrue(any("entry capture" in n for n in r["notes"]), r["notes"])

    def test_early_marker_is_invalid(self):
        r = score(build(hover, flag_delay=-0.2))
        self.assertEqual(r["verdict"], "INVALID")

    def test_nan_truth_is_invalid(self):
        T = build(hover)
        T["vehicle_local_position_groundtruth"]["x"][int(12.0 / 0.004)] = np.nan
        self.assertEqual(score(T)["verdict"], "INVALID")

    def test_fail_not_hidden_by_invalid(self):
        r = N.analyse(build(hover, flag_delay=1.5), {}, [])      # no MPC_TILTMAX_AIR -> INVALID reason, late engagement -> FAIL
        self.assertTrue(r["events"][0]["invalid"])
        self.assertEqual(r["verdict"], "FAIL")

    def test_no_event_is_invalid(self):
        self.assertEqual(score(build(hover, entry_only=True))["verdict"], "INVALID")

    def test_sp_gap_fallback_matches_status_marker(self):
        a = score(build(hover))["events"][0]
        b = score(build(hover, status=False))
        self.assertEqual(b["marker"], "sp_gap")
        self.assertEqual(b["verdict"], "PASS")
        self.assertAlmostEqual(b["events"][0]["t_stale"], T_STALE, delta=1e-9)
        self.assertAlmostEqual(b["events"][0]["t_stale"], a["t_stale"], delta=0.011)

    def test_fresh_setpoint_ends_window(self):
        r = score(build(hover, fresh_resume=T_STALE + 9.0))
        e = r["events"][0]
        self.assertEqual(e["end_why"], "setpoint_hold fell")
        self.assertAlmostEqual(e["win_s"], 9.0, delta=0.02)
        self.assertEqual(r["verdict"], "PASS")

    def test_break_check_hook_reference_at_last_setpoint(self):
        # reference taken at the last setpoint (0.2 s early) of a moving vehicle shifts the reference by 0.2 m
        v0, w = 1.0, 2.0
        pos = lambda t: XREF + np.stack([np.where(t < T_STALE, v0 * (t - T_STALE), v0 * (t - T_STALE) * np.exp(-w * np.clip(t - T_STALE, 0, None))), 0 * t, 0 * t], 1)
        good = score(build(pos))["events"][0]
        bad = score(build(pos), ref_at="last_sp")["events"][0]
        self.assertAlmostEqual(good["settled_rms_3d_m"], 0.0, delta=1e-3)
        self.assertAlmostEqual(bad["settled_rms_3d_m"], 0.2, delta=0.01)


if __name__ == "__main__":
    unittest.main(verbosity=2)
