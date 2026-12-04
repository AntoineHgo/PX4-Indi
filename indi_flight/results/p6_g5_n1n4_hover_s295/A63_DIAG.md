# A-63 diagnosis: hole_report count-disagree on vehicle_local_position_setpoint, seed 2 (S295)

Verdict: reporter rule defect (rate estimate), NOT a data defect. No gap, no duplicate stamp, no sample missing.

## 1. The rule (indi_flight/bench/hole_report.py:188-200, count_missing 95-105)
- gm = sum of gap-based missing (find_gaps, non-logger gaps). cm = round(span/median)+1-n, minus the missing of the
  excluded gaps (logger and INDI-window gaps). Fail if abs(cm - gm) > tol, tol = 1 + int(DUP_NOISE * n_dup_stamps).
- Sign: cm - gm = -2 means 2 MORE samples than span/median predicts. It is two-sided on purpose: S87 tests (test_hole_report.py
  171, 189-194) expect gm - cm = 2 and "6 unpaired dups" to FAIL, i.e. the same surplus direction. Docstring: count check is
  "independent of the gap/dup-cancel logic", a guard against gap logic mis-cancelling. Key-2 note HOLE_REPORT_KEY2.md (mode_s289)
  does not discuss count sign. So a one-sided rule would break S87 intent; do not use it.
## 2. Where the 2 surplus samples come from (seed2, 12_31_02.ulg, t >= t_start+1 s, nav 23 window 61.48-86.49 s)
- n = 5333 samples, 0 duplicate stamps (nd = 0, tol = 1), one raw gap 25.009 s = the INDI window (2222 missing, excluded).
- Median dt = 11250 us (stamps sit on a 1.25 ms grid: 11.25 ms x4424, 12.5 x451, 10.0 x449). Mean non-gap dt is 11246.7 us
  (pre-window 11244.7, post 11250.7): the median is 0.03 % above the true mean period (grid quantisation of a jittery ~88.9 Hz
  topic). Over ~7550 periods that is 2.2 periods; round(span/median) = 7552 vs true ~7554 -> count-based 2220 vs 2222 excluded
  = -2. The pre-window segment alone: -1.7; post-window: +0.1. Not window edges (window gap = 2223.0 periods exactly), not
  dups, not a mode boundary. Same mechanism for freeze9_s183 (-1).
## 3. Minimal patch (proposed, NOT applied)
In count_missing, replace the median step by the mean of the non-gap steps:
    d = np.diff(ts); ok = d[(d > 0) & (d < 1.5 * med)]; per = float(ok.mean()) if ok.size else med
    return int(round((ts[-1] - ts[0]) / per) + 1 - ts.size)
Probe on seed 2: mean-rate cm = +1 vs gm 0 -> |diff| 1 <= tol -> PASS. Gap threshold, dup rule, tol and limits unchanged;
real losses still show (a lost sample adds +1 to cm, gap logic adds it to gm).
Tests to add (test_hole_report.py, synthetic): (a) 88.9 Hz topic, 5000 samples, periods drawn from {10.0, 11.25, 12.5} ms with
mean 11.245 ms (median 11.25), plus one 25 s silent window excluded as INDI window: expect pass, not count_disagree
(fails today with cm-gm = -2). (b) same topic with 2 samples deleted outside the window: expect count_disagree and FAIL.
(c) existing S87 800 Hz cases unchanged. Must also rerun on freeze9_s183 to confirm its -1 clears.
## Status
seed 2 hole.json stays FAIL as scored until the owner approves the patch; the evidence itself is clean (0 gaps, max hole 0 ms).

## A-63 fix (S295, applied, uncommitted)
Patch (bench/hole_report.py count_missing): period = mean of the non-gap steps, `d[(d > 0) & (d <= GAP_FACTOR * med)]`, instead of the median step. Fallback to the median if no step qualifies. Nothing else changed (gap threshold, dup rule, tol, two-sided count rule, limits).
First attempt used `d < 1.5*med` as proposed in section 3. That was wrong: find_gaps treats dt > 1.5 med as the gap, so a step of exactly 1.5 med (3.75 ms on a 400 Hz 1.25 ms grid) is not a gap and must be in the mean. Excluding it made freeze9 vehicle_angular_velocity / vehicle_torque_setpoint / actuator_motors read count-based 331/467/620 (new FAIL, 0 gaps). Caught by the freeze9 re-score, fixed to `<=`, regression test A63e added.
Tests (bench/tests/test_hole_report.py, all pass): A63a/a' gapless quantised 11.25 ms grid with median > mean: no count_disagree, missing 0, PASS. A63b one sample lost (22.5 ms step = a gap under the 1.5x rule, so no non-gap missing sample can exist): both methods say 1, topic FAIL. A63c 9 duplicated stamps (real surplus): count_disagree, FAIL. A63d count_missing differs by exactly +1 when a sample is deleted. A63e 400 Hz topic with steps of exactly 1.5x median: no count_disagree.
Break-check (temp copies, repo file untouched): original count_missing -> A63a, a', b fail. Median of the non-gap steps instead of mean -> A63a, a', b fail. One-sided rule `(cm-gm) > tol` -> A63c fails (plus 3 S86/S87 tests). `d >= 0` (dups in the mean) -> A63c fails (plus 6 S86/S87). Threshold `< 100*med` -> A63b, A63d fail (plus 10 others). `d < 1.5*med` -> A63e fails. Every new check fails under at least one mutation.
Re-score (same command, new files hole_v2.json/.out next to hole.json; old files kept):
| log | old overall | new overall | topic changes |
|---|---|---|---|
| seed1 | PASS | PASS | none |
| seed2 | FAIL | PASS | vehicle_local_position_setpoint count-disagree: cm -2 -> +1 (gm 0, tol 1), FAIL -> PASS. Only change. |
| seed3 | PASS | PASS | vehicle_local_position_setpoint cm -1 -> 0, PASS both |
| freeze9_s183 holefail_first/g2o/pt1_ax1_r400_s2/flight.ulg | FAIL | PASS | vehicle_local_position_setpoint count-disagree cm -2 -> within tol, FAIL -> PASS. Only change; sim 10 holes unchanged. |
No other topic flipped in any log. Real-hole counts (gap-based) are unchanged in all four logs.
