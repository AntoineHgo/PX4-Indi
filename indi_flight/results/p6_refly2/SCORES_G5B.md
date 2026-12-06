# REFLY2 G5.7, G5.8, G5.9K/R, G5.11, N1-N5 scoring (G5B)

Logs `build/p6_refly2/work/<cell>/` (untracked, chain finished 13:33:10, `status.txt`, all cells below flown rc=0 ok=yes, g7_all mismatches 0). Scorers exactly as in `p6_refly_frozen_s337/SCORES_G5_N.md` (none edited), driven by `score_g5b.sh` (copy of `score_g5_n_s340.sh`, groups g57 g58 g59k g511 n14 n2 n3 n5, rc in `g5b_rc.txt`). Raw outputs, one file per row/seed, flat in this folder: `<cell>.key1.txt`, `<cell>.key2.txt` (g57, g511), `rc*/linkq*.key1.txt|key2.txt|key2.json`, `g59k_s*.score.txt|check_k.txt|key2.txt(.err)`, `n1n4_*.edges.{json,txt}`, `n1n4_*.hole.{json,txt}`, `n2_*.txt`, `n3_*.{json,md}`, `n5_en1_s*.smoke.json|never.txt`, `n5_rows.txt` (overshoot/bounce/touchdown/RTL, `score_g5b_n5row.py`, same code as s341_n5_row.py, paths changed), stopping distance `n1n4_move*.stopdist_<run>.txt` (`score_g5b_stopdist.sh`, existing `n1n4_stop_distance.py`).
Verdict rule (as S337): PASS = every seed passes on both keys; single-scorer rows as in the original runs. Key agreement judged on the limits, no relative tolerance (D-AUTO-C-G4AGREE). "s337" = SCORES_G5_N.md. P6.G5.10 SKIPPED, not scored. Nothing NOT FLOWN.

## Exit codes
All rc 0 except: `g59k_s*.key2.txt` rc=1 (KeyError ('indi_rate_status', 0), v1 topic absent, same as s337 and the originals, key 2 NOT COMPUTED); `n1n4_hover_seed2.hole`, `n1n4_move1.hole` rc=1 = hole_report OVERALL FAIL verdict (tables present), not a crash.

## G5.7 mode-switch sequence (`g57_check.py` / `g55_g57_key2.py g57`; thrust step <= 20 % hover, tilt jump <= 5 deg, speed >= 1.5 m/s on the 2 P>I edges, no LOC)
| seed | min speed P>I m/s (k2) | max thrust step % key1 / key2 | max tilt jump deg key1 / key2 | LOC | key 1 / key 2 | s337 thrust % / tilt deg |
|---|---|---|---|---|---|---|
| 1 | 1.67 | 2.8 / 2.848 | 1.25 / 1.252 | no | PASS / PASS | 7.2 / 0.49 |
| 2 | 1.67 | 1.2 / 1.195 | 1.37 / 1.374 | no | PASS / PASS | 8.5 / 0.46 |
| 3 | 1.65 | 2.4 / 2.416 | 1.25 / 1.254 | no | PASS / PASS | 7.3 / 0.40 |
Row: **PASS 3/3**, 10 edges each, validity VALID. Thrust step down (worst 2.8 % vs 8.5 %), tilt jump up (worst 1.37 vs 0.49 deg), both far inside limits. Keys agree.

## G5.8 RC loss and link loss (`score_g58.py` key 1, `score_g58_key2.py` key 2; exit <= 1 s after timeout, excursion <= 1 m, no LOC)
| run | exit - ref s key1 (ref = last logged sample + timeout) | exit - flag s (key 2 primary) | excursion m k1 / k2 | LOC | key 1 | key 2 (log / flag) | s337 exit - ref |
|---|---|---|---|---|---|---|---|
| rc1 | 0.010 | 0.010 | 0.028 / 0.028 | no | PASS | PASS (PASS / PASS) | 0.010 |
| rc2 | 0.010 | 0.010 | 0.059 / 0.059 | no | PASS | PASS (PASS / PASS) | 0.010 |
| rc3 | 0.010 | 0.010 | 0.036 / 0.036 | no | PASS | PASS (PASS / PASS) | 0.010 |
| linkq1 | 0.014 | 0.010 | 0.073 / 0.073 | no | PASS | PASS (PASS / PASS) | 0.011 |
| linkq2 | 1.014 | 0.010 | 0.060 / 0.060 | no | FAIL (limit 1.0) | log FAIL / flag PASS | 1.018 |
| linkq3 | 1.013 | 0.010 | 0.076 / 0.076 | no | FAIL (limit 1.0) | log FAIL / flag PASS | 1.020 |
Row rc: **PASS 3/3**. Row link (Q47 C, reference = last logged hb_gcs sample + 3 s, limit 1 s): **FAIL 1/3** (1.014 and 1.013 s, 13-14 ms over, telemetry_status 1 Hz sample phase), identical outcome to s337. **Key disagreement on linkq2/3**: key 1 and key 2 log reference FAIL, key 2 flag reference PASS (0.010 s); stated as in S337, not resolved by any tolerance. By the flag reference the link row would be 3/3.

### G5.8 link loss: application of D-OWNER-Q48 (owner directive 2026-12-06 evening item 1)
Reference = rise of `gcs_connection_lost` (GATES "Owner amendment Q48"), limit 1 s, excursion <= 1 m, no LOC, same method as S337/S310. No new run: both scorers already emit the flag-reference quantity in their existing outputs (`linkq<N>.key1.txt` field `exit_minus_flag_s`, `linkq<N>.key2.json` field `lag_flag`); the key 1 `verdict` field in those files is the old-reference verdict and is not the Q48 verdict. Key 1 can use the flag reference (the flag is read from the log in the same run); its Q48 verdict is exit_minus_flag_s <= 1.0 and excursion <= 1.0 and not LOC, taken from that field, no scorer edit.
| run | exit - flag s key 1 | exit - flag s key 2 | excursion m k1 / k2 | LOC | Q48 key 1 | Q48 key 2 | old ref (last hb + 3 s) exit - ref s, info only |
|---|---|---|---|---|---|---|---|
| linkq1 | 0.010 | 0.010 | 0.073 / 0.073 | no | PASS | PASS | 0.014 |
| linkq2 | 0.010 | 0.010 | 0.060 / 0.060 | no | PASS | PASS | 1.014 (FAIL by old ref) |
| linkq3 | 0.010 | 0.010 | 0.076 / 0.076 | no | PASS | PASS | 1.013 (FAIL by old ref) |
Row link (Q48 reference): **PASS 3/3 both keys**, keys agree. The old-reference result above (FAIL 1/3, Q47 C) is superseded as verdict basis and kept as information; the 13-14 ms miss is the 1 Hz telemetry_status sample phase. Caveat as Q48: one hover case, hold action only. G5.8 overall: rc PASS 3/3, link PASS 3/3.

## G5.9K kill in flight / G5.9R re-arm (`score.py` + `check_k.py`; key 2 `g5_rows_key2.py` NOT COMPUTED)
| seed | (a) outputs 0 after kill flag | module after kill | G5.9c first second % (<= 5) | N1 re-entry thr % / tilt deg / dip m (limits 10 / 5 / 0.3) | verdict | s337 N1 re-entry thr % |
|---|---|---|---|---|---|---|
| 1 | 0.00 ms PASS | stop sample at 0 ms (mode_active 0, NaN acc_sp), no status until re-entry at +38.9 s, 0 between disarm and re-arm | 0.00 | 0.41 / 0.029 / 0.0044 | PASS | 0.14 |
| 2 | 0.00 ms PASS | same | 0.01 | 0.75 / 0.000 / 0.0000 | PASS | 0.34 |
| 3 | 0.00 ms PASS | same | 0.01 | 0.01 / 0.003 / 0.0023 | PASS | 0.01 |
G5.9K row: **PASS 3/3 (single scorer pair; key 2 NOT COMPUTED, crash on absent v1 topic, as in the original and s337)**. G5.9R row: **PASS 3/3**. G5.9b (rearm states) and G5.9d (takeoff) NOT-COMPUTED (v1 topics `indi_pos_status`/`indi_rate_status` absent), as s301/s303/s337, reported not dropped. Caveat as before: non-zero actuator_motors after the NaN sample (up to 0.411 / 0.190, s3 zero at 4.79 s = disarm) is the stock RTL/failsafe path until disarm; attribution by status only.

## G5.11 estimator reset in hold (`g511_check.py` key 1, `key2_g511.py` key 2)
| seed | yaw: tilt jump deg / 3-D exc m | xy: tilt jump deg k1 / k2 | xy horiz excursion m k1 / k2 (limit 0.5) | yaw k1/k2 | xy k1/k2 | s337 xy jump deg / exc m |
|---|---|---|---|---|---|---|
| 1 | 0.44 / 0.070 | 8.85 / 8.849 | 1.114 / 1.114 | PASS / PASS | FAIL / FAIL | 8.85 / 1.089 |
| 2 | 0.32 / 0.047 | 9.30 / 9.298 | 1.118 / 1.118 | PASS / PASS | FAIL / FAIL | 8.39 / 1.061 |
| 3 | 0.44 / 0.034 | 8.67 / 8.670 | 0.985 / 0.985 | PASS / PASS | FAIL / FAIL | 9.32 / 1.028 |
Valid in all (one increment, nav 23 constant). Row: yaw **PASS 3/3**, xy **FAIL 3/3** (tilt jump 8.7-9.3 deg, excursion 0.985-1.118 m; seed 3 excursion is under 1 m but over 0.5 m, tilt jump over limit), **G5.11 FAIL** as written (D-Q49-FALLBACK-B, as in S342). Keys agree. Same verdict as s337.

## N1 bumpless entry / N4 exit silence (`n1n4_edges.py`; N1 thrust <= 10 %, tilt <= 5 deg, dip <= 0.3 m; N4 thrust <= 20 %, tilt <= 5, status silent, publisher ratio <= 1.1; source truth, not_computed none in all) and `hole_report.py`
| run | N1 speed / thr % / tilt deg / dip m | N1 | N4 thr % / tilt deg / ratio | N4 | hole_report (sim / controller missing %, max controller hole) | s337 N1 thr % |
|---|---|---|---|---|---|---|
| hover1 | 0.02 / 0.519 / 0.034 / 0.000 | PASS | 0.33 / 0.022 / 0.999 | PASS | PASS (0.018 / 0.033) | 0.389 |
| hover2 | 0.02 / 0.078 / 0.023 / 0.000 | PASS | 0.28 / 0.015 / 0.999 | PASS | **FAIL** (0.015 / **1.041**, 271 ms hole) | 0.047 |
| hover3 | 0.03 / 0.363 / 0.020 / 0.006 | PASS | 1.25 / 0.025 / 1.000 | PASS | PASS (0.013 / 0.042) | 0.690 |
| move1 | 3.01 / 0.370 / 0.926 / 0.068 | PASS | 2.30 / 0.149 / 1.000 | PASS | **FAIL** (0.020 / **1.081**, 281 ms hole) | 15.118 FAIL |
| move2 | 3.00 / 0.196 / 0.843 / 0.063 | PASS | 1.56 / 0.315 / 1.000 | PASS | PASS (0.025 / 0.036) | 15.107 FAIL |
| move3 | 3.00 / 0.340 / 0.849 / 0.075 | PASS | 3.32 / 0.265 / 1.000 | PASS | PASS (0.020 / 0.038) | 14.906 FAIL |
| fs1 | 0.02 / 0.124 / 0.010 / 0.000 | PASS | 0.68 / 0.008 / 0.996 | PASS | PASS (0.016 / 0.041) | 0.097 |
| fs2 | 0.02 / 0.095 / 0.005 / 0.002 | PASS | 0.63 / 0.123 / 1.000 | PASS | PASS (0.005 / 0.030) | 0.189 |
| fs3 | 0.01 / 0.348 / 0.027 / 0.000 | PASS | 0.37 / 0.053 / 0.999 | PASS | PASS (0.028 / 0.037) | 0.053 |
- **N1 row (moving entry 3 m/s): PASS 3/3** (thrust step 0.20-0.37 % vs 10 %; tilt jump 0.84-0.93 deg vs 5; dip 0.063-0.075 m vs 0.3). s337: FAIL 0/3 (14.9-15.1 %). Hover entries PASS 3/3, fs entries PASS 3/3. Tilt jump on moving entry is larger than s337 (0.84-0.93 vs 0.35-0.38 deg), dip larger (0.063-0.075 vs <= 0.001 m), both inside limits.
- **N1 stopping distance before/after (D-OWNER-Q56)**, `n1n4_stop_distance.py` (horizontal truth, stop = speed < 0.1 m/s held 0.5 s; first-below = distance/time at first instant under 0.1 m/s; "before" = s337 binary logs, same tool, flown again from logs not re-run flights):
| run | entry speed m/s before / after | first-below dist m before / after | first-below t s before / after | stop dist m before / after | t_stop s before / after | overshoot beyond first rest m before / after |
|---|---|---|---|---|---|---|
| move1 | 2.994 / 3.014 | 1.364 / 1.274 | 0.635 / 0.587 | 0.431 / 0.374 | 3.70 / 3.65 | 0.934 / 0.901 |
| move2 | 3.032 / 3.000 | 1.389 / 1.274 | 0.639 / 0.595 | 0.406 / 0.443 | 3.78 / 3.53 | 0.984 / 0.831 |
| move3 | 3.021 / 3.004 | 1.378 / 1.263 | 0.635 / 0.584 | 0.455 / 0.425 | 3.96 / 3.47 | 0.925 / 0.841 |
  Mean first-below distance 1.377 -> 1.270 m (-7.8 %), mean time 0.636 -> 0.589 s; stop_dist (distance at final rest, after the vehicle coasts back) 0.431 -> 0.414 m. Stopping distance is not longer after the fix (D-Q56-ENTRY overturn bound: > 20 % longer), it is about 8 % shorter. Reporting only; no gate limit attached.
- **N4 row: edges PASS 9/9 on both runs of key 1 (single scorer); hole_report FAIL on hover2 and move1** (controller-class hole of 271 ms / 281 ms, 1.04 / 1.08 % missing vs 0.1 %; sim class PASS both). Under the GATES scorer note (more than 0.1 % holes in a run means re-fly, not a gate failure) these two cells are re-fly cases; as scored the row is **FAIL (not PASS) pending re-fly**, hover2 is an N1 hover/N4 cell, move1 carries the N1 moving-entry data above. Not re-flown here (scoring only). Previous (s337 after the S341 N4 re-fly): N4 PASS 9/9, hole_report PASS 9/9.

## N2 entry refused (`n2_refused_check.py --t-req`; a nav never 23, b no module output, c refusal logged, d thrust step, e tilt change)
| case | seeds t_req s | a-e | thrust step % / tilt change deg | verdict | s337 |
|---|---|---|---|---|---|
| F rpm frozen | 57.92 / 57.52 / 58.21 | all True | 0.010, 0.026, 0.037 / 0.23, 0.12, 0.09 | PASS 3/3 | PASS 3/3 |
| L rpm lost | 57.73 / 57.76 / 58.31 | all True | 0.007, 0.087, 0.019 / 0.32, 0.17, 0.52 | PASS 3/3 | PASS 3/3 |
| G landed | 38.99 / 38.33 / 38.22 | all True | 0.000 x3 / 0.032, 0.037, 0.017 | PASS 3/3 | PASS 3/3 |
Row: **PASS 9/9**, refusal event commander_modeswitch_not_avail in all. Stated limit unchanged (frozen rpm in a calm hover is not detected, Q41 A).

## N3 stale setpoint hold (`n3_stale_hold.py`; engaged <= 1 s, hold RMS <= 0.3 m, tilt <= 50 deg)
| run | engaged s | hold RMS m | max tilt deg | speed at stale m/s | verdict | s337 RMS / tilt |
|---|---|---|---|---|---|---|
| A s1/s2/s3 (hover offset) | 0.010 / 0.006 / 0.010 | 0.027 / 0.039 / 0.048 | 0.6 / 0.7 / 0.8 | 0.01 / 0.02 / 0.01 | PASS x3 | 0.051-0.052 / 0.5-0.9 |
| B s1/s2/s3 (1 m/s) | 0.017 / 0.019 / 0.011 | 0.102 / 0.104 / 0.106 | 14.2 / 13.4 / 14.0 | 1.00 / 0.99 / 1.01 | PASS x3 | 0.097-0.117 / 13.5-13.7 |
Row: **PASS 6/6** (no INVALID, truth at full rate; B max horizontal deviation 0.39-0.41 m reported only). Unchanged.

## N5 stock regression, INDI loaded never entered (`auto_smoke_check.py` + `check_never_entered.py`; overshoot <= 0.5, bounce <= 0.3, vz <= 0.8, tilt <= 10, re-lift <= 0.15, RTL err <= 1)
Overshoot/bounce via `takeoff_overshoot()` (`score_g5b_n5row.py`, `n5_rows.txt`), as s337.
| seed | overshoot / bounce m | touchdown vz m/s | tilt deg | re-lift m | RTL err m | never entered (nav 3,4,5,17; 0 INDI status; rate ratio) | verdict | s337 |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.090 / 0.200 | 0.708 | 0.29 | 0.050 | 0.114 | yes (0.9996) | PASS | PASS |
| 2 | -0.102 / 0.200 | 0.709 | 0.33 | 0.050 | 0.074 | yes (0.9989) | PASS | PASS |
| 3 | -0.093 / 0.200 | 0.700 | 0.40 | 0.050 | 0.087 | yes (0.9997) | PASS | PASS |
Row: **PASS 3/3** (single scorer pair). Unchanged.

## Summary
PASS: G5.7 3/3, G5.8 rc 3/3, G5.9K 3/3, G5.9R 3/3, N1 3/3 moving entry (changed from FAIL) plus hover/fs entries, N2 9/9, N3 6/6, N5 3/3. G5.8 link now PASS 3/3 under Q48 (see re-score section; old Q47 C 1/3 kept as info). FAIL: G5.11 (xy 3/3 FAIL, yaw PASS; as written), N4 (edges PASS 9/9, hole_report FAIL on hover2 and move1, re-fly condition not flown). NOT COMPUTED: G5.9K key 2 (scorer crash on absent v1 topic), G5.9b/9d (v1 topics). P6.G5.10 skipped. NOT FLOWN: none.
