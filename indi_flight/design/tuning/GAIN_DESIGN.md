# Step-2 gain candidates: predicted margins (model only, no flight)

Tool: `bench/g2accel_plant.py` model functions (`plant_T` feedback plant, `outer_F`, F lag 8.7 ms, ACT_TC 0.033, inner=False) driven by a throwaway script (/tmp, not in the repo). Same margin routine as the scorer (`K.margins`), dense grid 0.02-30 Hz. Tags: [model] unless noted. Model over-predicts PM by 1.5-2.5 deg [G2ACCEL_PM.md], so read the "x0.905" column minus ~2 deg.

## 1. xy acceleration loop L = Kv (Kp+s)/s^2 x T_fb(att P, K)
"x0.905" scales the plant by the x gain 0.905 (X91.md; applies to x only, y is 0.97 with lag, not modelled). Loop crossover in Hz.

| set (att P / K / Kp / Kv) | PM gain 1.0 | PM x0.905 | GM x0.905 dB | fc x0.905 Hz | vel xover Hz | pos xover Hz | vel/pos |
|---|---|---|---|---|---|---|---|
| current (6.5 / 8.5 / 1.2 / 2.4) | 33.2 | 34.3 | 7.8 | 0.40 | 0.35 | 0.19 | 1.9 |
| A (10 / 12 / 0.9 / 2.4) | 48.4 | 48.8 | 11.1 | 0.38 | 0.35 | 0.14 | 2.5 |
| B (8 / 12 / 0.6 / 2.4) | 51.3 | 52.3 | 11.0 | 0.36 | 0.35 | 0.095 | 3.7 |
| N1 A, Kv 2.0 | 48.8 | 48.6 | 12.6 | 0.32 | 0.29 | 0.14 | 2.1 |
| N2 A, Kv 2.8 | 47.2 | 48.1 | 9.7 | 0.43 | 0.41 | 0.14 | 2.9 |
| N3 A, Kp 1.08 (+20 %) | 44.9 | 45.0 | 10.9 | 0.38 | 0.35 | 0.17 | 2.1 |
| N4 B, Kp 0.72 (+20 %) | 48.6 | 49.4 | 10.9 | 0.37 | 0.35 | 0.11 | 3.1 |
| N5 B, Kv 2.0 | 52.9 | 53.4 | 12.6 | 0.30 | 0.29 | 0.094 | 3.1 |
| N6 B, Kv 2.8 | 48.9 | 50.5 | 9.7 | 0.42 | 0.41 | 0.095 | 4.3 |

The 0.905 gain raises PM slightly (lower crossover, less tilt lag) and GM rises by 0.8-1 dB; the model sees the gain loss as benign, the real tracking shortfall is not a margin effect.

## 2. Separation (definitions are mine [?], approximate)
- vel xover: crossover of Kv/s x T (position loop opened). pos xover: Kp/s x closed velocity loop. Since L = F T has the velocity loop inside, the combined loop crossover (fc) is ~ the velocity crossover.
- position/velocity: current 1.9x (below the 3-5x target), A 2.5x, B 3.7x (in range). Kp +-20 % moves A 2.1-3.1 [derived], B 3.1-4.6.
- attitude-loop crossover (rate-setpoint break, Hz): current 0.90, A 1.39, B 1.16 -> att/velocity ratio 2.6 / 4.0 / 3.3. B and A are both near the 3-5x band between attitude and velocity; the accel-to-velocity separation of the cascade is set by the attitude loop, not by Kv.
- Raising Kv alone does not widen separation; lowering Kp does.

## 3. Sensitivity of PM (x0.905, +-20 %)
| set | Kv -20 % | Kv +20 % | Kp -20 % | Kp +20 % |
|---|---|---|---|---|
| current | 35.2 | 31.9 | 39.3 | 29.7 |
| A | 48.4 | 47.9 | 52.8 | 45.0 |
| B | 53.5 | 50.1 | 55.3 | 49.4 |
A is insensitive to Kv (-0.9 / -0.5 deg), sensitive to Kp +20 % (-3.8 deg, below 47). B stays >= 49.4 on every corner. GM >= 9.4 dB on every corner for A and B.

## 4. Attitude loop margin (attitude loop at the rate setpoint, `att_parts`/`margins_models.L_att_indi`, ACT_TC 0.033) [model]
| att P / K | PM deg | GM dB | fc Hz |
|---|---|---|---|
| 6.5 / 8.5 (current) | 56.7 | 19.2 | 0.90 |
| 8 / 12 | 58.9 | 17.0 | 1.16 |
| 10 / 12 | 53.4 | 15.1 | 1.39 |
(P 10 / K 8.5: 46.5.) Not available: rate-loop (G2.RATE) PM at K 12; `margins_models.L_indi` exists (rate loop) but I did not run it, so the cost of K 8.5 -> 12 on G2.RATE is [?]. Note: the current G2ACCEL_PM.md quotes attitude PM 42/49/54 for P 12 at K 8.5/12/16; the 53.4 here at P 10 K 12 is consistent with its ">= 53".

## 5. z
Current z gains: Z_P 1, Z_VP 4 (diag_ab.md; MPC_Z_* stock 1.0 / 4.0 / 2.0 / 0.0 in diag_cde.md). No script predicts z margins; G2ACCEL_PM.md only states "z has no tilt lag, PM 60" (measured, not a model I can vary). Not modelled here.

## Recommendation (agent suggestion)
Set B (att P 8, K 12, Kp 0.6, Kv 2.4) or its Kp 0.72 variant N4: predicted PM 49-52 (>= 47 after the 2 deg bias), GM ~ 11 dB, robust to +-20 % Kp/Kv, pos/vel separation 3.1-3.7x, att-loop PM 59. Set A fails the 47 target at Kp +20 % (45.0). Cost of B: softer position hold (pos xover 0.1 Hz vs 0.19 now) [?], which the owner may weigh against his stated preference for responsiveness; N4 is the compromise.

## Unverified
- All numbers are model output; K 12 and att P 8/10 are extrapolations beyond the 8.5/6.5 logs.
- Velocity/position crossovers use my own cascade split, not a scorer definition.
- 0.905 applied as a pure plant gain; y axis (gain 0.97 + 42 ms lag) not run, and the X91 gain loss is itself unexplained.
- G2.RATE PM at K 12 not run; the real rate loop margin may fall below target.
- Tracking/hold quality at Kp 0.6-0.72 not predicted.
- z margins not available.

## Orchestrator note (S404): draft, P8.2.d not done
Both candidates use rate K 12, but the G2.RATE grid of S335/S337 (D-OWNER-K-RESPONSIVE) found K 8.5 to be the highest
K with rate-loop PM >= 45 (10/10 both keys). K 12 therefore very likely fails G2.RATE. Next: redo this table at K 8.5
(att P 8 and 10, Kp 0.6-0.9, Kv 2.0-2.8), keeping the separation 3-5x and predicted PM >= 47; B's direction (lower Kp)
is preferred for separation. Then pick the set and fly P8.2.e.
