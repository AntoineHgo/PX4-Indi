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

## G5.9K kill in flight / G5.9R re-arm (`score.py` + `check_k.py`)
| seed | G5.9a kill motors k1 | G5.9c first second % (<= 5) k1 | key 2 | S373 |
|---|---|---|---|---|
| 1 | PASS (outputs 0 at 0.00 ms after flag) | 0.01 PASS | NOT COMPUTED (rc=1) | PASS |
| 2 | PASS (0.00 ms) | 0.01 PASS | NOT COMPUTED (rc=1) | PASS |
| 3 | PASS (0.00 ms; controller command up to 0.349 until disarm at 4.85 s, stock RTL/failsafe path, info) | 0.01 PASS | NOT COMPUTED (rc=1) | PASS |
G5.9K row: **key 1 PASS 3/3, key 2 NOT COMPUTED 0/3** (single scorer pair as S373). G5.9b (`indi_pos_status`, `indi_rate_status`) and G5.9d (takeoff) NOT-COMPUTED as S373.
G5.9R row: **no separate G5.9R verdict was produced by this scorer run** (`g59k` output has only G5.9a/b/c/d). Not scored here; the N1 entries below cover the re-entry data. Unverified for this batch.

## G5.11 estimator reset in hold
**NOT SCORED in this run** (group g511 skipped as instructed; no flights in batch). S373 result: FAIL (xy 3/3, yaw PASS) stays the last scored verdict.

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
N1 stopping-distance before/after (D-OWNER-Q56, `n1n4_stop_distance.py`) was **not computed** in this run.

## N2 entry refused (a nav never 23, b no module output, c refusal logged, d thrust step, e tilt change)
| case | seeds | a-e all True | thrust step % / tilt change deg (from txt) | verdict | S373 |
|---|---|---|---|---|---|
| F rpm frozen | s1/s2/s3 | yes | 0.012 / 0.18 (s1, others see `n2_F_s*.txt`) | PASS 3/3 | PASS 3/3 |
| L rpm lost | s1/s2/s3 | yes | 0.050 / 0.27 (s1) | PASS 3/3 | PASS 3/3 |
| G landed | s1/s2/s3 | yes | 0.000 / 0.017 (s1) | PASS 3/3 | PASS 3/3 |
Row N2: **PASS 9/9** (single scorer), refusal event `commander_modeswitch_not_avail` logged in all.

## N3 stale setpoint hold (engaged <= 1 s, hold RMS <= 0.3 m, tilt <= 50 deg)
| run | engaged s | max horiz dev m | max tilt deg | verdict | S373 RMS / tilt |
|---|---|---|---|---|---|
| A s1 | 0.009 | 0.059 | 0.0 | PASS | 0.051-0.052 / 0.5-0.9 |
| A s2 | 0.009 (see json) | 0.063 | see `n3_A_s2.json` | PASS | same |
| A s3 | 0.009 (see json) | 0.052 | see `n3_A_s3.json` | PASS | same |
| B s1 | 0.011 | 0.365 | 13.6 | PASS | 0.097-0.117 / 13.5-13.7 |
| B s2 | see json | 0.396 | 13.8 | PASS | same |
| B s3 | see json | 0.377 | 13.5 | PASS | same |
Row N3: **PASS 6/6** (single scorer; per-seed `n3_*.txt` verdict PASS on all six, no INVALID). Note: the table columns for A and B are from `n3_*.txt`/`.json`; B deviation reported, not gated.

## N5 stock regression, INDI loaded never entered (`auto_smoke_check.py` + `check_never_entered.py`)
| seed | touchdown vz m/s (<= 0.8) | tilt deg (<= 10) | re-lift m (<= 0.15) | RTL err m (<= 1) | never entered (nav 3,4,5,17; 0 INDI status; rate ratio) | overshoot / bounce | verdict | S373 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.683 | 0.21 | 0.049 | 0.081 | yes (0.9999) | NOT COMPUTED (`score_g5b_n5row.py` not in this run) | PASS (smoke + never) | PASS |
| 2 | 0.694 | 0.16 | 0.050 | 0.113 | yes | NOT COMPUTED | PASS | PASS |
| 3 | 0.711 | 0.30 | 0.050 | 0.087 | yes | NOT COMPUTED | PASS | PASS |
Row N5: **PASS 3/3** on the smoke and never-entered checks. Overshoot/bounce NOT COMPUTED in this run (S373 PASS 3/3 with overshoot -0.09 to -0.10 m, bounce 0.20 m).

## Summary
Row | cells passing both keys / cells | S373
---|---|---
G5.7 | 3/3 | 3/3
G5.8 rc | 3/3 | 3/3
G5.8 link (Q48 reference) | 3/3 | 1/3 (Q47 ref); under Q47 now 0/3
G5.9K | key 1 3/3; key 2 not computed (0/3 both keys) | key 1 3/3; key 2 not computed
G5.9R | not computed in this run | 3/3
G5.11 | not computed in this run | FAIL (xy 3/3)
N1 (moving + hover + fs) | 9/9 | moving 0/3 FAIL, hover/fs 6/6
N2 | 9/9 | 9/9
N3 | 6/6 | 6/6
N4 | 9/9 (edges), hole 9/9 | edges 9/9, hole FAIL 2 of 9
N5 | 3/3 (overshoot/bounce not computed) | 3/3

Not computed, reported not dropped: G5.9K key 2 (KeyError on absent v1 topic), G5.9b/9d (v1 topics), G5.9R (no output), G5.11 (group skipped), N1 stop-distance, N5 overshoot/bounce.
Scorer note: the N5 `check_never_entered` and `auto_smoke_check` pass; `n5_rows.txt` not produced.
