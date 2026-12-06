# P6.REFLY2 follow-up: freeze check and defaults diff

- Binary: `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`
  sha256 `0986b4b7ae3dd8db49a54b594f146fa0493c726188b8fb665f0affdd0966768c` (prefix matches)
- Git (`git -C /tmp/indi_pr_control log --oneline -1`): `f360337378 fix(mc_indi_control): use 0.2 s as the motor gain filter default`
- Freeze hashes: `indi_flight/results/p6_refly2/chain_freeze.sha256` (binary, the 6 bench/driver scripts called by chain.sh and chain_followup.sh)

## Command (same as DEFAULTS_DIFF.md, run through the runner)

```
indi_flight/bench/run_wt_control.sh -n s385_g7_<cell> -t 600 -- \
  "cd <repo> && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg <log> --allow MC_INDI_EN"
```

Per-log output: `indi_flight/results/p6_refly2/defaults_followup/<cell>.txt`

## Results (16 of 16 logs present, none missing)

| cell | flown check | flown-vs-shipped overrides | exit |
|---|---|---|---|
| g2accel_x_amp1.0_s1/s2/s3, g2accel_x_amp2.0_s1 | ok | MC_INDI_EN only (allowed) | 1 |
| g2accel_y_amp1.0_s1/s2/s3 | ok | MC_INDI_EN only (allowed) | 1 |
| g2step_roll_s1/s2/s3 | ok | MC_INDI_EN only (allowed) | 1 |
| g2step_pitch_s1/s2/s3 | ok | MC_INDI_EN only (allowed) | 1 |
| g2step_yaw_s1/s2/s3 | ok | MC_INDI_EN only (allowed) | 1 |

Flown check: 0 unallowed mismatches in all 16 logs, 36 MC_INDI_* params compared each.

## Caveat on exit code 1

Every run prints the same `mismatches: 6 (MC_INDI_ACT_TC:ii, MC_INDI_EN:iii, MC_INDI_K_P:i, MC_INDI_K_R:i, MC_INDI_K_Y:i, MC_INDI_W_MAX:ii)`
and `G7(c) fails on 12 class (i) mismatches`. This is the comparison of the repo yaml defaults against
`indi_flight/results/g5_freeze_s157/params.params` (the script default), not the flown logs. It is identical
across all 16 logs and matches the first-log run in DEFAULTS_DIFF.md, so it is not caused by these flights.
The flown-log check itself passes ("flown check ok"). No gate file (`g7_gate.ok`) was written by this run.

## Missing logs

None.
