# N1/N4 scorer fix (S290, after N1N4_KEY2)
Files: indi_flight/bench/n1n4_edges.py, indi_flight/bench/tests/test_n1n4_edges.py. Not committed.

- BLOCKER B1 (NaN dip / LOC on truncated truth read PASS): fixed. `_dip` returns NaN for non-finite or truncated truth (no `max(0, nan)`); `_loc` returns loc=None when tilt/low/h0 non-finite or truth ends > 0.5 s before the LOC window end; no_loc value is NaN then -> NOT-COMPUTED. A LOC actually seen in the data stays FAIL. Tests: test_nan_altitude_after_entry_is_not_pass, test_truncated_truth_is_not_pass (the first fails on the old code: dip 0, PASS).
- MAJOR M1 (skipped edge ignored): fixed. vehicle_status.arming_state loaded; only a skip with arming_state != 2 at the edge is a "disarm fallback". An armed skipped entry gives FAIL (module did not start), an armed skipped exit NOT-COMPUTED, also when no edge is scored; unknown arming counts as armed. Test: test_armed_skipped_entry_is_not_pass.
- MAJOR M2 (tilt): replaced by the G5.7 tilt error computed through g57_check.tilt_metrics (truth z vs vehicle_attitude_setpoint z, gated over [e+0.3, e+1.0], peak over [e, e+0.3) reported as tilt_rise_peak_deg). Needs vehicle_attitude_setpoint logged; no setpoint samples -> NOT-COMPUTED. Tests: test_tilt_is_g57_error_against_setpoint, test_missing_setpoint_is_not_computed.
- MINOR m3 (missing topic rc): fixed, KeyError -> NOT-COMPUTED line, exit code 3 (test_missing_topic_exit_code_3). m1, m2 (SILENCE_SKIP 50 ms), m4 (spike dilution): recorded only, not changed.
- Caveat: while the module is active the stock setpoint may be stale; the G5.7 tilt value there is the same quantity G5.7 gates, so the owner should confirm the reading for the entry window (value on S287 logs 0.19-0.53 deg).

## Tests
`python3 indi_flight/bench/tests/test_n1n4_edges.py`: all pass (27 incl. 6 new). Break-check: old n1n4_edges.py fails test_nan_altitude_after_entry_is_not_pass.

## S287 logs re-scored (n1n4_s287.md/.json overwritten), overall PASS, rc 0
Tilt (G5.7 form) N1/N4: 02_56_43 0.499/0.189, 03_01_25 0.426/0.393, 03_05_40 0.366/0.303, 03_03_36 0.530/0.339 deg. Other values unchanged (thrust step N1 0.05-0.73 %, N4 1.3-6.3 %; dip <= 0.002 m; no LOC; silence ratio 1). The 02_56_43 skipped edge 104.99 s is classified disarm_fallback (not a verdict input).
