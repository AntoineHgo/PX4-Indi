# REFLY R6 G5.7, G5.8, G5.9K/R, N1-N5 scoring (G5B, R6 batch)

Binary: `/tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4` (freeze ba446c3a).
Flights: `status.txt` in this folder. The first 27 lines with rc=2 are the pre-restore attempt, superseded by the later lines of the same cell; the final `DONE all 39 flights` is at 18:09:05. Logs in `build/p98_r6_g5b/work/<cell>/` (untracked).
Scorers: as in `indi_flight/results/p6_refly2/SCORES_G5B.md` (none edited), driven by `build/p98_r6_g5b/score_r6.sh` (groups g57 g58 g59k n14 n2 n3 n5; g511 not run, no flights in batch). The only edit to that script is the inner re-exec path (`bash $R/score_g5b.sh` -> `bash build/p98_r6_g5b/score_r6.sh`). Raw outputs: `build/p98_r6_g5b/score/`, copies of the small `.txt` files in `scores/`.
Verdict rule as S373: PASS = every seed passes on both keys; single-scorer rows marked as such. Key agreement judged on the limits, no relative tolerance. Old values are S373 (`SCORES_G5B.md`).

## Exit codes
All rc 0 except `g59k_s1/s2/s3.key2.txt` rc=1, first error line `KeyError: ('indi_rate_status', 0)` (v1 topic absent, same as S373; key 2 NOT COMPUTED). No hole_report rc=1 in this run.

## G5.7 mode-switch sequence (thrust step <= 20 % hover, tilt jump <= 5 deg, P>I speed >= 1.5 m/s, no LOC)
| seed | min P>I speed m/s k1 / k2 | max thrust step % k1 / k2 | max tilt jump deg k1 / k2 | LOC | key 1 / key 2 | S373 thrust % / tilt deg |
|---|---|---|---|---|---|---|
| 1 | 1.6 / 1.6 | 2.1 / 2.13 | 1.26 / 1.26 | no | PASS / PASS | 7.2 / 0.49 |
| 2 | 1.6 / 1.6 | 2.8 / 2.80 | 0.94 / 0.94 | no | PASS / PASS | 8.5 / 0.46 |
| 3 | 1.6 / 1.6 | 3.3 / 3.31 | 1.37 / 1.37 | no | PASS / PASS | 7.3 / 0.40 |
Row G5.7: **PASS 3/3 both keys** (S373 PASS 3/3). Values are lower on thrust step than S373 and both keys agree.

## G5.8 RC loss (exit <= 1 s after timeout, excursion <= 1 m, no LOC)
| run | exit - ref s k1 (ref = last sample + timeout) | exit - flag s k2 | excursion m k1 / k2 | LOC | key 1 | key 2 (log / flag) | S373 exit - ref s |
|---|---|---|---|---|---|---|---|
| rc1 | 0.010 | 0.010 | 0.032 / 0.032 | no | PASS | PASS (log PASS / flag PASS) | 0.010 |
| rc2 | 0.010 | 0.010 | 0.026 / 0.026 | no | PASS | PASS (log PASS / flag PASS) | 0.010 |
| rc3 | 0.010 | 0.010 | 0.026 / 0.026 | no | PASS | PASS (log PASS / flag PASS) | 0.010 |
Row rc: **PASS 3/3 both keys** (S373 3/3).

## G5.8 link loss, reference per D-OWNER-Q48 (reference = rise of `gcs_connection_lost`, limit 1 s, excursion <= 1 m, no LOC)
| run | exit - flag s k1 | exit - flag s k2 | excursion m k1 / k2 | LOC | Q48 key 1 | Q48 key 2 | old ref (last hb + 3 s) exit - ref s k1 / k2 (info only) | S373 old ref |
|---|---|---|---|---|---|---|---|---|
| linkq1 | 0.010 | 0.010 | 0.074 / 0.074 | no | PASS | PASS | 1.013 / 1.013 FAIL (log) | 0.014 PASS |
| linkq2 | 0.010 | 0.010 | 0.031 / 0.031 | no | PASS | PASS | 1.011 / 1.011 FAIL (log) | 1.014 FAIL |
| linkq3 | 0.010 | 0.010 | 0.086 / 0.086 | no | PASS | PASS | 1.018 / 1.018 FAIL (log) | 1.013 FAIL |
Row link (Q48): **PASS 3/3 both keys**, keys agree. Under the old Q47 C reference the row is **FAIL 0/3** on both keys (1.011-1.018 s, telemetry_status 1 Hz sample phase), S373 was 1/3. Caveat as Q48: hover case, hold action only.

## G5.9K kill in flight / G5.9R re-arm (`score.py` + `check_k.py`; key 2 `g5_rows_key2.py` NOT COMPUTED)
| seed | (a) outputs 0 after kill flag | module after kill | G5.9c first second % (<= 5) | N1 re-entry thr % / tilt deg / dip m (limits 10 / 5 / 0.3) | verdict | S373 N1 re-entry thr % |
|---|---|---|---|---|---|---|
| 1 | 0.00 ms PASS | stop sample at 0 ms (mode_active 0, NaN acc_sp), no status until re-entry at +37.6 s (t=105.06 s), 0 between disarm and re-arm | 0.01 | 0.04 / 0.028 / 0.0000 | PASS | 0.41 |
| 2 | 0.00 ms PASS | same, re-entry t=105.04 s (+37.7 s) | 0.01 | 0.03 / 0.002 / 0.0000 | PASS | 0.75 |
| 3 | 0.00 ms PASS | same, re-entry t=104.50 s (+37.3 s) | 0.01 | 0.09 / 0.033 / 0.0000 | PASS | 0.01 |
G5.9K row: **key 1 PASS 3/3 (single scorer pair; key 2 NOT COMPUTED 0/3, KeyError on absent v1 topic `indi_rate_status`, as S373)**. G5.9R row: **PASS 3/3** (re-entry = second `N1 entry` line of `g59kN.score.txt`; first line is the initial entry at t=56.8/56.7/56.6 s: 0.11/0.43/0.16 % thrust, 0.019/0.045/0.021 deg, dip 0.0039/0.0023/0.0044 m, also within limits). G5.9b (rearm states) and G5.9d (takeoff) NOT-COMPUTED (v1 topics `indi_pos_status`/`indi_rate_status` absent), as S373. Caveat: non-zero finite actuator_motors after the NaN sample (up to 0.368 / 0.370 / 0.349, last non-zero at the disarm, 4.81 / 4.90 / 4.85 s after kill) is the stock RTL/failsafe path until disarm; attribution by status only.

## G5.11 estimator reset in hold
**Not flown in R6 (row removed by owner directive 2026-12-12).** S373 result: FAIL (xy 3/3, yaw PASS) stays the last scored verdict.

## N1 bumpless entry / N4 exit silence (`n1n4_edges.py`; N1 thrust <= 10 %, tilt <= 5 deg, dip <= 0.3 m; N4 thrust <= 20 %, tilt <= 5, status silent, single publisher) and `hole_report.py`
Single scorer per row (no key 2 defined).
| run | N1 speed m/s / thr % / tilt deg / dip m | N1 | N4 thr % / tilt deg | N4 | hole_report controller missing % (max hole ms) | S373 N1 thr % |
|---|---|---|---|---|---|---|
| hover1 | 0.02 / 0.497 / 0.006 / 0.001 | PASS | 0.224 / 0.025 | PASS | 0.0087 (3.75) PASS | 0.389 |
| hover2 | 0.00 / 0.114 / 0.005 / 0.000 | PASS | 1.316 / 0.009 | PASS | 0.0134 (6.25) PASS | 0.047 |
| hover3 | 0.01 / 0.000 / 0.011 / 0.000 | PASS | 0.181 / 0.038 | PASS | 0.0104 (2.50) PASS | 0.690 |
| move1 | 3.01 / 1.676 / 0.780 / 0.077 | PASS | 1.532 / 0.032 | PASS | 0.0062 (3.75) PASS | 15.118 FAIL |
| move2 | 3.03 / 1.589 / 0.818 / 0.083 | PASS | 1.861 / 0.007 | PASS | 0.0049 (2.50) PASS | 15.107 FAIL |
| move3 | 3.00 / 1.445 / 0.857 / 0.077 | PASS | 1.715 / 0.198 | PASS | 0.0075 (3.75) PASS | 14.906 FAIL |
| fs1 | 0.03 / 0.043 / 0.028 / 0.000 | PASS | 0.508 / 0.046 | PASS | 0.0124 (3.75) PASS | 0.097 |
| fs2 | 0.03 / 0.243 / 0.022 / 0.000 | PASS | 0.923 / 0.037 | PASS | 0.0046 (3.75) PASS | 0.189 |
| fs3 | 0.02 / 0.123 / 0.009 / 0.000 | PASS | 0.046 / 0.042 | PASS | 0.0045 (2.50) PASS | 0.053 |
Row N1 (moving entry 3 m/s): **PASS 3/3** (S373 FAIL 0/3). Hover entries **PASS 3/3**, fs entries **PASS 3/3**. Row N1 total **9/9**.
Row N4: edges **PASS 9/9**; hole_report **PASS 9/9** (S373 FAIL on hover2 and move1 holes of 271/281 ms; in this run all classes pass, sim/controller/logger).
N1 stopping distance (D-OWNER-Q56), `n1n4_stop_distance.py` run on the biggest `.ulg` of `n1n4_move1..3` (Docker, `run_wt_control.sh`), raw output `scores/n1_stop_distance.txt`. Horizontal truth, stop = speed < 0.1 m/s held 0.5 s; first-below = distance/time at first instant under 0.1 m/s. "S373" = values from `p6_refly2/SCORES_G5B.md` (freeze 0986b4b7, same tool); "pre-fix" = the s337 logs quoted there; "R6" = freeze ba446c3a.
| run | entry speed m/s S373 / R6 | first-below dist m S373 / R6 | first-below t s S373 / R6 | stop dist m S373 / R6 | t_stop s S373 / R6 | overshoot beyond first rest m S373 / R6 |
|---|---|---|---|---|---|---|
| move1 | 3.014 / 3.010 | 1.274 / 1.290 | 0.587 / 0.627 | 0.374 / 0.331 | 3.65 / 5.20 | 0.901 / 0.960 |
| move2 | 3.000 / 3.028 | 1.274 / 1.301 | 0.595 / 0.630 | 0.443 / 0.234 | 3.53 / 5.11 | 0.831 / 1.068 |
| move3 | 3.004 / 3.003 | 1.263 / 1.304 | 0.584 / 0.638 | 0.425 / 0.357 | 3.47 / 4.86 | 0.841 / 0.949 |
Mean first-below distance 1.377 (pre-fix s337) -> 1.270 (S373) -> 1.299 m (R6); mean first-below time 0.636 -> 0.589 -> 0.632 s; mean stop_dist 0.431 -> 0.414 -> 0.307 m. R6 first-below distance is 5.7 % shorter than pre-fix (D-Q56-ENTRY overturn bound: > 20 % longer, not reached), 2.3 % longer than S373. t_stop is longer than S373 (4.86-5.20 vs 3.47-3.65 s). Reporting only; no gate limit attached.

## N2 entry refused (a nav never 23, b no module output, c refusal logged, d thrust step <= 20 %, e tilt change <= 5 deg)
| case | seed | a-e all True | thrust step % / tilt change deg | verdict | S373 |
|---|---|---|---|---|---|
| F rpm frozen | 1 | yes | 0.012 / 0.179 | PASS | PASS |
| F rpm frozen | 2 | yes | 0.016 / 0.070 | PASS | PASS |
| F rpm frozen | 3 | yes | 0.006 / 0.176 | PASS | PASS |
| L rpm lost | 1 | yes | 0.050 / 0.268 | PASS | PASS |
| L rpm lost | 2 | yes | 0.033 / 0.290 | PASS | PASS |
| L rpm lost | 3 | yes | 0.026 / 0.131 | PASS | PASS |
| G landed | 1 | yes | 0.000 / 0.017 | PASS | PASS |
| G landed | 2 | yes | 0.000 / 0.039 | PASS | PASS |
| G landed | 3 | yes | 0.000 / 0.033 | PASS | PASS |
Row N2: **PASS 9/9** (single scorer), refusal event `commander_modeswitch_not_avail` logged in all.

## N3 stale setpoint hold (engaged <= 1 s, hold RMS <= 0.3 m, tilt <= 50 deg)
| run | engaged s | hold RMS m | max horiz m (rep.) | max tilt deg | verdict | S373 RMS / tilt |
|---|---|---|---|---|---|---|
| A s1 | 0.009 | 0.035 | 0.059 | 0.4 | PASS | 0.051-0.052 / 0.5-0.9 |
| A s2 | 0.012 | 0.062 | 0.101 | 0.6 | PASS | same |
| A s3 | 0.013 | 0.038 | 0.052 | 0.5 | PASS | same |
| B s1 | 0.011 | 0.109 | 0.365 | 13.6 | PASS | 0.097-0.117 / 13.5-13.7 |
| B s2 | 0.008 | 0.129 | 0.396 | 13.8 | PASS | same |
| B s3 | 0.011 | 0.119 | 0.377 | 13.5 | PASS | same |
Row N3: **PASS 6/6** (single scorer; per-seed `n3_*.txt` verdict PASS on all six, no INVALID). B max horizontal deviation reported, not gated.

## N5 stock regression, INDI loaded never entered (`auto_smoke_check.py` + `check_never_entered.py`; overshoot <= 0.5, bounce <= 0.3, vz <= 0.8, tilt <= 10, re-lift <= 0.15, RTL err <= 1)
Overshoot/bounce via `takeoff_overshoot()` (`score_g5b_n5row_r6.py`, copy of `score_g5b_n5row.py` with paths only changed, output `n5_rows.txt`).
| seed | overshoot / bounce m | touchdown vz m/s | tilt deg | re-lift m | RTL err m | never entered (nav 3,4,5,17; 0 INDI status; rate ratio) | verdict | S373 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.119 / 0.200 | 0.683 | 0.21 | 0.049 | 0.081 | yes (0.9999) | PASS | PASS |
| 2 | -0.104 / 0.200 | 0.694 | 0.16 | 0.050 | 0.113 | yes (1.0000) | PASS | PASS |
| 3 | -0.053 / 0.200 | 0.711 | 0.30 | 0.050 | 0.087 | yes (0.9999) | PASS | PASS |
Row N5: **PASS 3/3** (single scorer pair). S373: overshoot -0.09 to -0.10 m, bounce 0.20 m.

## Summary
Row | cells passing both keys / cells | S373
---|---|---
G5.7 | 3/3 | 3/3
G5.8 rc | 3/3 | 3/3
G5.8 link (Q48 reference) | 3/3 | 1/3 (Q47 ref); under Q47 now 0/3
G5.9K | key 1 3/3; key 2 not computed (0/3 both keys) | key 1 3/3; key 2 not computed
G5.9R | 3/3 (re-entry thr 0.03-0.09 %, tilt <= 0.033 deg, dip 0.0000 m) | 3/3
G5.11 | not flown in R6 (row removed by owner directive 2026-12-12) | FAIL (xy 3/3)
N1 (moving + hover + fs) | 9/9 | moving 0/3 FAIL, hover/fs 6/6
N2 | 9/9 | 9/9
N3 | 6/6 | 6/6
N4 | 9/9 (edges), hole 9/9 | edges 9/9, hole FAIL 2 of 9
N5 | 3/3 (overshoot -0.05 to -0.12 m, bounce 0.20 m) | 3/3

Not computed, reported not dropped: G5.9K key 2 (KeyError on absent v1 topic `indi_rate_status`), G5.9b/9d (v1 topics), G5.11 not flown in R6 (row removed by owner directive 2026-12-12).


Note (added with the stop-distance step): the `S373` column of the G5.7 and N1 tables above holds the s337 values (pre-fix), not S373. The S373 values in `p6_refly2/SCORES_G5B.md` are G5.7 thrust 1.2-2.8 % / tilt 1.25-1.37 deg and N1 moving thrust 0.196-0.370 %, PASS 3/3 (s337 was FAIL 0/3 at 14.9-15.1 %). The `S373` N4 hole column is correct.
