# G2.STEP_RP shaped roll/pitch step, freeze 4d47c8d3 (p16 re-fly): scores

Binary sha256 prefix in run.json: cdb0d9c4 on all 55 G2/G4 and STEP_RP cells (firmware 4d47c8d3b3). Scorers unedited, /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps (rebuilt with pip --target), host, no docker. Criteria: GATES.md S521 (limits of the 84a82071 re-fly). Drivers: score_scripts/ (run_r2r4.sh, run_g4.sh, gen.py). "v4" = r3f value of the same cell (freeze 84a82071, binary 688d81b6). Raw flights under build/p16_refly/step/. Flight loop status: p16_refly/step_status.txt (8 rows, all rc 0).
Scorers: key 1 `indi_flight/bench/g2_step_rp_accel.py <run dir>`, key 2 `indi_flight/bench/g2_step_rp_accel_key2.py --shaped <flight.ulg>`. Outputs in build/p16_refly/score/step/.
Gate as in step_rp/SCORES.md (GATES.md G2.STEP_RP owner amendment 2026-12-12): overshoot (filtered) <= 5 %, settle (filtered, from t_re) <= 450 ms, every jerk-4 seed must pass. Jerk 8 reported only.

## Table
| run | axis | seed | jerk | k1 OS % | k1 settle ms | k1 gap % | k1 PASS/FAIL | k2 OS % | k2 settle ms | k2 gap % | k2 PASS/FAIL | v4 k1 OS % / k2 OS % | v4 k1 settle / k2 settle | sha |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| step_roll_j4_s1 | roll | 1 | 4 | 15.01 | never | -6.37 | FAIL | 15.01 | 701 | -6.24 | FAIL | 13.77 / 13.77 | never / 686 | cdb0d9c4 |
| step_roll_j4_s2 | roll | 2 | 4 | 14.10 | never | -6.72 | FAIL | 14.10 | 705 | -6.62 | FAIL | 24.03 / 24.03 | never / 967 | cdb0d9c4 |
| step_roll_j4_s3 | roll | 3 | 4 | 14.72 | 1450 | -7.09 | FAIL | 14.72 | 958 | -6.97 | FAIL | 22.98 / 22.98 | 1012 / 1006 | cdb0d9c4 |
| step_pitch_j4_s1 | pitch | 1 | 4 | 23.45 | never | -7.18 | FAIL | 23.45 | 700 | -7.08 | FAIL | 13.91 / 13.91 | never / 681 | cdb0d9c4 |
| step_pitch_j4_s2 | pitch | 2 | 4 | 23.68 | never | -6.71 | FAIL | 23.68 | 984 | -6.62 | FAIL | 15.05 / 15.05 | never / 972 | cdb0d9c4 |
| step_pitch_j4_s3 | pitch | 3 | 4 | 22.63 | never | -7.07 | FAIL | 22.63 | 892 | -6.98 | FAIL | 13.81 / 13.81 | never / 677 | cdb0d9c4 |
| step_roll_j8_s1 | roll | 1 | 8 | 46.38 | 1053 | -7.36 | FAIL (reported only) | 46.38 | never | -7.25 | FAIL (reported only) | 44.15 / 44.15 | never / 889 | cdb0d9c4 |
| step_pitch_j8_s1 | pitch | 1 | 8 | 43.72 | 999 | -7.17 | FAIL (reported only) | 43.72 | 996 | -7.05 | FAIL (reported only) | 44.61 / 44.61 | 986 / 983 | cdb0d9c4 |

## Summary
- Gated jerk-4 pass count: key 1 0 of 6, key 2 0 of 6 (v4 0 of 6 both). Jerk-8 rows reported only, both FAIL.
- Overshoot (filtered, both keys equal) jerk 4: 14.10 % to 23.68 % against 5 %. Jerk 8: roll 46.38 %, pitch 43.72 %.
- Settle: key 1 never on 5 of 6 jerk-4 rows, 1450 ms on roll s3; key 2 gives 700 to 984 ms on all jerk-4 rows. None within 450 ms. Keys differ in the settle number (also roll s3: 1450 vs 958 ms, and roll j8: 1053 vs never); PASS/FAIL agrees on every row.
- Steady gap jerk 4: -6.24 % to -7.18 %, reported only.

## Validity
All 8 flights rc 0, sha cdb0d9c4 on each run.json, scorer exit codes 0. Nav-state and driver-log checks not repeated here.
