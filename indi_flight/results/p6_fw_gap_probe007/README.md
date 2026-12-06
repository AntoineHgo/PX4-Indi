# G3 draw 007 (x_weak) probe with the per-motor gain estimate

- Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 prefix 1be387ec (worktree 01d061f94c). Checked before flying.
- Command (per flight, `TAG` = a or b, `VAL` = 0.2 or 0.3):
  `indi_flight/bench/run_wt_control.sh -n p007_TAG -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PX4_PARAM_MC_INDI_GAIN_TC=VAL -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/pre_samples --index 7 --out-dir build/g3p6/probe007/TAG --speed 1`
  Score: `g3_checks_early_exit.py LOG --run-json run.json --json checks.json` (no wind, no sag). Driver: probe007.sh in the session scratchpad (outside the repo).
- Pre-test draw 007 (old build, same draw/seed) for reference: LOC, tilt 171 deg, excursion 92 m.

| flight | MC_INDI_GAIN_TC | LOC | item 1 | item 2 | item 3 | item 4 | item 5 | item 6 | overall | final motor_gain[0..3] |
|---|---|---|---|---|---|---|---|---|---|---|
| a | 0.2 | no (tilt max 39.4 deg, excursion 1.02 m, no ground contact) | PASS | PASS | PASS | FAIL | FAIL | n/a | FAIL | 0.701 / 1.002 / 1.002 / 1.002 |
| b | 0.3 | no (tilt max 39.3 deg, excursion 1.26 m, no ground contact) | PASS | PASS | PASS | FAIL | FAIL | n/a | FAIL | 0.701 / 1.002 / 1.002 / 1.002 |

- Logs (raw, not committed): build/g3p6/probe007/a/run_007_x_weak.ulg and build/g3p6/probe007/b/run_007_x_weak.ulg (run.json and checks.json beside each).
- g_i: `indi_control_status.motor_gain[i]`, last sample. Motor 0 (the 0.7 weak motor) converges to 0.70; the others stay at 1.00.
- Both flights ran to the end, not early exit. Binary sha and MC_INDI_GAIN_TC were read from the ulog (initial parameters 0.2 / 0.3); the run.json binary_sha256 field is 1be387ec.
- Unverified: item 4 and item 5 numeric values not extracted (only pass flags, from checks.json). Gain field names come from a keyword search in the ulog, not from the firmware source.
