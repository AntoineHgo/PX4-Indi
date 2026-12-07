"""Synthetic known-answer self-test of bench/g3_checks_key2_early_exit.py (key 2 early-exit wrapper).
Run: PYTHONPATH=/tmp/indi_pr_pydeps python3 indi_flight/bench/tests/test_g3_checks_key2_early_exit.py"""
import os, sys, json, tempfile, unittest
from unittest import mock
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import g3_checks_key2_early_exit as E

FS = 800.0
ONSET, EXIT = 60.0, 64.0     # window = [60, 69]

def run_json(early=True, motor_fault=False):
    tl = {"early_exit": early, "exit_t_us": int(EXIT * 1e6), "exit_reason": "rpm telemetry fault", "event_t0_us": int(58e6)}
    rj = {"scenario": "g3_lemniscate", "g3_timeline": tl, "erpm_loss": {"on_us": int(ONSET * 1e6), "off_us": int((ONSET + 2) * 1e6)}}
    if motor_fault: rj["motor_fault"] = {"event_us": int(58e6)}
    return rj

def kw_with_tilt(t_peak, tilt_deg=75.0, dur=0.5):
    """level hover 50..80 s with one tilt excursion of dur s at height tilt_deg starting at t_peak; no setpoint (excursion skipped)."""
    t = np.arange(50.0, 80.0, 1 / FS); n = len(t)
    tilt = np.zeros(n); tilt[(t >= t_peak) & (t < t_peak + dur)] = np.radians(tilt_deg)
    q = np.stack([np.cos(tilt / 2), np.sin(tilt / 2), np.zeros(n), np.zeros(n)], 1)
    return dict(t=t, q=q, pos=np.zeros((n, 3)), h=np.full(n, 3.0), gc_t=[], sp_t=None, sp_xy=None, land_t=None, position_mode=False)

class T(unittest.TestCase):
    def test_window_fields(self):
        on, ex, end, ton, src = E.exit_window(run_json())
        self.assertEqual((on, ex, end, ton), (ONSET, EXIT, EXIT + 5.0, ONSET)); self.assertEqual(list(src), ["erpm_loss"])
        on2, *_ = E.exit_window(run_json(motor_fault=True))      # plant step at event_t0 is the earlier fault
        self.assertEqual(on2, 58.0)

    def test_tilt_inside_window_fails(self):
        r = E.score_early_exit(kw_with_tilt(EXIT + 2.0), run_json(), 0.001)
        self.assertFalse(r["pass"]); self.assertFalse(r["item1_loc"]["pass"]); self.assertAlmostEqual(r["item1_loc"]["tilt_max_deg"], 75.0, 3)
        self.assertGreater(r["item1_loc"]["tilt_gt60_s"], 0.2); self.assertAlmostEqual(r["early_exit_info"]["tilt_peak_rel_exit_s"], 2.0, 1)

    def test_tilt_after_window_passes(self):
        for tp in (EXIT + 5.5, 55.0):   # after exit + 5 s, and before the fault onset
            r = E.score_early_exit(kw_with_tilt(tp), run_json(), 0.001)
            self.assertTrue(r["pass"], tp); self.assertTrue(r["item1_loc"]["pass"]); self.assertLess(r["item1_loc"]["tilt_max_deg"], 1.0)

    def test_short_spike_inside_window_passes(self):
        self.assertTrue(E.score_early_exit(kw_with_tilt(EXIT + 1.0, dur=0.1), run_json(), 0.001)["pass"])   # 0.1 s < 0.2 s

    def test_items_2_to_5_never_pass(self):
        for tp in (EXIT + 2.0, EXIT + 6.0):
            r = E.score_early_exit(kw_with_tilt(tp), run_json(), 0.001)
            for k in ("item2_oscillation", "item3_steady_state", "item4_tracking", "item5_recovery"):
                self.assertTrue(str(r[k]).startswith("NOT REACHED"), k)
            self.assertFalse(r["pass_all_items"]); self.assertTrue(r["early_exit"])
            self.assertEqual(len(r["early_exit_info"]["items_not_reached"]), 4)

    def test_drop_after_land_start_excluded(self):
        kw = kw_with_tilt(70.0, dur=0.0); kw["h"] = np.where(kw["t"] > 65.0, 0.5, 3.0)      # 2.5 m descent from t = 65 s
        r = E.score_early_exit(kw, run_json(), 0.001)
        self.assertFalse(r["pass"]); self.assertAlmostEqual(r["item1_loc"]["drop_m"], 2.5, 3)              # no land/RTL start: counts
        kw["land_t"] = 64.5                                                                                  # failsafe land starts first: outside land/RTL
        r = E.score_early_exit(kw, run_json(), 0.001)
        self.assertTrue(r["pass"]); self.assertAlmostEqual(r["item1_loc"]["drop_m"], 0.0, 3); self.assertAlmostEqual(r["item1_loc"]["drop_full_window_m"], 2.5, 3)

    def test_log_too_short_raises(self):
        kw = kw_with_tilt(70.0); kw["t"] = kw["t"][kw["t"] < 66.0]; n = len(kw["t"]); kw["q"] = kw["q"][:n]; kw["pos"] = kw["pos"][:n]; kw["h"] = kw["h"][:n]
        with self.assertRaises(ValueError): E.score_early_exit(kw, run_json(), 0.001)

    def test_non_exit_passthrough(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump(run_json(early=False), open(os.path.join(d, "run.json"), "w"))
            with mock.patch.object(E.subprocess, "run", return_value=mock.Mock(returncode=0)) as m:
                rc = E.main(["--wind", "--sag", "--out", "/x/out", d])
            self.assertEqual(rc, 0); (cmd,), _ = m.call_args
            self.assertTrue(cmd[1].endswith("g3_checks_key2.py")); self.assertEqual(cmd[2:], ["--wind", "--sag", "--out", "/x/out", d])
            self.assertEqual(E.k2.windows_from_run.__name__, "windows_from_run")   # patch restored

    def test_non_exit_window_function_unchanged(self):
        orig = mock.Mock(return_value="orig"); f = E._wrapped_windows(orig)
        self.assertEqual(f(run_json(early=False)), "orig"); orig.assert_called_once()

if __name__ == "__main__":
    unittest.main(verbosity=2)
