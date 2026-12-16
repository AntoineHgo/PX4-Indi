# G2.STEP_RP shaped roll/pitch step, R5 re-fly on freeze 95a59131 (p12): scores

Binary (as recorded per cell in build/p12_step/<cell>/run.json): `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 `733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647`. The sha is the one the flights recorded; it was not checked against freeze 95a59131 here.
Comparison column = p98 R5 flights (`results/p98_refly/step_rp_r5/SCORES.md`, commit ca68c70131, "on ba446c3a"). That SCORES.md header gives sha 3d97667b; the commit message gives ba446c3a. The p98 numbers below are copied from that table unchanged.
8 flights, same cells and order as p98 R5 (roll and pitch at jerk 4 seeds 1-3, jerk 8 seed 1 per axis).

Gate: GATES.md, "Owner amendment 2026-12-12 G2.STEP_RP (post-result): shaped acceleration step" (DECISIONS D-OWNER-STEPRP-SHAPED). Per key: overshoot (filtered, against a_sp) <= 5 %, settle (filtered, from t_re, vs a_f +-2 %) <= 450 ms. Every jerk-4 seed must pass. Jerk-8 rows are reported only. Steady gap (a_f - a_sp)/a_sp is reported, not gated.

Scorers (unedited, /usr/bin/python3, run from the repo root):
- key 1: `indi_flight/bench/g2_step_rp_accel.py build/p12_step/<cell>` -> `k1_<cell>.txt`
- key 2: `indi_flight/bench/g2_step_rp_accel_key2.py --shaped build/p12_step/<cell>/flight.ulg` -> `k2_<cell>.txt`

Columns: OS = filtered overshoot %; settle = filtered settle ms (key 1 `settle_f`, key 2 `settle` vs a_f); gap = filtered steady gap %. Settle "never" = not inside the band before the end of the hold.

## Table

| run | axis | seed | jerk | k1 OS % | k1 settle ms | k1 gap % | k1 PASS/FAIL | k2 OS % | k2 settle ms | k2 gap % | k2 PASS/FAIL | p98 R5 k1 OS / settle / gap | p98 R5 k2 OS / settle / gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| step_roll_j4_s1 | roll | 1 | 4 | 22.39 | 1027 | -6.81 | FAIL | 22.39 | 725 | -6.74 | FAIL | 24.58 / 1496 / -6.84 | 24.58 / 751 / -6.68 |
| step_roll_j4_s2 | roll | 2 | 4 | 23.66 | 1324 | -7.59 | FAIL | 23.66 | never | -7.50 | FAIL | 14.13 / never / -6.40 | 14.13 / 739 / -6.25 |
| step_roll_j4_s3 | roll | 3 | 4 | 23.79 | never | -6.60 | FAIL | 23.79 | 985 | -6.50 | FAIL | 23.47 / 979 / -6.92 | 23.47 / 973 / -6.81 |
| step_pitch_j4_s1 | pitch | 1 | 4 | 14.89 | never | -6.59 | FAIL | 14.89 | 687 | -6.47 | FAIL | 25.25 / never / -7.27 | 25.25 / 720 / -7.13 |
| step_pitch_j4_s2 | pitch | 2 | 4 | 23.05 | never | -7.12 | FAIL | 23.05 | 1473 | -7.04 | FAIL | 15.18 / never / -6.80 | 15.18 / 1448 / -6.64 |
| step_pitch_j4_s3 | pitch | 3 | 4 | 14.60 | never | -6.47 | FAIL | 14.60 | 688 | -6.34 | FAIL | 14.58 / never / -6.82 | 14.58 / 655 / -6.66 |
| step_roll_j8_s1 | roll | 1 | 8 | 44.82 | 1028 | -7.56 | FAIL (reported only) | 44.82 | 1023 | -7.45 | FAIL (reported only) | 41.59 / 988 / -7.54 | 41.59 / 979 / -7.39 |
| step_pitch_j8_s1 | pitch | 1 | 8 | 56.21 | 1014 | -7.52 | FAIL (reported only) | 56.20 | 1010 | -7.43 | FAIL (reported only) | 55.39 / 976 / -7.22 | 55.39 / 965 / -7.09 |

## Summary

- Key 1 PASS: 0 of 8 (0 of 6 jerk-4 seeds). Key 2 PASS: 0 of 8 (0 of 6 jerk-4 seeds).
- Overshoot fails on all 8 flights on both keys. Jerk 4 range 14.6 % to 23.8 %; worst jerk-4 cell roll j4 s3 at 23.8 %. Worst overall (jerk 8, reported only) pitch j8 s1 at 56.2 %.
- Settle fails on all 8 on both keys. Key 1: "never" on 4 rows, else 1014 to 1324 ms. Key 2 (vs a_f): "never" on 1 row, else 687 to 1473 ms. None inside 450 ms.
- Steady gap -6.34 % to -7.59 % on both keys (key 1 is more negative by 0.07 to 0.13 pp per row).
- Key agreement: overshoot identical to 0.01 pp on all 8 rows. Gap differs by 0.07 to 0.13 pp. Settle disagrees on 5 rows (one key "never", the other a time: roll j4 s2, roll j4 s3, pitch j4 s1, s2, s3). On the other 3 rows both keys give times, differing by 4 to 302 ms (roll j4 s1 302 ms; the two jerk-8 rows within 5 ms). Settle does not change any verdict, because overshoot already fails every row.
- Versus p98 R5 (same cells, same gate): the overshoot pattern repeats only in part. Per-seed values differ, e.g. roll j4 s2 23.7 % here vs 14.1 % in p98, roll j4 s3 23.8 % vs 23.5 %, pitch j4 s1 14.9 % vs 25.3 %, pitch j4 s2 23.1 % vs 15.2 %. Jerk-8 overshoot: roll 44.8 % (p98 41.6 %), pitch 56.2 % (p98 55.4 %). Pass count is 0 of 8 in both sets.

## Validity

All 8 flights: rc 0 (status.txt), ulg present under build/p12_step/<cell>/, scorer output shows jerk 4.00 or 8.00 as scheduled and a_sp 2.6277 m/s^2 on every row, `steps.json` `edges_logged_as_applied` true on all 8. nav_state and driver-log checks were not repeated here (those are in the p98 R5 validity notes and the p12 step README). No invalid flights found. Scorer exit codes all 0, no scorer errors.
