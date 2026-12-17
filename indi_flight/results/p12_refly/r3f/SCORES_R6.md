# R3F R6 re-fly on binary 688d81b6: keyed scores vs S494 (95a59131)

39 INDI flights (G5.7 3, G5.8 rc 3 + link 3, G5.9K 3, N1N4 9, N2 9, N3 6, N5 3), all rc 0 (`r3f/r6_status.txt`, `valid=yes`). run.json of all 39 carries binary_sha256 688d81b6 (checked, 39/39).
Raw dir `build/r3f_688d/r6/`. Scorer outputs `build/r3f_688d/score/r6/` (rc list `g5b_rc.txt`).
Commands: `r3f/score_scripts/score_r6_r3f.sh` (S494 `r6/scores/score_r6.sh` with only the raw root changed: R -> build/r3f_688d/score/r6, W -> build/r3f_688d/r6/work; Docker re-exec line disabled, run directly). Groups run: g57 g58 g59k n14 n2 n3 n5 (g511 not run, no flights, as S494). N5 rows: `r3f/score_scripts/score_g5b_n5row_r3f.py` (S494 script, paths only). N1 stop distance: `r3f/score_scripts/score_stopdist_r3f.sh`. Python `/usr/bin/python3`, `PYTHONPATH=/tmp/f1_pydeps`.
N2 is scored under rule B (`bench/n2_refused_check.py` as changed in S494, see `r6/N2_RULEB.md`); the scorer is unchanged in this run.
S494 column = S494 value of the same row (`results/p12_refly/r6/SCORES.md` and `r6/scores/`), re-extracted with the same parse.

## Summary per row
| row | cells | R6 (688d) passed | worst value vs limit (688d) | key agreement | S494 (95a59131) same row |
|---|---|---|---|---|---|
| G5.7 mode-switch sequence | 3 | 3/3 both keys | thrust step 2.30 % (<= 20), tilt jump 1.23 deg (<= 5) | agree | 3/3; thrust 2.80 %, tilt 1.15 deg |
| G5.8 RC loss (rc1-3) | 3 | 3/3 both keys | exit - ref 0.010 s (<= 1), excursion 0.044 m (<= 1) | agree | 3/3; excursion 0.029 m |
| G5.8 link loss (linkq1-3), Q48 flag variant | 3 | 3/3 on key 2 (flag variant); key 1 old reference 1/3 (linkq3) | key 2 exit - flag 0.010 s (<= 1), excursion 0.068 m (<= 1) | key 2 PASS 3/3; key 1 old-ref FAIL linkq1 (1.012 s), linkq2 (1.016 s) | 3/3 on key 2; key 1 old-ref 1.018 / 1.011 FAIL |
| G5.9K kill in flight | 3 | key 1 3/3 (kill->0 at 0.00 ms, first-second change 0.01 %); key 2 NOT COMPUTED 0/3 | 0.01 % (<= 5) | n/a | key 1 3/3, key 2 NC 0/3 (same) |
| G5.9b rearm states / G5.9d takeoff | 3 | NOT-COMPUTED 3/3 (both) | n/a | n/a | NC (same) |
| N1 bumpless entry | 9 | 9/9 | thrust 1.26 % (move1, <= 10), tilt 1.10 deg (move1, <= 5), dip 0.083 m (move3, <= 0.3) | single scorer | 9/9; thrust 1.42 %, tilt 1.15 deg, dip 0.080 m |
| N4 exit silence (edges) | 9 | 9/9 | thrust 2.27 % (move1, <= 20), tilt 0.27 deg (move1, <= 5) | single scorer | 9/9; thrust 1.36 %, tilt 0.43 deg |
| N4 hole_report | 9 | **8/9** | fs1 FAIL: indi_control_status 1.80 % missing, max 285 ms (limit 0.10 %, excess <= 10 ms) | single tool | 9/9 |
| N2 entry refused (rule B) | 9 | 9/9 (F_s2 PASS, rule B) | thrust 0.059 % (<= 20), tilt change 0.49 deg (<= 5) | single scorer | 9/9 (rule B); thrust <= 0.10 %, tilt <= 0.38 deg |
| N3 stale setpoint hold | 6 | 6/6 | A hold RMS 0.039 m (<= 0.3); B hold RMS 0.127 m (<= 0.3), tilt 14.4 deg (<= 50) | single scorer | 6/6; A 0.050, B 0.128 |
| N5 stock regression | 3 | 3/3 | overshoot -0.106 m (<= 0.5), bounce 0.200 m (<= 0.3), touchdown vz 0.712 m/s (<= 0.8), RTL err 0.093 m (<= 1), never entered yes 3/3 | single scorer pair | 3/3; vz 0.705, RTL 0.109 |

Tally by row: G5.7 3/3; G5.8 rc 3/3; G5.8 link 3/3 (key 2 flag variant); G5.9K key 1 3/3 (key 2 NC 0/3); N1 9/9; N4 exit 9/9; N4 hole 8/9 (n1n4_fs1 FAIL); N2 9/9 (rule B); N3 6/6; N5 3/3. Non-computed: G5.9K key 2 (3 cells), G5.9b and G5.9d (3 cells each). FAIL verdicts in the set: n1n4_fs1 hole report (scored); linkq1 and linkq2 key 1 old reference (info only, same as S494). Failures and NC cells are listed below, none dropped.

## Failures and non-computed cells (reported, not dropped)
1. **N4 hole_report, n1n4_fs1: FAIL** (`build/r3f_688d/score/r6/n1n4_fs1.hole.txt`). Controller class: indi_control_status 100 Hz, 27 missing samples (1.80 %), max hole 285 ms, excess 275 ms (limit 10 ms). Class sim/logger PASS. The N1 entry verdict for fs1 (thrust 0.07 %, tilt 0.00 deg, dip 0.000 m) and the N4 exit verdict for fs1 are PASS. Cause: not yet identified. The tool reports one 285 ms hole in the INDI window. A quick independent pass over the same ULog (`n1n4_fs1/.../06_33_17.ulg`, pyulog, indi_control_status timestamps) found a maximum gap of 12.5 ms over the whole log, so the tool's hole and my check disagree and this is unresolved. The flight is not re-flown here. S494 same cell: PASS.
2. **G5.9K key 2 NOT COMPUTED 0/3** (`g59k_s{1,2,3}.key2.txt.err`): KeyError `indi_rate_status` (v1 topic absent in the mc_indi_control build). Same as S494.
3. **G5.9b rearm states and G5.9d takeoff NOT-COMPUTED** (`g59k_s*.score.txt`): indi_pos_status / indi_rate_status absent; g59d reads indi_pos_status.thrust (absent in this build). Same as S494 (these two lines are not in the S494 summary table, so the S494 column reads NC from the same score files).
4. **G5.8 link key 1 (old C reference) FAIL** on linkq1 (exit - timeout 1.012 s) and linkq2 (1.016 s), PASS on linkq3 (0.013 s). Info only, not the verdict (Q48 flag variant is the verdict; key 2 PASS 3/3). Same mechanism as S494 (1.018 / 1.011 / 0.016 s).

## G5.7 (per seed; new / S494)
| seed | key 1 | key 2 | thrust max % (S494) | tilt max deg (S494) |
|---|---|---|---|---|
| 1 | PASS | PASS | 1.90 (2.80) | 1.09 (1.15) |
| 2 | PASS | PASS | 1.50 (1.80) | 1.23 (1.15) |
| 3 | PASS | PASS | 2.30 (2.00) | 1.12 (1.12) |
Not re-extracted here: min P>I speed (S494 1.59 m/s, limit >= 1.5) and no-LOC detail; the key-1 line carries them (see `g57_s*.key1.txt`).

## G5.8 RC loss (new / S494)
| cell | exit - ref s (S494) | excursion m (S494) | key 2 |
|---|---|---|---|
| rc1 | 0.010 (0.010) | 0.044 (0.029) | PASS |
| rc2 | 0.010 (0.010) | 0.029 (0.014) | PASS |
| rc3 | 0.010 (0.010) | 0.012 (0.029) | PASS |

## G5.8 link loss (new / S494)
| cell | key 1 old-ref exit - ref s (S494) | key 2 flag: exit - flag s | excursion m (S494) | key 2 verdict |
|---|---|---|---|---|
| linkq1 | 1.012 FAIL (1.018 FAIL) | 0.010 | 0.040 (0.047) | PASS |
| linkq2 | 1.016 FAIL (1.011 FAIL) | 0.010 | 0.064 (0.066) | PASS |
| linkq3 | 0.013 PASS (0.016 PASS) | 0.010 | 0.068 (0.067) | PASS |

## G5.9K kill (new / S494)
| cell | kill -> outputs 0 (S494) | first-second change (S494) | key 1 | key 2 |
|---|---|---|---|---|
| g59k_s1 | 0.00 ms (0.00) | 0.01 % (0.01) | PASS | NC |
| g59k_s2 | 0.00 ms (0.00) | 0.01 % (0.01) | PASS | NC |
| g59k_s3 | 0.00 ms (0.00) | 0.01 % (0.01) | PASS | NC |

## N1 bumpless entry and N4 exit (new / S494)
| cell | N1 thrust % (S494) | N1 tilt deg (S494) | N1 dip m (S494) | N4 exit thrust % (S494) | N4 exit tilt deg (S494) | N4 hole |
|---|---|---|---|---|---|---|
| hover1 | 0.50 (0.34) | 0.01 (0.01) | 0.006 (0.001) | 1.14 (0.83) | 0.04 (0.04) | PASS (PASS) |
| hover2 | 0.12 (0.43) | 0.04 (0.01) | 0.005 (0.000) | 0.82 (0.97) | 0.05 (0.04) | PASS (PASS) |
| hover3 | 0.26 (0.11) | 0.01 (0.00) | 0.008 (0.002) | 0.33 (0.70) | 0.10 (0.01) | PASS (PASS) |
| move1 | 1.26 (1.36) | 1.10 (1.15) | 0.079 (0.079) | 2.27 (0.58) | 0.27 (0.11) | PASS (PASS) |
| move2 | 1.12 (1.42) | 0.76 (1.12) | 0.069 (0.079) | 2.04 (1.08) | 0.28 (0.01) | PASS (PASS) |
| move3 | 1.24 (1.33) | 1.03 (0.68) | 0.083 (0.080) | 1.08 (1.35) | 0.02 (0.43) | PASS (PASS) |
| fs1 | 0.07 (0.63) | 0.00 (0.01) | 0.000 (0.009) | 0.57 (1.11) | 0.01 (0.04) | **FAIL** (PASS) |
| fs2 | 0.34 (0.12) | 0.00 (0.01) | 0.001 (0.001) | 0.71 (0.96) | 0.03 (0.04) | PASS (PASS) |
| fs3 | 0.37 (0.01) | 0.01 (0.01) | 0.008 (0.001) | 0.12 (1.25) | 0.02 (0.11) | PASS (PASS) |

N1 stop distance (`n1n4_stop_distance.py`, move1-3, informational): stop dist 0.320 / 0.404 / 0.304 m (S494 0.308 / 0.258 / 0.331); overshoot 0.938 / 0.887 / 0.964 m (S494 0.956 / 1.011 / 0.958). Files `build/r3f_688d/score/r6/n1_stop_distance_n1n4_move*.txt`.

## N2 entry refused, rule B (new / S494)
| cell | verdict new (S494) | thrust % new (S494) | tilt change deg new (S494) |
|---|---|---|---|
| F_s1 | PASS (PASS) | 0.006 (0.100) | 0.30 (0.34) |
| F_s2 | PASS (PASS, rule B) | 0.059 (0.025) | 0.49 (0.36) |
| F_s3 | PASS (PASS) | 0.055 (0.004) | 0.18 (0.22) |
| L_s1 | PASS (PASS) | 0.039 (0.045) | 0.45 (0.15) |
| L_s2 | PASS (PASS) | 0.014 (0.042) | 0.27 (0.32) |
| L_s3 | PASS (PASS) | 0.022 (0.088) | 0.20 (0.21) |
| G_s1 | PASS (PASS) | 0.0 (0.0) | 0.04 (0.03) |
| G_s2 | PASS (PASS) | 0.0 (0.0) | 0.02 (0.01) |
| G_s3 | PASS (PASS) | 0.0 (0.0) | 0.03 (0.03) |
Not re-run here: the ESC errorcount-increase check (S494 `scores/esc_errorcount.txt`: increases on the L cells, esc[0] only). It is a separate script, not part of the score_r6 groups, and was not run on the 688d logs.

## N3 stale setpoint hold (new / S494)
| cell | verdict | hold RMS m new (S494) | tilt deg new (S494) |
|---|---|---|---|
| A_s1 | PASS | 0.036 (0.030) | 0.4 (0.4) |
| A_s2 | PASS | 0.027 (0.050) | 0.4 (0.3) |
| A_s3 | PASS | 0.039 (0.039) | 0.4 (0.4) |
| B_s1 | PASS | 0.125 (0.128) | 14.4 (14.7) |
| B_s2 | PASS | 0.120 (0.121) | 14.1 (14.5) |
| B_s3 | PASS | 0.127 (0.112) | 14.3 (14.4) |
Engage delay and RMS-from-t+5 s: in `n3_*.md`, not re-extracted here.

## N5 stock regression (new / S494)
| cell | overshoot m (S494) | bounce m | touchdown vz m/s (S494) | tilt deg (S494) | RTL err m (S494) | never entered | row |
|---|---|---|---|---|---|---|---|
| en1_s1 | -0.106 (-0.131) | 0.200 | 0.700 (0.705) | 0.35 (0.22) | 0.093 (0.109) | True | PASS |
| en1_s2 | -0.042 (-0.073) | 0.200 | 0.712 (0.694) | 0.18 (0.22) | 0.092 (0.107) | True | PASS |
| en1_s3 | -0.080 (-0.096) | 0.200 | 0.695 (0.705) | 0.39 (0.17) | 0.061 (0.094) | True | PASS |
