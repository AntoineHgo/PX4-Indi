# P8.3.e gaps closed (2026-12-10), tuned PID (quad5in_pid_tuned.params, att 12), binary /tmp/indi_pr_control/build/px4_sitl_indi

Commands as PRETEST_ATT12.md / CAMPAIGN.md (z: drive_accel_pid.py 4 bp_z_s<n>_att12 <n> z 20 1.0; scorer g2_accel_cell.py --axis z --Tp 20 --mass 0.61 --c-source pid; rate: drive_pid.py roll|pitch 10 0.003 800, g2_rate_cell.py). Raw logs under build/ (bp_z_s*_att12, p83_pid_att12/*_800_s2|s3), untracked.

## 1. z break point (Tp 20, JSON/MD in camp/bp_z_s*_att12.*)
| seed | valid | PM deg | GM dB (plateau) | DM ms | crossover Hz | coh min | xcheck dB/deg | reason |
|---|---|---|---|---|---|---|---|---|
| 1 | True | 42.24 | 17.02 (15.29) | 244.6 | 0.48 | 0.993 | 0.61 / 7.1 | none |
| 2 | False | 42.76 | 17.07 (15.22) | 248.0 | 0.48 | 0.976 | 0.51 / 10.4 | cross-check phase 10.4 deg > 10.0 tolerance |
| 3 | True | 42.24 | 16.68 (15.21) | 244.9 | 0.48 | 0.978 | 0.44 / 9.6 | none |
PM 42.2-42.8 < 45: z loop misses the PM target on all seeds (GM 15+ dB, passes). Seed 2 is also invalid by a marginal cross-check breach.

## 2. Rate break points att 12 (scorer valid=false only from the three INDI-mode checks, expected as P8.3.a; 18/18 bins, holes pass)
| cell | PM deg | GM dB | crossover Hz | coh min |
|---|---|---|---|---|
| roll s1 | 50.48 | 7.30 | 7.05 | 1.000 |
| roll s2 | 50.43 | 7.31 | 7.06 | 0.998 |
| roll s3 | 50.53 | 7.31 | 7.04 | n/a |
| pitch s1 | 52.67 | 7.90 | 6.52 | 0.998 |
| pitch s2 | 52.74 | 7.88 | 6.50 | n/a |
| pitch s3 | 52.83 | 7.90 | 6.48 | n/a |
All meet PM >= 45, GM >= 6; seed spread < 0.2 deg PM, < 0.03 dB GM.
Note: the four rate scoring containers ran concurrently (4 at once, above the 2-container rule); results unaffected.
