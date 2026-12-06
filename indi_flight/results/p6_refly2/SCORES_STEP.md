# P6.REFLY2.STEP scores: G2-STEP roll/pitch (acceleration step, Q55 A) and yaw, 9 cells

Binary: sha256 0986b4b7ae3dd8db49a54b594f146fa0493c726188b8fb665f0affdd0966768c (/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, checked now; chain_followup.sh refuses any other prefix). S343 values below are on 356c9d3a.
Logs: build/p6_refly2/work/<cell>/flight.ulg (symlinked as build/p6_refly2/<cell>.ulg); all 9 status lines rc=0 ok=yes (status_followup.txt). No cell is NOT-COMPUTED or INVALID.
Limits (GATES.md, as written): roll/pitch (Q55 A, truth horizontal accel vs setpoint, 10 Hz zero-phase) overshoot <= 5 %, 2 % settle <= 450 ms; yaw overshoot <= 5 %, 2 % settle <= 1350 ms, truth overshoot <= 5 %; every seed.
Both scorers' self-tests: SELFTEST PASS (g2_step_rp_accel.py, g2_step_rp_accel_key2.py). Yaw key-1 test functions were not re-run (unchanged bench files, no edits).

## Commands (outputs in this folder, per cell `<cell>.key1.txt`, `<cell>.key2.txt`; yaw also `.key1.json`, `.key2.stdout`)
```
python3 bench/g2_step_rp_accel.py --json-dir results/p6_refly2 build/p6_refly2/work/<cell>            # key 1 roll/pitch (also <cell>.json)
python3 bench/g2_step_rp_accel_key2.py build/p6_refly2/work/<cell>/flight.ulg                          # key 2 roll/pitch
python3 bench/g2_step_metrics.py --sp-source trajectory_setpoint <cell>.key1.json build/p6_refly2/work/<cell>   # key 1 yaw
python3 bench/t127_step_metrics_key.py --sp-source trajectory_setpoint build/p6_refly2/work/<cell> <cell>.key2.txt   # key 2 yaw
```

## STEP_RP (filtered values decide; settle "never" = outside +-2 % of a_sp at end of 1.5 s hold; a_sp 2.628 m/s2)
| cell | key1 OS % | key1 settle | key1 gap % | key2 OS % | key2 settle | key2 gap % | OS <= 5 | settle <= 450 | verdict (both keys) | S343 OS / gap |
|---|---|---|---|---|---|---|---|---|---|---|
| roll s1 | 5.15 | never | 9.40 | 5.15 | never | 9.40 | FAIL | FAIL | FAIL | 5.49 / 9.4 |
| roll s2 | 3.87 | never | 8.34 | 3.87 | never | 8.34 | ok | FAIL | FAIL | 5.02 / 9.3 |
| roll s3 | 4.57 | never | 8.79 | 4.57 | never | 8.79 | ok | FAIL | FAIL | 5.18 / 9.3 |
| pitch s1 | 5.66 | never | 7.97 | 5.66 | never | 7.98 | FAIL | FAIL | FAIL | 3.96 / 9.0 |
| pitch s2 | 5.17 | never | 8.90 | 5.17 | never | 8.90 | FAIL | FAIL | FAIL | 5.66 / 10.2 |
| pitch s3 | 6.23 | never | 9.42 | 6.23 | never | 9.41 | FAIL | FAIL | FAIL | 3.57 / 9.3 |
Unfiltered overshoot (reported): 5.08, 3.87, 4.57, 5.71, 5.18, 6.27 %. Tilt peak/mean over hold 21.9-22.2 / 15.6-15.8 deg.
Key agreement: 6/6 verdicts agree; overshoot differs <= 0.00 %-pt, gap <= 0.01 %-pt, settle "never" in both. Key 2 listed no disagreement.
Per-leaf verdict STEP_RP: **FAILED 6/6** (settle never reached in all six, steady acceleration 8.0-9.4 % below the setpoint; additionally overshoot > 5 % in 4 of 6: roll s1, pitch s1-s3).
Comparison with S343: steady gap 8.0-9.4 % vs 9.0-10.2 % (slightly smaller, still far above the 2 % band); overshoot range 3.87-6.23 vs 3.57-5.66 (roll s2/s3 now under 5 %, pitch s3 higher). The failure mode (never settles) is unchanged on the new binary.

## STEP_YAW (key 1 = est_* of g2_step_metrics.py; key 2 = est_g2/gt_g2 rows of t127_step_metrics_key.py)
| cell | k1 est OS % | k1 est settle ms | k1 truth OS % | k1 truth settle ms (reported) | k2 est OS % / settle | k2 gt OS % / settle | verdict | S343 est OS / settle |
|---|---|---|---|---|---|---|---|---|
| yaw s1 | 0.00 | 1041.25 | 0.00 | 2496.25 | 0.00 / 1041.2 | 0.00 / 2498.8 | PASS | 0.18 / 1012.5 |
| yaw s2 | 0.00 | 1058.75 | 0.00 | 1820.00 | 0.00 / 1058.8 | 0.00 / 1818.8 | PASS | 0.20 / 1035.0 |
| yaw s3 | 0.06 | 1008.75 | 0.00 | 1278.75 | 0.06 / 1008.8 | 0.00 / 1278.8 | PASS | 0.21 / 998.8 |
Key agreement: 3/3 agree (settle within 2.5 ms, overshoot identical to 0.01 %-pt). Estimated settle 1009-1059 ms vs limit 1350 (margin >= 291 ms); S343 998-1035 ms.
Per-leaf verdict STEP_YAW: **PASS 3/3** (same as S343). Note, not a pass condition: truth settle (reported only) is 1279-2496 ms, s1 and s2 above 1350; S343 had 1119-2914 ms (s2 2914), so this is not new. Estimator-minus-truth bias 0.58-1.18 deg.

## Unverified
- Seeds change only the harness run seed (as in S343); what they randomise was not inspected.
- G7 defaults-diff (g7_defaults_diff.py on these logs) not run here; DEFAULTS_DIFF.md in this folder covers the flown set separately.
- Yaw key-1 unit tests (test_g2_step_metrics.py) not re-run; yaw key-2 was run from the t127 scorer with the trajectory_setpoint source exactly as in S343.
