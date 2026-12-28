# p17 R6 re-fly (firmware ac424d5c20): keyed scores vs v5 (p16_refly)

39 INDI flights in `build/p17_refly/r6/work/`. Scorer outputs build/p17_refly/score/r6/ (rc list `g5b_rc.txt`). Firmware pr/indi-control ac424d5c20; binary sha256 prefix 47b8d27a in all run.json of g2g4 (47), g5 (33), r6 (39); the commit string is recorded only in the three g57 run.json. /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps, host, no docker. Scorers unedited. Criteria: GATES.md S527. "v5" = same cell in ../p16_refly (binary cdb0d9c4).
Commands: `p17_refly/score_scripts/score_r6_r3f.sh g57 g58 g59k n14 n2 n3 n5` (g511 not flown, left out), `score_g5b_n5row_r3f.py` (-> `n5_rows.txt`), `score_stopdist_r3f.sh`, `bench/n4_first_status_latency.py` (-> `n4_latency.txt`).
Worst against v5: N4 first status latency 275.0 vs 233.8 ms (limit 250); N4 hole missing 1.7964 vs 0.0075 % (limit 0.10); N4 exit thrust 3.55 vs 1.30 %; G5.8 link excursion 0.101 vs 0.062 m.

## Summary per row
| row | cells | key 1 | key 2 | worst value vs limit | v5 |
|---|---|---|---|---|---|
| G5.7 mode switch | 3 | 3/3 | 3/3 | thrust step 2.9 % (<= 20), tilt jump 1.18 deg (<= 5); min speed 1.60 m/s (>= 1.5) | 3/3, 3/3; 2.6, 1.17, 1.58 |
| G5.8 RC loss | 3 | 3/3 | 3/3 | exit - ref 0.010 s (<= 1), excursion 0.046 m (<= 1) | 3/3, 3/3; 0.037 |
| G5.8 link loss (Q48 flag variant = verdict) | 3 | old reference 0/3 (info) | 3/3 | key 2 exit - flag 0.010 s (<= 1), excursion 0.101 m (<= 1) | 3/3; 0.062 |
| G5.9K kill (G5.9a, c) | 3 | 3/3 | NOT-COMPUTED 0/3 | kill -> 0 at 0.00 ms, first-second change 0.01 % (<= 5) | 3/3; NC 0/3 |
| G5.9b / G5.9d | 3 | NOT-COMPUTED 3/3 | NOT-COMPUTED 3/3 | n/a | NC |
| N1 entry | 9 | 9/9 | single scorer | thrust 1.46 % (move1, <= 10), tilt 1.17 deg (move2, <= 5), dip 0.079 m (move2, <= 0.3) | 9/9; 1.44, 1.16, 0.089 |
| N4 exit (edges) | 9 | 9/9 | single scorer | thrust 3.55 % (move3, <= 20), tilt 0.24 deg (move2, <= 5) | 9/9; 1.30, 0.16 |
| N4 hole_report | 9 | **8/9** | single tool | fs2 missing 1.7964 % (<= 0.10), excess 265.00 ms (<= 10) | 9/9; 0.0075 %, 2.50 ms |
| N4 first status latency | 9 | **6/9** | single tool | 275.0 ms (fs2, <= 250) | 9/9; 233.8 |
| N2 entry refused (rule B) | 9 | 9/9 | single scorer | thrust 0.063 % (<= 20), tilt 0.54 deg (<= 5) | 9/9; 0.083, 0.49 |
| N3 stale setpoint | 6 | 6/6 | single scorer | A RMS 0.075 m, B RMS 0.126 m (<= 0.3), tilt 14.6 deg (<= 50) | 6/6; 0.055, 0.129, 14.6 |
| N5 stock regression | 3 | 3/3 | 3/3 never entered | overshoot -0.069 m (<= 0.5), bounce 0.200 (<= 0.3), vz 0.715 m/s (<= 0.8), RTL 0.102 m (<= 1) | 3/3; -0.051, 0.200, 0.715, 0.094 |

## Failing and non-computed cells
1. N4 hole_report FAIL, n1n4_fs2: indi_control_status missing 1.7964 % (limit 0.10), max gap 275.00 ms, excess 265.00 ms (limit 10).
2. N4 first status latency FAIL: fs2 275.0 ms, fs3 262.5 ms, move1 253.8 ms (limit 250).
3. G5.9K key 2 NOT COMPUTED, g59k_s1-s3: `KeyError: ('indi_rate_status', 0)` (rc 1).
4. G5.9b, g59k_s1-s3: NOT-COMPUTED (indi_pos_status; indi_rate_status).
5. G5.9d, g59k_s1-s3: NOT-COMPUTED (indi_pos_status.thrust absent in mc_indi_control build).
6. G5.8 link key 1 (old reference, info only) FAIL: exit - timeout linkq1 1.01375 s, linkq2 1.01375 s, linkq3 1.020 s (limit 1). Key 2 PASS 3/3; its `log` sub-result is False for all three.

N1 stop distance, move1-3 (informational): stop 0.302 / 0.264 / 0.395 m; overshoot 0.956 / 1.006 / 0.873 m.
N5 per seed, overshoot / vz / tilt / RTL: s1 -0.091/0.715/0.13/0.069; s2 -0.069/0.690/0.13/0.092; s3 -0.126/0.713/0.36/0.102; never entered True on all. The ESC errorcount check is not part of these scripts and was not run.

## N4 first indi_control_status latency (limit 250 ms)
| cell | entry edge (s) | latency ms | max gap in 1 s (ms) | samples in 1 s | result |
|---|---|---|---|---|---|
| n1n4_fs1 | 61.62375 | 132.5 | 10.0 | 87 | PASS |
| n1n4_fs2 | 62.32500 | 275.0 | 10.0 | 73 | FAIL |
| n1n4_fs3 | 61.82375 | 262.5 | 10.0 | 74 | FAIL |
| n1n4_move1 | 77.81375 | 253.8 | 10.0 | 75 | FAIL |
| n1n4_move2 | 77.63875 | 203.8 | 10.0 | 80 | PASS |
| n1n4_move3 | 77.86125 | 73.8 | 10.0 | 93 | PASS |
| n1n4_hover_seed1 | 61.72250 | 132.5 | 10.0 | 87 | PASS |
| n1n4_hover_seed2 | 61.88750 | 155.0 | 10.0 | 85 | PASS |
| n1n4_hover_seed3 | 61.52250 | 125.0 | 10.0 | 88 | PASS |

max 275.0 ms, median 155.0 ms, 3 of 9 over 250 ms (v5: 233.8, 201.2, 0 of 9).
