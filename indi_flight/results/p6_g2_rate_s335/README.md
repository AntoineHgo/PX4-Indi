# S335 P6.G2.RATE roll/pitch margin cells with ACT_TC 0.033, K_R/K_P 7.0

## Binary / HEAD
- Worktree /tmp/indi_pr_control, HEAD bd0c93e7e0eda8b96cba37815b82aeec55d68c0a (clean).
- Airframe 4040_gz_quad5in sets MC_INDI_ACT_TC 0.033, MC_INDI_K_R 7.0, MC_INDI_K_P 7.0 (lines 59-61).
- Rebuild: `indi_flight/bench/run_wt_control.sh -n s335_build -t 1800 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`, rc 0, `[8/8] Linking`, 2026-12-05 13:02. Log: build/g2_rate_s335/build_stdout.log.
- px4 sha256: be8d4a6bf287190c811efdbcb497dfcec3ee2083020f0376d09fae9ec06d9c04 (build/px4_sitl_indi/bin/px4).

## Commands
Per cell, as batch.sh of p6_g2_rate_s330 with absolute output dir, no parameter overrides, one flight at a time, stray px4-indi-* containers stopped before each flight:

    indi_flight/bench/run_wt_control.sh -n s335_<cell> -t 132 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_g2_rate_s329/drive.py 4 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/g2_rate_s335/<cell> <seed> <axis> 10 0.003 <rate>

Cells: roll/pitch at 800 Hz seeds 1-2, 400 Hz seeds 1-2, 267 Hz seed 1 (10 flights). Yaw not flown.
Driver: /tmp/claude-1001/-home-ahugo-Documents-Drotek-Codes-PX4-Indi/869d29c9-563b-4c78-bb9d-ab4805b941b5/scratchpad/run_g2_s335.sh. Progress: build/g2_rate_s335/PROGRESS.txt.
Key 1: `python3 indi_flight/bench/g2_rate_cell.py build/g2_rate_s335/<cell> --axis <axis> --rate-hz <rate> --out-json <cell>_key1.json`
Key 2: `python3 indi_flight/bench/g2_rate_key2_cli.py build/g2_rate_s335/roll_800_s1 build/g2_rate_s335/pitch_800_s1 --out-json key2_800_s1.json` (and the same for the other seed/rate pairs).

## Flight table (GM dB / PM deg / DM ms)
| cell | params ok | key 1 | key 2 | valid |
|---|---|---|---|---|
| roll_800_s1 | 7.0 / 7.0 / 0.033 ok | 11.37 / 48.82 / 26.55 | 11.36 / 48.82 / 26.57 | key1 True, key2 True |
| pitch_800_s1 | 7.0 / 7.0 / 0.033 ok | 11.30 / 48.75 / 26.58 | 11.29 / 48.76 / 26.60 | key1 True, key2 True |
| roll_800_s2 | 7.0 / 7.0 / 0.033 ok | 11.41 / 48.64 / 26.51 | 11.40 / 48.61 / 26.52 | key1 True, key2 True |
| pitch_800_s2 | 7.0 / 7.0 / 0.033 ok | 11.32 / 48.64 / 26.53 | 11.30 / 48.62 / 26.53 | key1 True, key2 True |
| roll_400_s1 | 7.0 / 7.0 / 0.033 ok | 10.94 / 49.02 / 29.50 | 10.97 / 49.04 / 29.52 | key1 True, key2 True |
| pitch_400_s1 | 7.0 / 7.0 / 0.033 ok | 9.52 / 48.92 / 29.41 | 9.54 / 48.95 / 29.44 | key1 True, key2 True |
| roll_400_s2 | 7.0 / 7.0 / 0.033 ok | 9.55 / 49.08 / 29.63 | 9.57 / 49.10 / 29.66 | key1 True, key2 True |
| pitch_400_s2 | 7.0 / 7.0 / 0.033 ok | 11.03 / 49.20 / 29.67 | 11.05 / 49.21 / 29.68 | key1 True, key2 True |
| roll_267_s1 | 7.0 / 7.0 / 0.033 ok | 10.09 / 49.53 / 32.79 | 10.14 / 49.57 / 32.84 | key1 True, key2 True |
| pitch_267_s1 | 7.0 / 7.0 / 0.033 ok | 10.08 / 49.35 / 32.65 | 10.12 / 49.39 / 32.69 | key1 True, key2 True |

Flights: all 10 exit 0, 44-46 s wall (build/g2_rate_s335/PROGRESS.txt). Params read from each z.ulg initial_parameters: MC_INDI_K_R 7.0, MC_INDI_K_P 7.0, MC_INDI_ACT_TC 0.033 in every cell.
Key 2 rows are per axis (roll first, pitch second) in key2_<rate>_<seed>.json. Summary: scores_s335.json (this folder). Raw logs: build/g2_rate_s335/<cell>/.

## Verdict (GATES: GM >= 6 dB, PM >= 45 deg, DM limit 2.5 ms)
- 800 Hz, seeds 1-2, roll and pitch, both keys: PASS. GM 11.3-11.4 dB, PM 48.6-48.8 deg, DM 26.5 ms.
- 400 Hz, seeds 1-2, roll and pitch, both keys: PASS. GM 9.5-11.1 dB, PM 48.9-49.2 deg, DM 29.4-29.7 ms.
- 267 Hz seed 1 (reported only): PASS. GM 10.1 dB, PM 49.4-49.5 deg, DM 32.7-32.8 ms.
- No cell below 46 deg. The lowest PM is 48.6 deg (800 Hz seed 2, both axes).
- Key 1 and key 2 agree within 0.05 dB and 0.1 deg on every cell.
- Scope: the verdict covers the roll and pitch G2.RATE cells only. Yaw was not flown.
