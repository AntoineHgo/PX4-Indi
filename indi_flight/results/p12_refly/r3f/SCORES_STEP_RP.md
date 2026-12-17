# G2.STEP_RP shaped roll/pitch step, freeze 688d81b6 (r3f re-fly): scores

Binary: build/r3f_688d/step/<cell>/run.json sha256 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74 on all 8 cells (checked). Raw flights under build/r3f_688d/step/. Flight loop status: r3f/step_status.txt (8 rows, all rc 0).
Scorers unedited, /usr/bin/python3: key 1 `indi_flight/bench/g2_step_rp_accel.py`, key 2 `indi_flight/bench/g2_step_rp_accel_key2.py --shaped <flight.ulg>`. Outputs in r3f/step_scores/ (k1_<cell>.txt, k2_<cell>.txt).
Gate as in step_rp/SCORES.md (GATES.md G2.STEP_RP owner amendment 2026-12-12): overshoot (filtered) <= 5 %, settle (filtered, from t_re) <= 450 ms, every jerk-4 seed must pass. Jerk 8 reported only. Last column = S494 (freeze 95a59131) overshoot and settle of the same cell, copied from step_rp/SCORES.md.

## Table
| run | axis | seed | jerk | k1 OS % | k1 settle ms | k1 gap % | k1 PASS/FAIL | k2 OS % | k2 settle ms | k2 gap % | k2 PASS/FAIL | S494 k1 OS % / k2 OS % (95a59131) | S494 k1 settle / k2 settle | sha |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| step_roll_j4_s1 | roll | 1 | 4 | 13.77 | never | -6.50 | FAIL | 13.77 | 686 | -6.37 | FAIL | 22.39 / 22.39 | 1027 / 725 | 688d81b6 |
| step_roll_j4_s2 | roll | 2 | 4 | 24.03 | never | -6.37 | FAIL | 24.03 | 967 | -6.28 | FAIL | 23.66 / 23.66 | 1324 / never | 688d81b6 |
| step_roll_j4_s3 | roll | 3 | 4 | 22.98 | 1012 | -7.02 | FAIL | 22.98 | 1006 | -6.95 | FAIL | 23.79 / 23.79 | never / 985 | 688d81b6 |
| step_pitch_j4_s1 | pitch | 1 | 4 | 13.91 | never | -6.02 | FAIL | 13.91 | 681 | -5.89 | FAIL | 14.89 / 14.89 | never / 687 | 688d81b6 |
| step_pitch_j4_s2 | pitch | 2 | 4 | 15.05 | never | -6.89 | FAIL | 15.05 | 972 | -6.77 | FAIL | 23.05 / 23.05 | never / 1473 | 688d81b6 |
| step_pitch_j4_s3 | pitch | 3 | 4 | 13.81 | never | -6.56 | FAIL | 13.81 | 677 | -6.46 | FAIL | 14.60 / 14.60 | never / 688 | 688d81b6 |
| step_roll_j8_s1 | roll | 1 | 8 | 44.15 | never | -6.84 | FAIL (reported only) | 44.15 | 889 | -6.74 | FAIL (reported only) | 44.82 / 44.82 | 1028 / 1023 | 688d81b6 |
| step_pitch_j8_s1 | pitch | 1 | 8 | 44.61 | 986 | -7.48 | FAIL (reported only) | 44.61 | 983 | -7.40 | FAIL (reported only) | 56.21 / 56.20 | 1014 / 1010 | 688d81b6 |

## Summary
- Gated jerk-4 pass count: key 1 0 of 6, key 2 0 of 6. Jerk-8 rows reported only, both FAIL.
- Overshoot (key 1, filtered) jerk 4: 13.77 % to 24.03 %; 5 % limit missed on every row. Key 2 identical to 0.01 pp.
- Settle (key 1): never on 5 of 6 jerk-4 rows, 1012 ms on roll s3; key 2 gives times 677 to 972 ms on all jerk-4 rows, none within 450 ms.
- Steady gap -5.89 % to -7.02 % (jerk 4); reported only.
- Versus S494 (95a59131, same cells) k1 overshoot: roll j4 s1 22.4->13.8, s2 23.7->24.0, s3 23.8->23.0; pitch j4 s1 14.9->13.9, s2 23.1->15.1, s3 14.6->13.8. Pass count 0 of 6 in both sets.
- Jerk 8 overshoot: roll 44.15 % (S494 44.82 %), pitch 44.61 % (S494 56.21 %).

## Validity
All 8 flights rc 0 (step_status.txt), sha 688d81b6 on each run.json, scorer exit codes 0, a_sp 2.6277 m/s^2 and jerk as scheduled on every row. Nav-state and driver-log checks not repeated here.
