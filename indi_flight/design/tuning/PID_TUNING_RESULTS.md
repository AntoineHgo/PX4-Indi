# P8.3.d tuned PID results (counterpart of TUNING_RESULTS.md, 2026-12-10)

Compiled from existing files only, no new flights or analysis. Paths are under indi_flight/. Short names: RM = results/p83a_pid_rate/README.md,
GD = design/tuning/PID_GAIN_DESIGN.md, CA = results/p83c_pid/CAMPAIGN.md, SE = results/p83c_pid/SENS.md, TR = design/tuning/TUNING_RESULTS.md (INDI).
Same binary c7a23bd9 as INDI e2-e4, MC_INDI_EN 0, OFFBOARD, same trajectory feed-forward stream (design/tuning/PID_FF_CHECK.md section 1).

## Final PID set (bench/params/quad5in_pid_tuned.params; readback checked in CA)
| parameter | value | stock | reason (source) |
|---|---|---|---|
| MC_ROLLRATE_K / I (and pitch) | 1.0 / 0.06 | same | unchanged (params header) |
| MC_ROLLRATE_P (and pitch) | 0.025 | 0.03 | rate PM target >= 52 model (+7.5 deg bias, D-P83-RATE-MARGIN) from the linear model (params header, GD) |
| MC_ROLLRATE_D (and pitch) | 0.0009 | 0.0006 | same sweep (params header) |
| MC_ROLL_P = MC_PITCH_P | 12 | 8 | D-P83-ATTP: highest round value with rate/att >= 3.3, PM >= 45 after measured bias, GM >= 6 dB (GD, last section); att 8 left a 155 ms along-track lag, "partial (2)" in LEMNISCATE_GAP.md |
| MPC_XY_P / MPC_XY_VEL_P_ACC | 0.8 / 3.0 | 0.95 / 1.8 | model pick per att P with xyvel/xypos separation >= 3.3 (GD table, att 12 row: 3.81) |
| MPC_Z_P / MPC_Z_VEL_P_ACC | 0.8 / 6.0 (re-tuned P8.3.f; was 1.2 / 5.0) | 1.0 / 4.0 | model pick with measured z bias (results/p83c_pid/ZRETUNE.md); z bp PM 51.8-53.0 |
| MPC_XY_VEL_I/D_ACC, MPC_Z_VEL_I/D_ACC | 0.4/0.2, 2/0 | same | held at stock, not swept (GD Unverified) |

## a) Design from the model (P8.3.b, GD)
Closed-form model (bench/pid_outer_model.py) of rate, attitude, xyvel/xypos, zvel/zpos and xyacc/zacc, same scorer margin routine as INDI.
Stock gains: xyvel/xypos separation 1.9 (< 3), the only failing outer item; rate PM 48 model, 40.9 / 42.1 measured (roll / pitch). Att P sweep 8-12: all five pass; 12 is the highest swept
(worst PM 48.9 after bias, rate/att 3.98 pitch, att lag 118 -> 85 ms). Autotune did not run: 4 flights failed, no gains produced (RM lines 1-5), so the rate gains come from the model sweep.

## b) Rate break points (RM; PRETEST_ATT12.md)
| set | cells | PM deg | GM dB | DM ms | crossover Hz |
|---|---|---|---|---|---|
| stock (s333, 1 seed) | roll, pitch | 40.9 / 42.1 | 8.87 / 9.45 | 17.6 / 19.2 | 6.47 / 6.08 |
| tuned, att 8 | 6 (roll, pitch x s1-s3) | 51.5-54.0 | 7.27-7.86 | 19.8-22.4 | 6.69-7.23 |
| tuned, att 12 (final) | 2 (s1 only) | 50.5 / 52.7 | 7.30 / 7.90 | 19.9 / 22.4 | 7.05 / 6.52 |
Targets PM >= 45, GM >= 6 met at both att P. The scorer valid flag is false on every rate cell, from the three INDI-mode checks only (RM line 10). Model over-predicts PM by 3.1 / 3.4 deg and GM by 2.7 dB (GD).

## c) Outer break points: xy acceleration loop, Tp 20, att 12 (CA section 1, results/p83c_pid/campaign.csv)
6 cells (x, y; s1-s3), 6/6 valid and PASS, no flags: PM 48.6-49.8 deg, GM 16.1-16.6 dB (plateau 15.8-16.1), DM 452-468 ms, crossover 0.29-0.30 Hz.
Scorer: `--c-source pid` (CSOURCE_FIX.md; second key AGREES, CSOURCE_FIX_KEY2.md), saturation share 0.000 on the pre-test cell only (CA). Att 8 cell was invalid (PM 44.1, fewer than 2 lines below crossover, PRETEST.md).
z loop: no outer break point flown (not in the sources).

## d) Training set (CA section 2, vs INDI set B, TR e3)
| cell | PID | INDI B |
|---|---|---|
| lemniscate s1 / s2 h_rms m | 0.513 / 0.512 | 0.213 / 0.214 |
| lemniscate h_max m (s1 / s2) | 0.839 / 0.864 | 0.385 / 0.378 |
| lemniscate z_rms m (s1 / s2) | 0.042 / 0.039 | 0.035 / 0.022 |
| lemniscate tilt max deg | 38.9 / 39.0 | 43.1 / 43.0 |
| vel step 2 m/s rise s (s1 / s2) | 1.09 / 1.22 | 0.43 / 0.45 |
| vel step overshoot % (new window; old in brackets) | -5.96 / -6.48 [old window: 2.98 / 2.51] | 1.20 / 0.93 [old window: 5.96 / 5.70] |
| vel step settle s | 4.80 / 4.80 (window cap) | 0.93 / 0.97 |
| hover xy_rms m (s1 / s2) | 0.042 / 0.057 | 0.040 / 0.043 |
| hover z_rms m (s1 / s2) | 0.038 / 0.036 | 0.066 / 0.027 |
| hover tilt max deg | 0.41 / 0.36 | 0.40 / 0.64 |
Att 8 to 12 cut lemniscate s1 h_rms from 0.644 to 0.513 m (-20 %, PRETEST_ATT12.md). Lag is the cause of the gap: 110 ms delivered-acceleration lag vs 30 ms INDI, along-track mean -0.53 m
vs -0.16 m (LEMNISCATE_GAP.md, att 8 flight, seed 1; classed inherent to the stock structure, no jerk/rate feed-forward path). Hover: PID matches INDI B (xy 0.04-0.06 m both; z within the INDI seed spread 0.027-0.066).

## e) Held-out, seed 3 (CA section 3, vs INDI B, TR e4)
| cell | PID h_rms / h_max / z_rms m | INDI B | h_rms ratio |
|---|---|---|---|
| H1 lemniscate | 0.411 / 0.668 / 0.043 | 0.184 / 0.310 / 0.020 | 2.2 |
| H2 circle + z | 0.706 / 0.899 / 0.086 | 0.230 / 0.312 / 0.070 | 3.1 |
| H3 lemniscate, 3 m/s wind | 0.540 / 0.861 / 0.087 | 0.217 / 0.322 / 0.036 | 2.5 |
No crash, no invalid cell. The INDI B-vs-frozen held-out ratios in TR e4 (0.91-1.01) have no PID counterpart: there is no stock-gain PID lemniscate (PRETEST.md).

## f) +-20 % sensitivity, H1 seed 3, one gain at a time (SE; INDI: TR e4)
h_rms ratio to nominal 0.411: XY_P 0.64 / 0.96 = 1.02 / 0.96; XY_VEL_P_ACC 2.4 / 3.6 = 1.19 / 0.85; att P 9.6 / 14.4 = 1.04 / 1.00. Range 0.85-1.19 (INDI 0.88-1.13), monotonic, no cliff, all flights rc 0.
z_rms 0.026-0.083 m; XY_VEL_P_ACC 3.6 gives 0.083 vs nominal 0.043, outside the repeat spread (INDI spread 0.020-0.048).
- Verdict 1, scores degrade smoothly: YES (PID and INDI).
- Verdict 2, margins hold at +-20 %: NO. Failing point att P 14.4, pitch attitude PM 47.6 - 3.4 bias = 44.2 deg (roll 45.7 passes). Other five points pass. Nominal has 3.9 deg of attitude PM headroom.
  INDI B also fails (TR e4): attitude loop 42.1 deg at att P 12 (+20 %); and no INDI att P kept both loops >= 45. Both stacks fail on the attitude loop at att P +20 % (model, not a measured break point).
- Also below the 3.3 xyvel/xypos design target at four points (3.02-3.22); a separation criterion, not PM/GM (SE).
Single seed per point; ratios within about 5 % are inside the repeat spread (SE).

## g) Flights (budget ~30)
Productive flights: tuned rate 6 (P8.3.a) + att-8 pre-test 2 + att-12 pre-test 4 + campaign 19 new (21 rows in campaign.csv, 2 reused from the pre-test) = 31, plus 4 failed autotune flights = 35.
Stock rate baseline s333 (2 flights) not counted. INDI step 2: about 32 (TR e4). Counts derived from RM, PRETEST*.md and campaign.csv; no flight log was opened.

## Side by side, shared cells (PID att 12 vs INDI set B)
| cell | PID | INDI B | better |
|---|---|---|---|
| xy bp PM deg | 48.6-49.8 (Tp 20, 6/6 valid) | 48.9-51.5 (Tp 10, 3/6 valid) | equal within scatter |
| xy bp GM dB | 16.1-16.6 | 8.9 | PID |
| xy bp DM ms / crossover Hz | 452-468 / 0.29-0.30 | 330-375 / 0.38-0.41 | PID DM, INDI bandwidth |
| lemniscate h_rms s1 / s2 m | 0.513 / 0.512 | 0.213 / 0.214 | INDI 2.4x |
| vel step rise / settle s | 1.09-1.22 / not settled in 4.8 | 0.43-0.45 / 0.93-0.97 | INDI |
| vel step overshoot % (new window; old in brackets) | -6.5 to -6.0 [old window: 2.5-3.0] | 0.9-1.2 [old window: 5.7-6.0] | new window: PID never reaches the step (negative), see results/p82f1_vstep_diag/README.md |
| hover xy / z rms m | 0.042-0.057 / 0.036-0.038 | 0.040-0.043 / 0.027-0.066 | equal |
| H1 / H2 / H3 h_rms m | 0.411 / 0.706 / 0.540 | 0.184 / 0.230 / 0.217 | INDI 2.2-3.1x |
| H1 / H2 / H3 z_rms m | 0.043 / 0.086 / 0.087 | 0.020 / 0.070 / 0.036 | INDI (H2 1.2x) |
| sensitivity h_rms ratio range | 0.85-1.19 | 0.88-1.13 | similar |
| smooth degradation / margins at +-20 % | YES / NO | YES / NO | same |

## Stated limits
- xy break points are not like for like: INDI at Tp 10 (3/6 valid, structural: one line below a 0.38-0.40 Hz crossover), PID at Tp 20 (6/6 valid). Not comparable until INDI's Tp-20 confirming flights (pending owner Q59).
- PID outer model over-predicts xy-accel PM by about 20 deg (model 69.8 vs flown 48.6-49.8, SE Unverified); INDI model bias is 3-4 deg (TR e2). The PID +-20 % model margins are therefore optimistic (about 46-52 deg after that bias, not flown).
- PID vel step does not settle in the 4.8 s scorer window (CA section 2); the settle figure is a lower bound, not a measured 4.8 s.
- Both stacks fail "hold margins at +-20 %" on the attitude loop at att P +20 % (model only; attitude PM is not measured as a break point in either stack).
- PID rate break points at att 12: s1 only (2 cells); 6 cells exist only at att 8. PID saturation share computed on one cell. PID z loop and outer I/D gains not tuned or measured.
- PID campaign: single seed per sensitivity point, held-out seed 3 only; no stock-gain PID reference on tracking cells.
- PID rate-loop validity flag false on every cell (INDI-mode checks only); INDI h_max (and PID) comparisons use one seed each on s1-s2.

## Gaps closed (P8.3.e)
Source: indi_flight/results/p83c_pid/GAPS.md (2026-12-10, att 12 set, same binary and scorers as PRETEST_ATT12.md).
- z break point (Tp 20, seeds 1/2/3): PM 42.2 / 42.8 / 42.2 deg (target 45: MISSED), GM 17.0 / 17.1 / 16.7 dB (plateau 15.2-15.3), DM 245-248 ms, crossover 0.48 Hz. Seeds 1, 3 valid; seed 2 invalid (cross-check phase 10.4 deg vs 10.0 tolerance, otherwise same numbers).
- z re-tune P8.3.f (Z_P 0.8 / Z_VEL_P_ACC 6.0): z bp s1-3 all valid, PM 53.0 / 51.8 / 52.5 deg (target 45: met), GM 17.2 dB (plateau 16.6), DM 275-281 ms, crossover 0.52 Hz. Vel step, xy unchanged; hover z_rms 0.038 -> 0.056 and H1 z_rms 0.043 -> 0.052 (single seed). Details: results/p83c_pid/ZRETUNE.md.
- Rate seeds 2-3: roll PM 50.4 / 50.5, GM 7.31 / 7.31 dB, fc 7.06 / 7.04 Hz; pitch PM 52.7 / 52.8, GM 7.88 / 7.90 dB, fc 6.50 / 6.48 Hz. All pass PM >= 45, GM >= 6; spread across seeds negligible.
