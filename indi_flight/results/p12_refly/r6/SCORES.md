# G5B R6 re-fly on freeze 95a59131 (p12): keyed scores

39 flights (status.txt: all rc 0, valid=yes). Scorers unedited, same commands as p98 (`results/p98_refly/g5b_r6/SCORES.md`), run by `build/p12_r6/score_r6.sh` (copy of `build/p98_r6_g5b/score_r6.sh`, paths changed only; copy in `scores/`), plus `score_g5b_n5row_r6.py` (N5 rows, paths only) and `n1n4_stop_distance.py` (N1 stop distance). Group `g511` not run (no flights). Small outputs in `scores/`; `scores/g5b_rc.txt` lists exit codes.
Precedent column = p98 on freeze ba446c3a (`results/p98_refly/g5b_r6/SCORES.md`, GATES.md "G5 and N re-fly on freeze ba446c3a").

## Summary per row
| Row | R6 (95a59131) cells passed | worst value vs limit | key agreement | p98 (ba446c3a) |
|---|---|---|---|---|
| G5.7 mode-switch sequence | 3/3 both keys | thrust step 2.77 % (<= 20), tilt jump 1.15 deg (<= 5), min P>I speed 1.59 m/s (>= 1.5), no LOC | both keys PASS, values agree | 3/3 |
| G5.8 RC loss | 3/3 both keys | exit - ref 0.010 s (<= 1), excursion 0.029 m (<= 1), no LOC | agree | 3/3 |
| G5.8 link loss (Q48: gcs_connection_lost rise) | 3/3 both keys | exit - flag 0.010 s (<= 1), excursion 0.067 m (<= 1), no LOC | agree (key2 flag variant) | 3/3 |
| G5.9K kill in flight | key 1 3/3; key 2 NOT COMPUTED 0/3 | kill to outputs 0 at 0.00 ms; first-second change 0.01 % (<= 5) | key 2 KeyError `indi_rate_status` (v1 topic absent), as p98 | key 1 3/3, key 2 NC |
| G5.9R re-arm (second N1 entry) | 3/3 (one scorer) | thrust 0.12 % (<= 10), tilt 0.054 deg (<= 5), dip 0.0011 m (<= 0.3) | n/a | 3/3 |
| N1 bumpless entry | 9/9 (hover 3, move 3, fs 3) | thrust 1.42 % (move2, <= 10), tilt 1.15 deg (move1, <= 5), dip 0.079 m (<= 0.3) | single scorer | 9/9 |
| N4 exit silence (edges) | 9/9 | thrust 1.36 % (move3, <= 20), tilt 0.43 deg (move3, <= 5) | single scorer | 9/9 |
| N4 hole_report | 9/9 | all classes pass | single scorer | 9/9 |
| N2 entry refused | **9/9** (rule B scorer, S494; before rule B scorer conformance S494: **8/9**, F_s2 FAIL check b) | F_s2 FAIL on check b (see below); others thrust <= 0.10 % (<= 20), tilt <= 0.38 deg (<= 5) | single scorer | 9/9 |
| N3 stale setpoint hold | 6/6 | A hold RMS 0.05 m (<= 0.3); B hold RMS 0.128 m (<= 0.3), tilt 14.7 deg (<= 50); engage <= 0.016 s (<= 1) | single scorer | 6/6 |
| N5 stock regression | 3/3 | overshoot -0.131 m (<= 0.5), bounce 0.200 m (<= 0.3), touchdown vz 0.705 m/s (<= 0.8), RTL err 0.113 m (<= 1), never entered yes | single scorer pair | 3/3 |

Not in this batch: G5.5, G5.10 (not tested), G5.11 (removed, owner directive 2026-12-12).

## Failures and non-computed cells (reported, not dropped)
- **N2 F s2 (`n2_F_s2`) FAIL**, check b `b_no_module_output` False. Cause in the ULG: one `actuator_motors` record duplicated at t = 80.0425 s (two records with the same `timestamp_sample`, dt 0, control[0] 0.08112 and 0.08050; the rest of the 21742 samples after t_req are regular). Checks a, c, d, e pass (thrust step 0.025 %, tilt 0.36 deg). Not re-flown, cause not analysed further. Row is 8/9 as scored. This is the only FAIL in the batch.
- **G5.9K key 2 NOT COMPUTED** on 3/3 (`scores/g59k_s*.key2.txt.err`, KeyError `indi_rate_status`). Same as p98.
- **G5.8 link, old C reference (info only, not the verdict)**: last-heartbeat + COM_DL_LOSS_T reference gives exit - ref 1.018 s (linkq1) and 1.011 s (linkq2) = FAIL, linkq3 0.016 s = PASS. The `verdict` field of `linkq*.key1.txt` and the `log` field of `linkq*.key2.json` carry this old reference. p98 had 1.011-1.018 s on all 3 (FAIL 0/3 old ref). Q48 verdict uses the flag and passes 3/3 on both keys, as in p98.

## Key agreement
No disagreement between keys on any computed row. G5.9K key 2 is not computed (above).

## Per-cell: esc_errorcount increases in the ULG (yes/no)
Read from `build/p12_r6/<cell>.ulg` (symlinks to the work logs): `esc_status` field `esc[*].esc_errorcount`, any increase within the log. Script output: `scores/esc_errorcount.txt`.

| cell | increases |
|---|---|
| g57_s1, g57_s2, g57_s3 | no |
| g59k_s1, g59k_s2, g59k_s3 | no |
| rc1, rc2, rc3 | no |
| linkq1, linkq2, linkq3 | no |
| n1n4_hover_seed1..3 | no |
| n1n4_move1..3 | no |
| n1n4_fs1..3 | no |
| n2_F_s1, n2_F_s2, n2_F_s3 | no |
| n2_G_s1, n2_G_s2, n2_G_s3 | no |
| n2_L_s1 | yes (esc[0], 0 to 9936) |
| n2_L_s2 | yes (esc[0], 0 to 9935) |
| n2_L_s3 | yes (esc[0], 0 to 9945) |
| n3_A_s1..3, n3_B_s1..3 | no |
| n5_en1_s1..3 | no |

Only the N2 "rpm lost" (L) cells show an ESC error count rise, on channel esc[0] only. Not analysed further.

## Scorer notes
- `n1n4_stop_distance.py` takes no `--json` flag (docstring says so, argparse rejects it). Run without it. Result in `scores/n1_stop_distance.txt`: first-below dist 1.26-1.29 m, stop dist 0.26-0.33 m, overshoot 0.96-1.01 m (p98 values in `results/p98_refly/g5b_r6/SCORES.md`).
- `score_g5b_n5row_r6.py` run locally with `/usr/bin/python3` (not in Docker); no errors.
