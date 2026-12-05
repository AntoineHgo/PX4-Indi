# S335 ACT_TC fix pre-test (owner directive 2026-12-05 evening, items 1-2)

## Change
`param set-default MC_INDI_ACT_TC 0.033` added after MC_INDI_THR_HOV in ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in on pr/indi-control. Nominal confirmed: the v1 airframe on feat/indi-flight sets 0.033; D-ACTC-RULE sets ACT_TC = identified tau_sym (0.033 nominal, same value). Both logs show MC_INDI_ACT_TC = 0.033 in initial_parameters (no change during flight).
- Commit (not pushed): pr/indi-control 715240e7441a1d7ebb35b94f296c7e8ec4afd3bf (`fix(airframes): set identified MC_INDI_ACT_TC for the 5-inch quad`).
- Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 a350c261697280a2b296853cce81bb01a1d965197fc506733a6308faf575f94d, built 2026-12-05 12:52:36 from HEAD 715240e744 (Docker, `run_wt_control.sh -n s335_build -t 1800 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`, rc 0, 285/285).

## Commands
Flights (absolute out dir to avoid the doubled build/ path of S330 run 1), per cell in {roll, pitch}:

    indi_flight/bench/run_wt_control.sh -n s335_<cell> -t 132 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 $PWD/indi_flight/results/p6_g2_rate_s329/drive.py 4 $PWD/build/p6_actc_fix_s335/<cell> 1 <axis> 10 0.003 800

Both exit 0, 45 s wall, injector updates 24001. Raw logs: build/p6_actc_fix_s335/<cell>/ (not in repo).
Key 1: `python3 indi_flight/bench/g2_rate_cell.py build/p6_actc_fix_s335/<cell> --axis <axis> --rate-hz 800 --out-json <cell>_key1.json` (as SCORES_KEY1.md).
Key 2: `python3 indi_flight/bench/g2_rate_key2_cli.py build/p6_actc_fix_s335/roll_800_s1 build/p6_actc_fix_s335/pitch_800_s1 --out-json key2.json` (as G2_RATE_KEY2.md).

## Table (GM dB / PM deg / DM ms)
| cell | key 1 | key 2 | old ACT_TC 0.05 (SCORES_KEY1.md) |
|---|---|---|---|
| roll_800_s1 | 10.35 / 44.11 / 21.92 | 10.34 / 44.12 / 21.94 | 9.52 / 43.44 / 19.53 |
| pitch_800_s1 | 10.38 / 44.17 / 21.98 | 10.37 / 44.18 / 22.00 | 9.49 / 43.40 / 19.55 |

All four scores valid (coherence >= 0.99). GM >= 6 dB and DM (limit 2.5 ms) pass; PM below the 46 deg line on both cells and both keys. The scorer's own PM threshold is 45 deg: also FAIL (pass=false).

## Step-1 verdict
STEP 1 NOT PASSED: PM 44.1 deg (roll) and 44.2 deg (pitch) < 46 deg on both keys; ACT_TC 0.033 raised PM by about 0.7 deg and GM by about 0.85 dB only. GM and DM pass.
