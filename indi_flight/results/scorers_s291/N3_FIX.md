# N3 scorer fixes after second-key review (N3_KEY2.md)

Files: indi_flight/bench/n3_stale_hold.py, indi_flight/bench/tests/test_n3_stale_hold.py. Nothing flown, built or committed.

| finding | status | change |
|---|---|---|
| F-1 BLOCKER | fixed | `status_events` drops a 0->1 edge if the previous status sample is more than STATUS_GAP_S (0.5 s) earlier (mode re-entry), or if no trajectory_setpoint lies in the FRESH_WINDOW_S (200 ms + ENTRY_LIMIT_S + 1 s = 2.2 s) before the edge. Rejected edges are printed in the notes. New test `test_reentry_after_gap_is_not_an_event` (two entries in one log, second at 25 s, last setpoint 10 s). Note: a real late engagement beyond about 2.2 s after the last setpoint is now "no event" (log INVALID), not FAIL. |
| F-2 MAJOR | fixed | pass condition `hold_rms` = 3-D RMS over the full window [t_stale, end] <= 0.3 m. RMS from t+5 s kept as reported-only (`settled_rms_3d_m`). Window shorter than MIN_WIN_S (7 s) stays INVALID. |
| F-3 MAJOR | fixed | excursion (1 m) and yaw (5 deg) removed from the checks; values stay in the table, and `advisory_exceeded` lists them. `test_yaw_fail` became `test_yaw_drift_is_reported_only` (PASS plus advisory). Drift and creep tests now fail on `hold_rms`. |
| F-4 MAJOR | fixed (doc only) | docstring and markdown line: truth must be logged at full rate (>= 50 Hz, P6 harness requirement), else INVALID. No code change. |
| F-5 MINOR | fixed | engage delay < -0.02 s -> INVALID ("marker before the staleness limit"); test `test_early_marker_is_invalid`. |
| F-6 MINOR | fixed | non-finite truth in the window -> INVALID (`test_nan_truth_is_invalid`); verdict order FAIL > INVALID > PASS per event and per log (`test_fail_not_hidden_by_invalid`). |
| F-7 MINOR | fixed | docstring states the reference-time uncertainty (about 20-30 ms). |
| F-10 MINOR | fixed | the short-window INVALID text now carries the window length and `end_why`. |
| F-8 MINOR | deferred | `ref_at` / `t_ref` test hook stays; missing tests not added: truth at 20/10 Hz, status without mode_active, vehicle_status absent, negative-side yaw wrap. |
| F-9 MINOR | deferred | window end by nav_state from the 2 Hz vehicle_status log; status-gap window end not implemented. |

## Tests
Host python3: `python3 indi_flight/bench/tests/test_n3_stale_hold.py`: 17 tests (13 before, 4 new, 1 renamed), all OK.

## Break-check (F-1)
Replaced the filter condition `if not (gap_ok and fresh_ok):` with `if False:`: 1 failure of 17 (`test_reentry_after_gap_is_not_an_event`). Restored, 17 OK.

## S289 probe re-run
Log results/pr_control_setpoint_probe_s289/flight/rootfs/fs/log/2026-12-04/06_38_02.ulg; overwrote n3_probe_s289.md and .json. PASS, 1 event, t_stale 82.707 s, engage delay 0.002 s, hold RMS (full window) 0.040 m, RMS from t+5 s 0.047 m, max horizontal 0.030 m, yaw 0.03 deg, tilt 0.4 deg (limit 50), window 9.86 s. Same event as before; the probe stays hover-only (speed 0.02 m/s).
