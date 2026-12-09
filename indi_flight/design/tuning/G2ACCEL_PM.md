# G2.ACCEL xy: PM 31 deg vs 59 deg, which plant the position feedback sees (P8.2a, analysis only)

Logs: REFLY2 G2.ACCEL xy cells (7), frozen config D-FREEZE-0986b4b7, `build/p6_refly2/work/g2accel_{x,y}_*/z.ulg`. No flight, no firmware change.
Script `bench/g2accel_plant.py` (self-test `bench/tests/test_g2accel_plant.py`, known plant -> known PM), per-cell and summary JSON in `build/p82a/`, figure `results/tuning_p82a/g2accel_plant.png`.
Tags: [log] measured, [code] read in `/tmp/indi_pr_control` source, [model] linear model, [?] unverified.

## Verdict: hypothesis CONFIRMED (the 59 deg rests on the wrong plant, the 31 deg is real)
- [code] `a_ff` and the jerk go into the rate feed-forward from the setpoint only (`IndiPositionLoop.cpp`, `omega_ff = j x_b / c`, added to the rate setpoint after the attitude reference model); the feedback part of `a_c` gets none. In the G2.ACCEL hover the setpoint is constant, so `c` is pure feedback with zero rate ff.
- [model] Same loop, same gains, two plants: feedback content (A_fb, attitude P 6.5 then the K 8.5 rate loop) lags 195 ms at 0.14-0.27 Hz; content with the jerk rate ff lags 39 / 43 ms there. Measured lemniscate lines: 25 / 38 ms (x / y). The ff plant gives PM 58.7 deg (GM 22 dB), the same as the 59-60 deg that the lemniscate-derived plant (g 0.91-0.97, 25-38 ms) gives. The feedback plant gives 33-34.5 deg.

## Model (no free parameter; all values from the run params, `model_args()`)
L = F T, F = Kv (Kp + s)/s^2 (XY_P 1.2, XY_VP 2.4, I = D = 0, accel_only). T = c -> tilt -> a = g theta:
reference model 50 rad/s (critically damped, ff gain 0) x attitude P (MC_INDI_ROLL/PITCH_P 6.5) x closed INDI rate loop `margins_models.L_att_indi` (K_R/K_P 8.5, ACT_TC 0.033, LEAD 1, ACT_BLD 1.0, gyro/dgyro 40/20 Hz, 800 Hz, measured-rotor path). Not used: drag, EKF lag in T.
The INDI accelerometer term (t_f - a_f, filtered by IMU_ACCEL_CUTOFF 30 x POS_LPF 10 Hz) is left out: with it T phase is 4-10 deg off the data, without it 1-3 deg [log vs model].

## Predicted vs measured (7 cells, same bins and interpolation as the scorer)
| loop | PM deg | GM dB |
|---|---|---|
| measured L (scorer) | 30.5-32.8 (mean 31.7) | 7.5-8.1 |
| model T x F nominal | 34.2 (dense grid 34.5) | 7.3 |
| model T x F nominal x measured F lag (8.7 ms, -4.4 deg) | 33.2 | 7.0 |
| model T x measured F_act per cell | 29.9-32.0 (mean 30.6) | 6.7-6.9 |
| identified T_est x F nominal | 33.9-35.9 | 8.1-8.5 |
| model with jerk rate ff (lemniscate plant) | 58.7 | 22.2 |

Split of the 31: tilt lag of the feedback plant takes the PM from ~60 to ~35; the estimator/sample lag in the force path (F_act/F_nom, mean 8.7 ms, -4 deg) takes ~4 deg more. Model overpredicts the mean by ~1.5-2.5 deg [model].

## Identified feedback plant (G2.ACCEL injection, no rate ff), T_est = (G_ad - 1)/(G_cd - 1), 0.3-2 Hz, coh >= 0.9
|T| 0.96-0.99 up to 1 Hz (model 1.02-1.06), phase -23 deg at 0.3 Hz, -82 deg at 1 Hz, -164 deg at 2 Hz. Model/identified phase differs by 2.1 deg mean (2.8 rms), gain ratio 0.955. A first-order+delay fit is poor (rms 0.27, plant is second order): the plant is the attitude loop, closed-loop tilt lag ~0.2 s (tau ~ 1/P + 1/K = 0.27 s in series). F_act/F_nom magnitude 0.00 dB, so F is as logged. Gain deficit 3-5 % (and 0.91 on the lemniscate x line) is not in the model [?] (candidate: aerodynamic drag in the sim, not checked).

## Step-2 gain design (model, F lag 8.7 ms included; every row [model], K != 8.5 and att P != 6.5 are extrapolations [?])
- Use the feedback plant (A_fb), never the ff-derived 59 deg. z is consistent: z has no tilt lag, PM 60.
- Raising Kv lowers PM (Kp 1.2, att 6.5, K 8.5): Kv 1.2 / 1.8 / 2.4 / 3.0 / 3.6 -> PM 34 / 35 / 33 / 29 / 23, GM 13 / 9.5 / 7.0 / 5.0 / 3.5 dB. The PM cannot exceed ~35 at Kp 1.2 for any Kv: the lead atan(wc/Kp) is used up by the tilt lag.
- Strongest lever is Kp: Kv 2.4, att 6.5, K 8.5: Kp 1.2 / 0.9 / 0.6 -> PM 33 / 39 / 46 (Kv 1.2-1.8 at Kp 0.6: 50). Cost: softer position hold [?].
- Attitude P (Kp 1.2, Kv 2.4): PM >= 45 needs att P ~12 (K 8.5: 45.0, K 16: 45.5, K 20: 46). Attitude loop own PM then: K 8.5 42, K 12 49, K 16 54 deg, so P 12 needs K >= 12; P 16 at K 8.5 gives 35 deg.
- Candidates reaching PM 48-52, att-loop PM >= 53, GM >= 8.5 dB: (att P 10, K 12, Kp 0.9, Kv 2.4) PM 48.4; (att P 10, K 16, Kp 0.9, Kv 2.4) 48.7; (att P 8, K 12, Kp 0.6, Kv 2.4) 51.3; (att P 12, K 16, Kp 0.9, Kv 3.0) 50.0. Raising K costs rate-loop PM (G2.RATE, not re-modelled here) [?].
- Aim at a predicted PM >= 47 to cover the 1.5-2.5 deg overprediction.

## Unverified
Gain deficit (drag?); INDI accelerometer term (why absent); rate-loop and attitude model at K != 8.5 and P != 6.5; effect of lower Kp on tracking/hold; cells 4 of 7 are scorer-valid (all 7 used, margins agree); one scorer, no second key.
