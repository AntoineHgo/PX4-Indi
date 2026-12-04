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
