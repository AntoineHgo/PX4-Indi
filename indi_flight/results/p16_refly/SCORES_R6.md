# P16 R6 re-fly on binary cdb0d9c4 (firmware 4d47c8d3b3): keyed scores vs v4 (r3f, 688d81b6)

39 INDI flights in `build/p16_refly/r6/work/`. binary_sha256 cdb0d9c4 found in the run.json files of G5 and R6. Scorer outputs `build/p16_refly/score/r6/` (rc list `g5b_rc.txt`).
Commands: `p16_refly/score_scripts/score_r6_r3f.sh`, `score_g5b_n5row_r3f.py` (-> `n5_rows.txt`), `score_stopdist_r3f.sh` (r3f recipes, only the roots changed). `/usr/bin/python3`, `PYTHONPATH=/tmp/f1_pydeps`.
The r6 script was run with no group argument, so its default list also ran `g511`: no g511 flights exist, its 6 lines are rc 1 (FileNotFoundError). Not part of the 39 cells.
v4 = same row from `build/r3f_688d/score/r6/`, same parse.

## Summary per row
| row | cells | key 1 | key 2 | worst value vs limit (cdb0) | v4 |
|---|---|---|---|---|---|
| G5.7 mode switch | 3 | 3/3 | 3/3 | thrust step 2.6 % (<= 20), tilt jump 1.17 deg (<= 5); min speed 1.58 m/s (>= 1.5) | 3/3, 3/3; 2.3 %, 1.23 deg |
| G5.8 RC loss | 3 | 3/3 | 3/3 | exit - ref 0.010 s (<= 1), excursion 0.037 m (<= 1) | 3/3, 3/3; 0.044 m |
| G5.8 link loss (Q48 flag variant = verdict) | 3 | old reference 0/3 (info) | 3/3 | key 2 exit - flag 0.010 s (<= 1), excursion 0.062 m (<= 1) | key 2 3/3; old ref 1/3 |
| G5.9K kill | 3 | 3/3 | NOT-COMPUTED 0/3 | kill -> 0 at 0.00 ms, first-second change 0.01 % (<= 5) | 3/3; NC 0/3 |
| G5.9b / G5.9d | 3 | NOT-COMPUTED 3/3 | NOT-COMPUTED 3/3 | n/a | NC |
| N1 entry | 9 | 9/9 | single scorer | thrust 1.44 % (move2, <= 10), tilt 1.16 deg (move2, <= 5), dip 0.089 m (move2, <= 0.3) | 9/9; 1.26 %, 1.10 deg, 0.083 m |
| N4 exit (edges) | 9 | 9/9 | single scorer | thrust 1.30 % (hover2, <= 20), tilt 0.16 deg (move3, <= 5) | 9/9; 2.27 %, 0.28 deg |
| N4 hole_report | 9 | 9/9 | single tool | missing 0.0075 % (<= 0.10), excess 2.50 ms (<= 10) | **8/9** (fs1 FAIL, 285 ms) |
| N4 first status latency | 9 | 9/9 | single tool | 233.8 ms (move2, <= 250) | **8/9** (fs1 285.0 ms) |
| N2 entry refused (rule B) | 9 | 9/9 | single scorer | thrust 0.083 % (<= 20), tilt 0.49 deg (<= 5) | 9/9; 0.059 %, 0.49 deg |
| N3 stale setpoint | 6 | 6/6 | single scorer | A RMS 0.055 m, B RMS 0.129 m (<= 0.3), tilt 14.6 deg (<= 50) | 6/6; 0.039, 0.127, 14.4 |
| N5 stock regression | 3 | 3/3 | 3/3 never entered | overshoot -0.051 m (<= 0.5), bounce 0.200 (<= 0.3), vz 0.715 m/s (<= 0.8), RTL 0.094 m (<= 1) | 3/3; -0.042, 0.200, 0.712, 0.093 |

## Failing and non-computed cells (as the scripts print them)
1. G5.9K key 2 NOT COMPUTED, g59k_s1-s3 (`g59k_s*.key2.txt.err`): `KeyError: ('indi_rate_status', 0)`. v4: same.
2. G5.9b rearm states, g59k_s1-s3: `NOT-COMPUTED ... indi_pos_status; indi_rate_status`. v4: same.
3. G5.9d takeoff, g59k_s1-s3: `NOT-COMPUTED ... g59d reads indi_pos_status.thrust (absent in mc_indi_control build); entry check is N1`. v4: same.
4. G5.8 link key 1 (old reference, info only) FAIL: linkq1 exit - timeout 1.0125 s, linkq2 1.0175 s, linkq3 1.0188 s (limit 1). v4: linkq1 1.0125 FAIL, linkq2 1.0163 FAIL, **linkq3 0.0125 PASS**. Key 2 (flag variant) PASS 3/3 in both; its `log` sub-result is False for all three new cells (v4: False, False, True).

## G5.7 (new / v4)
| seed | thrust % k1 | tilt deg k1 | min speed m/s k2 | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 2.6 (1.9) | 1.15 (1.09) | 1.58 (1.60) | PASS | PASS |
| 2 | 1.6 (1.5) | 1.11 (1.23) | 1.60 (1.60) | PASS | PASS |
| 3 | 2.0 (2.3) | 1.17 (1.12) | 1.58 (1.59) | PASS | PASS |

## G5.8 (new / v4)
| cell | key 1 | exit - timeout s | excursion m | key 2 |
|---|---|---|---|---|
| rc1 | PASS (PASS) | 0.010 (0.010) | 0.021 (0.044) | PASS |
| rc2 | PASS (PASS) | 0.010 (0.010) | 0.037 (0.029) | PASS |
| rc3 | PASS (PASS) | 0.010 (0.010) | 0.015 (0.012) | PASS |
| linkq1 | FAIL (FAIL) | 1.0125 (1.0125) | 0.052 (0.041) | PASS |
| linkq2 | FAIL (FAIL) | 1.0175 (1.0163) | 0.062 (0.064) | PASS |
| linkq3 | FAIL (PASS) | 1.0188 (0.0125) | 0.041 (0.068) | PASS |

## N1 entry and N4 exit (new / v4)
| cell | N1 thrust % | N1 tilt deg | N1 dip m | N4 thrust % | N4 tilt deg | N4 hole |
|---|---|---|---|---|---|---|
| hover1 | 0.07 (0.50) | 0.01 (0.01) | 0.004 (0.006) | 0.51 (1.14) | 0.05 (0.04) | PASS (PASS) |
| hover2 | 0.54 (0.12) | 0.02 (0.04) | 0.000 (0.005) | 1.30 (0.82) | 0.02 (0.05) | PASS (PASS) |
| hover3 | 0.24 (0.26) | 0.00 (0.01) | 0.000 (0.008) | 0.56 (0.33) | 0.01 (0.10) | PASS (PASS) |
| move1 | 1.06 (1.26) | 0.72 (1.10) | 0.080 (0.079) | 0.64 (2.27) | 0.06 (0.27) | PASS (PASS) |
| move2 | 1.44 (1.12) | 1.16 (0.76) | 0.089 (0.069) | 0.18 (2.04) | 0.12 (0.28) | PASS (PASS) |
| move3 | 1.24 (1.24) | 1.11 (1.04) | 0.070 (0.083) | 0.03 (1.08) | 0.16 (0.02) | PASS (PASS) |
| fs1 | 0.25 (0.07) | 0.02 (0.00) | 0.000 (0.000) | 1.25 (0.57) | 0.03 (0.02) | PASS (**FAIL**) |
| fs2 | 0.47 (0.34) | 0.03 (0.00) | 0.007 (0.001) | 0.53 (0.71) | 0.05 (0.03) | PASS (PASS) |
| fs3 | 0.18 (0.37) | 0.02 (0.01) | 0.000 (0.008) | 0.20 (0.12) | 0.02 (0.02) | PASS (PASS) |

N1 stop distance, move1-3 (informational): stop 0.388 / 0.330 / 0.340 m (v4 0.320 / 0.404 / 0.304); overshoot 0.898 / 0.934 / 0.917 m (v4 0.938 / 0.887 / 0.964).

## N4 first indi_control_status latency (limit 250 ms)
Tool `indi_flight/bench/n4_first_status_latency.py`; method as `p12_refly/r3f/N4_FIRST_STATUS_LATENCY.md`. v4 values from that file.

| cell | entry edge (s) | latency ms | max gap in 1 s (ms) | samples in 1 s | result | v4 latency ms |
|---|---|---|---|---|---|---|
| n1n4_fs1 | 61.67375 | 63.8 | 10.0 | 94 | PASS | 285.0 FAIL |
| n1n4_fs2 | 61.89125 | 228.8 | 10.0 | 78 | PASS | 210.0 |
| n1n4_fs3 | 61.59625 | 220.0 | 10.0 | 79 | PASS | 137.5 |
| n1n4_move1 | 77.34375 | 201.2 | 10.0 | 80 | PASS | 235.0 |
| n1n4_move2 | 77.65500 | 233.8 | 10.0 | 77 | PASS | 21.2 |
| n1n4_move3 | 77.60125 | 3.8 | 10.0 | 100 | PASS | 73.8 |
| n1n4_hover_seed1 | 61.78000 | 232.5 | 10.0 | 77 | PASS | 112.5 |
| n1n4_hover_seed2 | 61.77375 | 12.5 | 10.0 | 99 | PASS | 245.0 |
| n1n4_hover_seed3 | 62.25500 | 158.8 | 10.0 | 85 | PASS | 52.5 |

cdb0: max 233.8 ms, median 201.2 ms, 0 of 9 over 250 ms. v4: max 285.0, median 137.5, 1 of 9 over.

## N2 rule B, N3, N5 (new / v4)
N2 thrust % / tilt change deg: F_s1 0.002/0.29 (0.006/0.30); F_s2 0.001/0.41 (0.059/0.49); F_s3 0.004/0.12 (0.055/0.18); G_s1-s3 0.0/0.03, 0.02, 0.04 (0.0/0.05, 0.02, 0.03); L_s1 0.083/0.49 (0.039/0.45); L_s2 0.016/0.23 (0.014/0.27); L_s3 0.047/0.40 (0.022/0.20). All PASS. The v4 L_s3 carried a duplicated-sample note; no new cell has a note. The ESC errorcount check is not part of these scripts and was not run (as v4).

N3 hold RMS m / tilt deg: A_s1 0.055/0.5 (0.036/0.4); A_s2 0.038/0.4 (0.027/0.4); A_s3 0.043/0.4 (0.039/0.4); B_s1 0.129/14.5 (0.125/14.4); B_s2 0.122/14.1 (0.120/14.1); B_s3 0.119/14.6 (0.127/14.3). All PASS.

| N5 cell | overshoot m | bounce m | touchdown vz m/s | tilt deg | RTL err m | never entered |
|---|---|---|---|---|---|---|
| en1_s1 | -0.085 (-0.106) | 0.200 (0.200) | 0.700 (0.700) | 0.27 (0.35) | 0.050 (0.093) | True |
| en1_s2 | -0.084 (-0.042) | 0.200 (0.200) | 0.715 (0.712) | 0.22 (0.18) | 0.081 (0.092) | True |
| en1_s3 | -0.051 (-0.080) | 0.200 (0.200) | 0.697 (0.695) | 0.14 (0.39) | 0.094 (0.061) | True |
