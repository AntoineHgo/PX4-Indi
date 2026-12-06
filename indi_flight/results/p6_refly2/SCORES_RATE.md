# G2.RATE re-fly scores (p6_refly2, 15 cells, S337 method)

Limits (GATES G2): GM >= 6 dB, PM >= 45 deg, DM >= 2 control periods (2.5 / 5 / 7.5 ms at 800 / 400 / 267 Hz) plus telemetry latency as the scripts apply it. Verdicts are the scripts' own `pass` and `valid` flags. Holes: `in window` = gaps > 5 ms on sim/controller topics (sim_ground_truth, sensor_gyro, *groundtruth*, vehicle_angular_velocity, vehicle_torque_setpoint, actuator_motors, vehicle_local_position_setpoint) inside key1 `window_s`; `whole log` = hole_report.py overall verdict. Holes are flagged, not used to drop a cell.

| cell | key 1 GM/PM/DM(ms) | key 1 verdict | key 2 GM/PM/DM(ms) | key 2 verdict | keys agree? | holes (in window >5 ms / whole-log hole_report) |
|---|---|---|---|---|---|---|
| pitch_267hz_s1 | 9.73 / 46.99 / 29.86 | PASS | 9.78 / 47.03 / 29.90 | PASS | yes | 0 / FAIL |
| pitch_400hz_s1 | 9.13 / 46.65 / 26.91 | PASS | 9.15 / 46.65 / 26.92 | PASS | yes | 0 / FAIL |
| pitch_400hz_s2 | 9.13 / 46.61 / 26.74 | PASS | 9.14 / 46.63 / 26.77 | PASS | yes | 0 / pass |
| pitch_800hz_s1 | 10.85 / 46.41 / 24.18 | PASS | 10.83 / 46.40 / 24.19 | PASS | yes | 0 / pass |
| pitch_800hz_s2 | 10.81 / 46.32 / 24.07 | PASS | 10.80 / 46.32 / 24.09 | PASS | yes | 15 / FAIL |
| roll_267hz_s1 | 9.66 / 46.93 / 29.77 | PASS | 9.71 / 47.00 / 29.82 | PASS | yes | 26 / pass |
| roll_400hz_s1 | 9.10 / 46.48 / 26.66 | PASS | 9.12 / 46.51 / 26.70 | PASS | yes | 0 / pass |
| roll_400hz_s2 | 9.10 / 46.52 / 26.72 | PASS | 9.12 / 46.54 / 26.74 | PASS | yes | 0 / FAIL |
| roll_800hz_s1 | 10.87 / 46.43 / 24.20 | PASS | 10.85 / 46.43 / 24.21 | PASS | yes | 5 / pass |
| roll_800hz_s2 | 10.83 / 46.24 / 24.04 | PASS | 10.82 / 46.23 / 24.04 | PASS | yes | 0 / pass |
| yaw_267hz_s1 | 11.49 / 52.00 / 31.80 | PASS | 11.58 / 52.03 / 31.82 | PASS | yes | 8 / FAIL |
| yaw_400hz_s1 | 11.31 / 50.95 / 28.21 | PASS | 11.34 / 50.99 / 28.25 | PASS | yes | 8 / pass |
| yaw_400hz_s2 | 11.45 / 51.09 / 28.25 | PASS | 11.49 / 51.10 / 28.27 | PASS | yes | 0 / FAIL |
| yaw_800hz_s1 | 10.67 / 49.86 / 25.01 | PASS | 10.66 / 49.84 / 25.01 | PASS | yes | 0 / pass |
| yaw_800hz_s2 | 10.66 / 50.09 / 25.15 | PASS | 10.68 / 50.11 / 25.18 | PASS | yes | 0 / pass |

## Summary
1. Key 1 (g2_rate_cell.py): 15/15 PASS. Key 2 (g2_rate_key2_cli.py): 15/15 PASS. Both keys PASS on all 15 cells.
2. Worst PM: key 1 46.24 deg (g2rate_roll_800hz_amp0.003_s2); key 2 46.23 deg (g2rate_roll_800hz_amp0.003_s2). Keys agree within 0.2 dB / 0.2 deg / 0.2 ms on every cell.
3. Disagreements: none. Holes: in-window >5 ms events on 5 cells (max 26 on roll_267hz_s1, 15 on pitch_800hz_s2); whole-log hole_report FAIL on 6 cells (pitch_267hz_s1, pitch_400hz_s1, pitch_800hz_s2, roll_400hz_s2, yaw_267hz_s1, yaw_400hz_s2), flagged, not dropped.

Comparison: S337 worst PM was 46.19 deg (roll_800_s2, key 1). Re-fly worst PM is 46.24 deg (roll_800hz_s2, key 1) and 46.23 deg (key 2): +0.05 deg, same cell, same limit margin.

## Commands (repo root; pyulog via `indi_flight/bench/run_wt_control.sh -t 600 -- "cd <repo> && ..."`)
Per cell, O = `build/p6_refly2/work/<cell>`, OUT = `indi_flight/results/p6_refly2/<cell>`, AXIS/RATE from the cell name:
```
python3 indi_flight/bench/g2_rate_cell.py $O --axis AXIS --rate-hz RATE --out-json $OUT/key1.json
python3 indi_flight/bench/g2_rate_key2_cli.py $O --axis AXIS --rate-hz RATE --out-json $OUT/key2.json
python3 indi_flight/bench/hole_report.py $O/z.ulg --out $OUT/hole.json   # rc=1 is the whole-log FAIL verdict, json still written
python3 -I <win_holes.py> $O/z.ulg $OUT/key1.json $OUT/hole.json          # adds holes_in_window (pyulog gap scan, window from key1)
```
Deviations from README line 56: key 2 needs `--axis/--rate-hz` (cell dir names do not parse as `<axis>_<rate>_s<seed>`); hole_report needs the `.ulg` (run dir has no flight.ulg). Driver script: scratchpad `score_rate.sh`. Holes-in-window counting is a new scan, not the S337 tool (S337 tool not found in repo), so counts are not directly comparable to S337's `holes_in_window.txt`.

Status (S366): margins PASS 15/15 both keys, but the leaf is NOT closed. The in-window hole column comes from an unkeyed scratch scan (not in the repo). GATES G2 still needs, for the cells with a hole > 10 ms in the window, the "result unchanged without it" check, and a re-fly per the GATES rule for the whole-log hole FAILs.
