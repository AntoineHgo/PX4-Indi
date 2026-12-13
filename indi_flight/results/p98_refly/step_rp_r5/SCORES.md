# G2.STEP_RP shaped roll/pitch step, R5 re-fly on the 3d97667b freeze: scores

Binary: `/tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4`, sha256 `3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a`.
Comparison column = P9.1 flights on freeze 8bd32ce9 (`results/p91_step_rp_shaped/SCORES.md`).
8 flights, not 9: the P9.1 SCORES.md table lists 8 cells (roll and pitch at jerk 4 seeds 1-3, and jerk 8 seed 1 for each axis).

Columns: OS = filtered overshoot (limit 5 %); settle = filtered, from t_re, vs a_f +-2 % (limit 450 ms); a_f in m/s^2; gap = (a_f - a_sp)/a_sp.
Limits per key: OS <= 5 %, settle <= 450 ms. Jerk-8 rows are reported only, as in P9.1.

## Table

| run | axis | seed | jerk | R5 k1 OS % | R5 k1 settle ms | R5 k1 a_f | R5 k1 gap % | R5 k1 PASS/FAIL | 8bd32ce9 k1 OS / settle / gap | R5 k2 OS % | R5 k2 settle ms | R5 k2 a_f | R5 k2 gap % | R5 k2 PASS/FAIL | 8bd32ce9 k2 OS / settle / gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| step_roll_j4_s1 | roll | 1 | 4 | 24.58 | 1496 | 2.448 | -6.84 | FAIL | 25.02 / never / -6.33 | 24.58 | 751 | 2.4523 | -6.68 | FAIL | 25.02 / 778 / -6.20 |
| step_roll_j4_s2 | roll | 2 | 4 | 14.13 | never | 2.459 | -6.40 | FAIL | 24.25 / 1498 / -7.04 | 14.13 | 739 | 2.4635 | -6.25 | FAIL | 24.25 / 700 / -6.87 |
| step_roll_j4_s3 | roll | 3 | 4 | 23.47 | 988 | 2.446 | -6.92 | FAIL | 14.85 / 979 / -7.44 | 23.47 | 973 | 2.4488 | -6.81 | FAIL | 14.85 / 657 / -7.27 |
| step_pitch_j4_s1 | pitch | 1 | 4 | 25.25 | never | 2.437 | -7.27 | FAIL | 23.67 / never / -7.22 | 25.25 | 720 | 2.4402 | -7.13 | FAIL | 23.67 / 691 / -7.05 |
| step_pitch_j4_s2 | pitch | 2 | 4 | 15.18 | never | 2.449 | -6.80 | FAIL | 15.04 / never / -6.46 | 15.18 | 1448 | 2.4532 | -6.64 | FAIL | 15.04 / 721 / -6.31 |
| step_pitch_j4_s3 | pitch | 3 | 4 | 14.58 | never | 2.449 | -6.82 | FAIL | 24.09 / never / -6.44 | 14.58 | 655 | 2.4527 | -6.66 | FAIL | 24.08 / 721 / -6.32 |
| step_roll_j8_s1 | roll | 1 | 8 | 41.59 | 988 | 2.430 | -7.54 | FAIL (reported only) | 39.46 / 769 / -6.74 | 41.59 | 979 | 2.4335 | -7.39 | FAIL (reported only) | 39.46 / 773 / -6.62 |
| step_pitch_j8_s1 | pitch | 1 | 8 | 55.39 | 976 | 2.438 | -7.22 | FAIL (reported only) | 40.55 / 764 / -6.82 | 55.39 | 965 | 2.4414 | -7.09 | FAIL (reported only) | 40.55 / 768 / -6.67 |

Pre-test (roll j4 s1, flown first): valid, scored before the rest were flown. Its row above is the same flight.

## Summary

- Key 1 PASS: 0 of 8. Key 2 PASS: 0 of 8.
- Overshoot fails on all 8 flights for both keys. Range 14.1 % to 55.4 %. Worst is pitch j8 s1 (55.4 %).
- Settle fails on all 8 for both keys. Key 1: "never" on 4 flights, else 976 to 1496 ms. Key 2 (filtered vs a_f): 655 to 1448 ms, none inside 450 ms.
- Gap is -6.25 % to -7.54 % on both keys (key 1 is more negative by about 0.1 to 0.4 pp on each row, as in P9.1).
- Compared with 8bd32ce9, the overshoot pattern repeats (about 14-15 % and about 23-25 % clusters) but the per-seed assignment does not: roll j4 s2 is 14.1 % here vs 24.3 % in P9.1, roll j4 s3 is 23.5 % vs 14.9 %, pitch j4 s3 is 14.6 % vs 24.1 %. Roll and pitch j4 s1 and pitch j4 s2 agree to within about 1 pp. Jerk-8 overshoot is 41.6 % (roll) and 55.4 % (pitch) here vs 39.5 % and 40.6 % in P9.1, so the jerk-8 pitch cell is the largest change.
- Gap moves by 0.0 to 0.8 pp per row (largest: roll j8 s1, -7.54 vs -6.74 in key 1). Settle differs widely on several rows, as it did between the two keys in P9.1.

## Validity

All 8 flights: nav_state 23 throughout, steps.json `edges_logged_as_applied` true, jerk as scheduled (4.0 or 8.0), `a_sp` 2.6277 m/s^2, ramp end at the scheduled time. No invalid flights.
