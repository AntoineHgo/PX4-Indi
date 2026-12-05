# G2.RATE re-fly (S330 run 2): key-1 scores

**This is key 1 only (`g2_rate_cell.py`). Key 2 is pending.** Margins come from the same code as key 1 (see KEY2_GAP.md); they are not an independent recompute.

## Set-up check
All 15 `disturbance.csv` files are non-empty (24002 lines each). No cell was rejected for an empty injector output.

## Command (per cell)
    python3 indi_flight/bench/g2_rate_cell.py build/g2_rate_s330/<axis>_<rate>_s<seed> --axis <axis> --rate-hz <rate> --out-json indi_flight/results/p6_g2_rate_s330/key1/<axis>_<rate>_s<seed>.json > indi_flight/results/p6_g2_rate_s330/key1/<axis>_<rate>_s<seed>.stdout

Run directly with python3 (no docker, no run_wt_control.sh wrapper). Thresholds from the script: GM >= 6 dB, PM >= 45 deg, DM >= 2 periods / rate + latency (2.5 ms at 800 Hz, 5.00 ms at 400 Hz, 7.49 ms at 267 Hz, the last from the script's `dm_min_s`).

## Table

| cell | valid | GM dB | PM deg | DM ms | crossover Hz | pass |
|---|---|---|---|---|---|---|
| roll_800_s1 | yes | 9.52 | 43.44 | 19.53 | 6.18 | FAIL |
| pitch_800_s1 | yes | 9.49 | 43.40 | 19.55 | 6.17 | FAIL |
| yaw_800_s1 | no | 16.68 | 76.97 | 178.82 | 1.20 | INVALID (not scored) |
| roll_800_s2 | yes | 9.51 | 43.45 | 19.60 | 6.16 | FAIL |
| pitch_800_s2 | yes | 9.52 | 43.32 | 19.51 | 6.17 | FAIL |
| yaw_800_s2 | yes | 16.67 | 76.99 | 178.81 | 1.20 | PASS |
| roll_400_s1 | yes | 7.81 | 43.73 | 21.81 | 5.57 | FAIL |
| pitch_400_s1 | yes | 7.76 | 43.87 | 21.88 | 5.57 | FAIL |
| yaw_400_s1 | no | 17.36 | 75.68 | 177.19 | 1.19 | INVALID (not scored) |
| roll_400_s2 | yes | 7.78 | 43.82 | 21.85 | 5.57 | FAIL |
| pitch_400_s2 | yes | 7.77 | 43.74 | 21.74 | 5.59 | FAIL |
| yaw_400_s2 | no | 17.33 | 75.51 | 177.36 | 1.18 | INVALID (not scored) |
| roll_267_s1 | yes | 8.35 | 44.78 | 24.65 | 5.05 | FAIL |
| pitch_267_s1 | yes | 8.40 | 44.64 | 24.53 | 5.06 | FAIL |
| yaw_267_s1 | no | 17.67 | 74.49 | 176.64 | 1.17 | INVALID (not scored) |

## Notes
- Yaw: 3 of 4 yaw cells are INVALID by the script's coherence flag (coherence < 0.9 within one decade of the crossover at about 7.5 to 8.5 Hz, "re-fly, not a failure"). The yaw crossover sits near 1.2 Hz in the numbers above, so the margins for yaw are not trusted. Only yaw_800_s2 is valid and passes.
- Hole report: `holes.pass = False` with no keys listed for roll_400_s1 and yaw_400_s2 (`holes` field in the JSON). roll_400_s1 is still marked valid; yaw_400_s2 is INVALID anyway.
- Failing valid cells fail on PM only (all 43.3 to 44.8 deg). GM and DM pass everywhere they are valid.
- The `label` field in the scorer output reads `z.ulg`; the run folders contain the log under that name. Not an error in the scoring, noted only.

## Min over valid cells (key 1)
- GM: 7.76 dB (pitch_400_s1)
- PM: 43.32 deg (pitch_800_s2)
- DM: 19.51 ms vs 2.50 ms threshold (pitch_800_s2)

Raw per-cell JSON and stdout: `indi_flight/results/p6_g2_rate_s330/key1/`.
