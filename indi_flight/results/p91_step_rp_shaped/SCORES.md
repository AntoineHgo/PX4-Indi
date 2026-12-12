# P9.1 G2.STEP_RP shaped roll/pitch acceleration step: scores

Binary: `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 `7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06` (freeze 8bd32ce9).
step_fly.sh copy sha pin corrected 356c9d3a -> 7dd93a74 (freeze 8bd32ce9) by the orchestrator.

Flight runs: `build/p91_step_rp_shaped/<run>/` (flight.ulg, steps.json, driver.log). All runs: nav_state 23 throughout the step, steps.json jerk as scheduled (4.0 or 8.0). Shipped 4040 defaults, no TUNE. Shaped ramp, a_sp 2.628 m/s^2.

Raw scorer output: `k1_<run>.txt` (key 1) and `k2_<run>.txt` (key 2) in this folder.

## Table

Columns: OS = filtered overshoot (limit 5 %); settle = filtered, from t_re, vs a_f +-2 % (limit 450 ms); a_f in m/s^2; gap = (a_f - a_sp)/a_sp; PASS/FAIL per key.

| run | axis | seed | jerk | k1 OS % | k1 settle ms | k1 a_f | k1 gap % | k1 PASS/FAIL | k2 OS % | k2 settle ms | k2 a_f | k2 gap % | k2 PASS/FAIL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| step_roll_j4_s1 | roll | 1 | 4 | 25.02 | never | 2.461 | -6.33 | FAIL | 25.02 | 778 | 2.4647 | -6.20 | FAIL |
| step_roll_j4_s2 | roll | 2 | 4 | 24.25 | 1498 | 2.443 | -7.04 | FAIL | 24.25 | 700 | 2.4471 | -6.87 | FAIL |
| step_roll_j4_s3 | roll | 3 | 4 | 14.85 | 979 | 2.432 | -7.44 | FAIL | 14.85 | 657 | 2.4366 | -7.27 | FAIL |
| step_pitch_j4_s1 | pitch | 1 | 4 | 23.67 | never | 2.438 | -7.22 | FAIL | 23.67 | 691 | 2.4424 | -7.05 | FAIL |
| step_pitch_j4_s2 | pitch | 2 | 4 | 15.04 | never | 2.458 | -6.46 | FAIL | 15.04 | 721 | 2.4618 | -6.31 | FAIL |
| step_pitch_j4_s3 | pitch | 3 | 4 | 24.09 | never | 2.459 | -6.44 | FAIL | 24.08 | 721 | 2.4616 | -6.32 | FAIL |
| step_roll_j8_s1 | roll | 1 | 8 | 39.46 | 769 | 2.451 | -6.74 | FAIL (reported only) | 39.46 | 773 | 2.4537 | -6.62 | FAIL (reported only) |
| step_pitch_j8_s1 | pitch | 1 | 8 | 40.55 | 764 | 2.449 | -6.82 | FAIL (reported only) | 40.55 | 768 | 2.4523 | -6.67 | FAIL (reported only) |

Filtered settle against a_sp (key 2, reported): "never" on all 8 runs. Hold after ramp 1500 ms on all runs.

## Key disagreements

- Overshoot: agrees to 0.01 pp on all rows.
- a_f: key 1 lower by 0.003 to 0.022 m/s^2 on every row.
- Gap: key 1 more negative by 0.1 to 0.4 pp on every row.
- Settle ms: disagrees on all 8 rows.
  - Key 1 says "never" where key 2 gives a time: roll_j4_s1 (key 2 778), pitch_j4_s1 (691), pitch_j4_s2 (721), pitch_j4_s3 (721).
  - Large differences: roll_j4_s2 (key 1 1498, key 2 700), roll_j4_s3 (979 vs 657).
  - Close: roll_j8_s1 (769 vs 773), pitch_j8_s1 (764 vs 768).
- Verdicts: both keys agree on FAIL for all 8 rows (overshoot above 5 % on every run). The settle disagreement does not change any PASS/FAIL.

## Oddities

- Key 1 `ramp ms` column reads about 55 000 to 56 000 on every run. The timestamps give about 660 ms (the scheduled ramp for jerk 4 is 657 ms, jerk 8 is about 330 ms). This looks like a units bug in key 1's ramp field. It does not feed the verdict as far as I checked, but it is not corrected here.
- Tilt peak about 25 deg on jerk 4 and 24 deg on jerk 8 (key 1 table); not scored.

## Commands

```
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh roll 1 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh roll 2 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh roll 3 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh pitch 1 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh pitch 2 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh pitch 3 4
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh roll 1 8
bash indi_flight/results/p91_step_rp_shaped/step_fly.sh pitch 1 8
/usr/bin/python3 indi_flight/bench/g2_step_rp_accel.py --shaped build/p91_step_rp_shaped/<run>
/usr/bin/python3 indi_flight/bench/g2_step_rp_accel_key2.py --shaped build/p91_step_rp_shaped/<run>/flight.ulg
```
