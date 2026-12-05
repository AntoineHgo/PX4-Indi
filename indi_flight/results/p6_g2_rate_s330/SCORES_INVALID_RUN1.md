# S330 G2.RATE batch: scores

Key 1 run on all 15 cells (`indi_flight/bench/g2_rate_cell.py`, `--axis`, `--rate-hz`, same as S329). No cell produced a margin.
Key 2 not run: no standalone key-2 scorer CLI exists in the repo (`g2_key2_outer_s164.py` is a self-test / S163 comparison; `g2_plateau_key2_s175` has no per-log entry point). Its margin functions are called inside key 1 only, so no independent key-2 number is available. No `metrics_*_key2.json` written.

Cause (all cells): `disturbance.csv` has a header only (0 rows). `disturbance_summary.json` in every cell reports `"updates": 0`. The torque injector never applied a wrench, so there is no excitation to score. Key 1 refuses each cell (INVALID, exit 2). Nothing in these cells is a PASS or FAIL on margins.

Layout note: the injector outputs landed one level deeper, `build/g2_rate_s330/<cell>/build/g2_rate_s330/<cell>/`, because the driver's relative OUT path. The scorer inputs were staged by symlink in `build/g2_rate_s330_key1_in/<cell>/` (flight.ulg -> `z.ulg`, the same file as the larger rootfs ulg; csv/log/summary and run.json linked). This is the only change from the S329 invocation (log path). No file under `indi_flight/bench/` was edited.

| cell | valid key1 | valid key2 | GM dB key1 | PM deg key1 | DM ms key1 | pass/fail key1 | error |
|---|---|---|---|---|---|---|---|
| roll_800_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | disturbance.csv empty (0 rows), updates 0 |
| pitch_800_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| yaw_800_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| roll_800_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| pitch_800_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| yaw_800_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| roll_400_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| pitch_400_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| yaw_400_s1 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| roll_400_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| pitch_400_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| yaw_400_s2 | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| roll_267_s1 (reported only) | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| pitch_267_s1 (reported only) | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |
| yaw_267_s1 (reported only) | INVALID | not run | n/a | n/a | n/a | n/a (INVALID) | same |

Count of 800/400 cells passing on both keys: 0 of 12 (all INVALID).
Failing cells (metric): none scored as FAIL. All 12 800/400 cells are INVALID (no torque data), so GM/PM/DM are not evaluated.
Key disagreements: none measurable (key 2 not run).

Per-cell key-1 JSON: `indi_flight/results/p6_g2_rate_s330/metrics_<cell>_key1.json` (15 files, verdict INVALID with the refusal flag). The OverflowError hole-report crash did not occur (the scorer refuses before the hole report).
