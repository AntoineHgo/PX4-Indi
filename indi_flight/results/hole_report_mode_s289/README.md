# hole_report.py INDI-mode awareness (S289)

Changed: bench/hole_report.py, bench/tests/test_hole_report.py.
- INDI windows = intervals with vehicle_status.nav_state == 23 (CLI `--indi-nav-state N`, default 23, -1 disables). A state holds until the next status sample.
- vehicle_torque_setpoint and vehicle_local_position_setpoint: gaps lying inside a window (widened by 100 ms) are excluded from holes, missing count and the count cross-check; the excluded duration is `excluded_s` on their rows.
  vehicle_rates/attitude/thrust_setpoint are not checked by the tool, so unchanged.
- indi_control_status is added as a controller-class row, scanned only inside the windows (same 1.5x median / 10 ms excess rules); absent or <3 samples in a window = FAIL.
- New JSON key `indi_windows` (count, duration_s, excluded_topics, checked_topic) and a text line, only when a window exists. Thresholds unchanged.
- Without windows (or `--indi-nav-state -1`) text and JSON are byte-identical to HEAD (checked with cmp on the S289 probe log).
- Logged rate of indi_control_status is 100 Hz (median 10 ms) in the S289 probe, not 50 ms; the checker uses the topic's own median so it does not matter.

Tests: `python3 -I indi_flight/bench/tests/test_hole_report.py` -> ALL PASS (new cases S289a-g: a stock silent only in window PASS, a-bis same without window FAIL, b stock hole outside FAIL, c indi_control_status 100 ms hole in window FAIL, d keys, e absent FAIL, f no-window keys, g window parsing).
Break-check: disabling the exclusion (`if False and name in STOCK_SETPOINT_TOPICS`) -> S289a FAIL (only it); restored, ALL PASS.

Real logs (host pyulog):
- S287 pre-test 02_56_43.ulg (flight/rootfs/fs/log/2026-12-04): OVERALL PASS (was FAIL). 2 windows, 37.6 s; torque 5 holes 0.011 %, actuator_motors 3, angular_velocity 4, indi_control_status 0 holes.
- S289 probe 06_38_02.ulg: OVERALL PASS. 1 window, 40.0 s; sim 3 holes 0.0055 %, controller 9 holes 0.022 % (max 3.75 ms), indi_control_status 0 holes.
- results/pr_control_pretest_s287/03_03_34.ulg: 0 s log, not assessable (FAIL, as before; no sim topics). flight2 logs not re-run.

Unverified: nav_state 23 is assumed constant across builds (not derived from the mode registration); the 100 ms edge pad is a choice; a stock-topic hole that spans a window boundary by more than 100 ms is still counted.

## Fix pass (MAJOR-1, MAJOR-2)
- MAJOR-1: per window, silence from window start to the first indi_control_status sample and from the last sample to window end is now a gap (same 1.5x median / 10 ms excess rules). Only the window start has an allowance, `INDI_START_US` = 250 ms: the topic is first published on mode entry (no sample before it in either real log) and the first logged sample came 41 ms (S287) and 171 ms (S289 probe) after entry.
- MAJOR-2: period reference = median over windows with >= 3 samples. A window shorter than `INDI_MIN_WIN_PERIODS` (3) periods is skipped and reported (`skipped_short_windows` on the row); a longer window with 0..2 samples is a FAIL. No reference at all, or only short windows = FAIL.
- MINOR-2 (restored): indi_control_status is loaded only when window detection is on, so "no known topics" behaves as before with `--indi-nav-state -1`. Other MINORs (padding hides a stock hole within 100 ms of a window, NaN in JSON) are NOT fixed; padding and loop-topic regressions are now tests (S289n, S289o); edge silence tests S289h-m, p.
- Break-checks: edge gaps disabled -> S289h, i, k, l FAIL; windows with < 3 samples skipped -> S289l FAIL; restored, ALL PASS.
- Real logs: S289 probe 06_38_02.ulg OVERALL PASS. S287 02_56_43.ulg now OVERALL FAIL: its 2nd window (104.99-107.65 s, 2.66 s at the log end) holds no indi_control_status sample at all (status ends at 97.13 s); the old tool skipped it. A real silence in the mode, not an artefact of the fix; not waived.
- `--indi-nav-state -1`: text and JSON byte-identical to the tool at ff697c0abe^ on both logs.
