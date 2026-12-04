ff697c0abe  hole_report mode-aware change, independent key 2 (README.md not read beforehand)

Verdict: 0 BLOCKER, 2 MAJOR, 2 MINOR. Do not use as gate evidence for indi_control_status until MAJOR-1 is fixed.

Run: self-test `python3 -I .../test_hole_report.py` ALL PASS. pyulog is in ~/.local (not visible under -I), so the tool was run
without -I on 06_38_02.ulg: nav 23 -> OVERALL PASS (1 window 40.0 s, stock topics excluded, indi_control_status 100 Hz 0 holes);
`--indi-nav-state -1` -> FAIL on torque/local_position setpoint (39.98 s holes) and its JSON is byte-identical to the
parent commit's tool output (cmp). Option off / no windows: unchanged (no new keys, rows, thresholds).

MAJOR-1 hole_report.py:206-212. indi_control_status is scanned only on samples inside [lo,hi], so the silence at the window
edges is never measured. Probes (synthetic, 20 s window): status absent from 15 s after entry through exit and beyond -> PASS
(a module that dies mid-mode is not caught); status absent for the first 15 s of the window -> PASS. Only a gap bounded by
samples on both sides inside the window is found (dies and resumes at hi: FAIL). Fix: also count lo->first sample and
last sample->hi as gaps (or seed the segment with the sample before lo / after hi).
MAJOR-2 hole_report.py:208-213. Per window, a window with <3 status samples is skipped (find_gaps returns nan) and
the row only fails if ALL windows are skipped, so one fully silent window among several passes. Fix: a window with
< 3 samples (or none) must fail.

MINOR-1 hole_report.py:136-137 / 39. Padding 100 ms on each side hides a real stock-topic hole outside the mode that
adjoins the window: a stock hole starting 80 ms before entry (or ending 80 ms after exit) -> PASS (probe); 150 ms -> FAIL.
Loop topics are not affected (actuator_motors, vehicle_angular_velocity, sim topics are not in STOCK_SETPOINT_TOPICS, line 39;
a 20 ms actuator_motors hole inside the window -> FAIL, probe). Also window edges come from the vehicle_status sample times,
so a late-logged exit extends the hidden range. Consider padding only the entry side by a measured transition, or ~1 period.
MINOR-2 hole_report.py:264,268,302. indi_control_status now enters `topics` even with the option off, so a log holding only
that topic no longer prints "no known topics" (rc 2 -> analysed). Cosmetic. Also NaN median_ms in the missing-topic row is
written as bare NaN in the JSON (non-strict JSON).

Window detection (118-133): edges, two windows, unsorted stamps, log starting in the mode (lo clipped to t_min at 144),
last window closed at t_end (loop-topic end, status topic excluded at 268) all behave as specified (probes).
Rate from own median (208) is per window, pooled by median (215): fine.

Self-test adequacy (test_hole_report.py:~254-280): S289a (silence inside), a2, b (hole outside), c (100 ms status hole
mid-window), e (absent), f, g exist. Gaps: no test for the padding limits (a/b place cuts 100 ms inside / 5 s outside, so the
pad constant and `_inside` could be widened to seconds without failing; b would only fail at pad >= 5 s), none for a loop topic
hole inside the window (excluding actuator_motors would pass all tests), none for edge silence of the status topic
(MAJOR-1 passes the tests), none for a two-window or log-starting-in-mode case, S289g covers only two edge cases.

## Targeted re-check (MAJOR-1, MAJOR-2)
Commit d38446cb6c, `python3 -I indi_flight/bench/tests/test_hole_report.py`: ALL PASS (S289h-p).
- MAJOR-1 CLOSED: hole_report.py:221-226 adds window-edge gaps (lo..first, last..hi); death mid-window (S289h) and late start >250 ms (S289i, S289k) FAIL, 150 ms passes (S289j).
- MAJOR-2 CLOSED: windows with <3 samples are no longer dropped; a long one gets an edge gap (221) and FAILs (S289l); only too-short windows (<3 periods, :215) are skipped and reported, all-short FAILs (S289p).
- Start allowance only on t==lo of INDI_TOPIC (:223); end edge gets none; stock/loop topics untouched (S289n, S289o).
- Residual: end edge threshold is 1.5 periods, so a window end >1.5 periods after the last sample (jitter) would false-FAIL; not hit by the tests or S287/S289 logs. A 0-sample window shorter than 1.5 periods+250 ms (but >=3 periods) passes silently (MINOR).
