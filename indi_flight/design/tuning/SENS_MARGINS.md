# +-20 % gain sensitivity, model margins around set B

Script: `bench/gain_margin_points.py` (reuses `g2accel_plant.py`: `plant_T(inner=False, delay_s=8.7 ms)`, ACT_TC 0.033, rate K 8.5,
`K.margins`, grid 0.02-30 Hz, same definitions as GAIN_DESIGN.md). Run `python3 bench/gain_margin_points.py` (default list) or `--selftest`.
Tag: [model] only, no flight. z is not modelled (Z_P 1, Z_VP 4 unchanged, no prediction).

| point (att P / Kp / Kv) | xy PM | GM dB | fc Hz | vel/pos | att/vel | att PM | att fc Hz | xy PM -2.5 | att PM -2.5 |
|---|---|---|---|---|---|---|---|---|---|
| **B 10 / 0.6 / 2.4** | 54.3 | 8.3 | 0.408 | 4.18 | 3.17 | 46.5 | 1.255 | 51.8 | **44.0** |
| att P 8 | 50.4 | 8.0 | 0.407 | 4.16 | 2.68 | 51.9 | 1.059 | 47.9 | 49.4 |
| att P 12 | 57.0 | 8.4 | 0.407 | 4.19 | 3.62 | 42.1 | 1.432 | 54.5 | **39.6** |
| Kp 0.48 | 57.0 | 8.3 | 0.404 | 5.21 | 3.17 | 46.5 | 1.255 | 54.5 | **44.0** |
| Kp 0.72 | 51.7 | 8.2 | 0.412 | 3.50 | 3.17 | 46.5 | 1.255 | 49.2 | **44.0** |
| Kv 1.92 | 55.9 | 10.2 | 0.326 | 3.34 | 4.01 | 46.5 | 1.255 | 53.4 | **44.0** |
| Kv 2.88 | 51.4 | 6.7 | 0.493 | 5.08 | 2.60 | 46.5 | 1.255 | 48.9 | **44.0** |

Attitude-loop GM: 17.4 (P 8), 15.4 (P 10), 13.8 dB (P 12). Attitude loop depends on att P only (and K, ACT_TC).

## Self-test (`--selftest`): PASS
Reproduces gain_sweep_k85.csv rows 10/0.6/2.4, 8/0.7/2.2, 10/0.9/2.4: PM 54.31/49.20/47.93 vs 54.3/49.2/47.9 (max diff 0.03 deg),
GM, fc, vel/pos/att crossovers also match (<= 0.01 Hz). Rows were chosen from the csv; all exact.

## Bias note
GAIN_DESIGN.md: the model over-predicts PM by 1.5-2.5 deg. Note TUNING_RESULTS.md e2 measured B at xy PM 48.9-51.5 vs model 54.3,
i.e. 3-4 deg over-prediction, larger than the 2.5 deg used here.

## Points below PM 45 / GM 6 dB after subtracting 2.5 deg
- xy accel-loop PM: none below 45 (lowest 47.9 at att P 8; 48.9 at Kv 2.88). Even with the measured 4 deg bias the worst is 46.4 (att P 8).
- GM: none below 6 dB (lowest 6.7 at Kv 2.88, only 0.7 dB above; no bias correction is documented for GM, so this one is thin).
- Attitude-loop PM: B itself is 44.0 (< 45), so every point at att P 10 or 12 is below 45 (att P 12: 39.6). Only att P 8 (49.4) passes.
  Caveat: the attitude-loop PM is scored through the accel cells (not independently measured), and the 1.5-2.5 deg bias was quoted for the
  xy accel loop; applying it to the attitude loop is an assumption.
- Conclusion: xy accel loop keeps PM and GM at +-20 % on every gain; the attitude loop at att P 10 is already below 45 after the bias and
  gets worse at +20 % (att P 12).

## Candidate C (att P 8) and att P 9
Same script and model (`python3 bench/gain_margin_points.py 8,.6,2.4 ...`). Columns "-2.5" / "-4" subtract 2.5 deg (GAIN_DESIGN.md) / 4 deg (measured e2 upper bound) from PM. [model]

| point (att P / Kp / Kv) | xy PM | GM dB | fc Hz | vel/pos | att/vel | att PM | att fc Hz | xy PM -2.5 / -4 | att PM -2.5 / -4 |
|---|---|---|---|---|---|---|---|---|---|
| **C 8 / 0.6 / 2.4** | 50.4 | 8.0 | 0.407 | 4.16 | 2.68 | 51.9 | 1.059 | 47.9 / 46.4 | 49.4 / 47.9 |
| att P 6.4 | 45.7 | 7.8 | 0.404 | 4.11 | 2.26 | 57.0 | 0.887 | **43.2 / 41.7** | 54.5 / 53.0 |
| att P 9.6 | 53.7 | 8.2 | 0.408 | 4.18 | 3.07 | 47.5 | 1.217 | 51.2 / 49.7 | 45.0 / **43.5** |
| Kp 0.48 | 53.1 | 8.1 | 0.403 | 5.20 | 2.68 | 51.9 | 1.059 | 50.6 / 49.1 | 49.4 / 47.9 |
| Kp 0.72 | 47.7 | 7.9 | 0.412 | 3.48 | 2.68 | 51.9 | 1.059 | 45.2 / **43.7** | 49.4 / 47.9 |
| Kv 1.92 | 52.8 | 10.0 | 0.326 | 3.32 | 3.39 | 51.9 | 1.059 | 50.3 / 48.8 | 49.4 / 47.9 |
| Kv 2.88 | 46.6 | **6.5** | 0.492 | 5.05 | 2.20 | 51.9 | 1.059 | **44.1 / 42.6** | 49.4 / 47.9 |
| **att P 9 / 0.6 / 2.4** | 52.6 | 8.2 | 0.408 | 4.18 | 2.93 | 49.1 | 1.160 | 50.1 / 48.6 | 46.6 / 45.1 |
| att P 7.2 | 48.2 | 7.9 | 0.406 | 4.14 | 2.47 | 54.3 | 0.975 | 45.7 / **44.2** | 51.8 / 50.3 |
| att P 10.8 | 55.5 | 8.3 | 0.407 | 4.19 | 3.35 | 44.7 | 1.328 | 53.0 / 51.5 | **42.2 / 40.7** |

Bold = below PM 45 (or GM near 6 dB). GM never below 6 dB (min 6.5, Kv 2.88, where there is no documented bias).
- C: nominal passes both loops at both biases, but the -20 % att P point (6.4) drops xy PM to 43.2 and Kv +20 % to 44.1 (-2.5); Kp +20 % passes at -2.5 (45.2) and fails at -4. The +20 % att P point passes the attitude loop at -2.5 (45.0) and fails at -4 (43.5).
- att P 9: nominal passes (att 46.6 / 45.1); its +20 % point (10.8) fails the attitude loop (42.2 / 40.7) and its -20 % point (7.2) passes xy at -2.5 (45.7) but fails at -4 (44.2). Kp and Kv were not varied around att P 9.
- No set keeps every +-20 % point above 45 under the 2.5 deg reading: C fails 2 of 7 (att P 6.4, Kv 2.88); att P 9 fails 1 of 3 tested (10.8, attitude). The xy loop at low att P and the attitude loop at high att P pull in opposite directions, so about att P 8-9 is the best balance.
- Still unverified: z not modelled; attitude-PM bias is an assumption; xy PM at low att P is model-only.
