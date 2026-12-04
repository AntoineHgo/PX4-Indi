# N1 tilt jump per owner Q40b (a)

Change (indi_flight/bench/n1n4_edges.py): `_tilt_jump(att, te)` replaces the g57 `tilt_metrics` call. Tilt jump =
|mean truth tilt over [e, e+0.1 s) - mean truth tilt over [e-0.1 s, e)|, tilt = angle of the truth body z axis from vertical,
truth attitude timestamps, windows via the thrust-step helper `mean_in` / `THR_WIN`. Limit unchanged, 5 deg. Either window empty
-> NaN -> row verdict NOT-COMPUTED (the script's INVALID, never PASS). The vehicle_attitude_setpoint input is no longer used for
this criterion; `tilt_rise_peak_deg` was dropped from the row. The same function also feeds the N4 (exit) tilt criterion.

Tests (indi_flight/bench/tests/test_n1n4_edges.py): new `test_tilt_jump_is_truth_window_step_q40b` (6 deg step -> FAIL, 6.0;
2 deg step -> PASS, 2.0; 6 deg drop at the edge -> FAIL, 6.0; no truth sample after the edge -> NOT-COMPUTED). Removed the two
setpoint-based tests (`test_tilt_is_g57_error_against_setpoint`, `test_missing_setpoint_is_not_computed`), obsolete by design.

Break-check: (1) dropped abs -> the new test fails on the 6 deg drop case (jump -6.0 passes the limit); (2) swapped the post
window to [e-0.1, e) -> `test_entry_tilt_jump_limit` fails (jump 0.0). Both restored; file identical to the pre-break copy.

Run: `cd indi_flight/bench/tests && python3 test_n1n4_edges.py` -> 24 tests ok, 0 failures (pytest not installed).
Not verified: no real ulog was scored; the exit (N4) tilt row now uses the same definition, which the owner answer did not mention.
