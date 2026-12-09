# Step-2 gain candidates: predicted margins (model only, no flight)

Tool: `bench/g2accel_plant.py` model functions (`plant_T` feedback plant, `outer_F`, F lag 8.7 ms, ACT_TC 0.033, inner=False) driven by a throwaway script (/tmp, not in the repo). Same margin routine as the scorer (`K.margins`), dense grid 0.02-30 Hz. Tags: [model] unless noted. Model over-predicts PM by 1.5-2.5 deg [G2ACCEL_PM.md].

## 0. Rate K 8.5 table (S405, supersedes the K 12 table of the S404 draft, kept in git history)
Rate K 8.5 is the owner-chosen K (highest K with rate PM >= 45, D-OWNER-K-RESPONSIVE). Raw sweep: `gain_sweep_k85.csv` (40 rows, incl. PM at plant gain 0.905). Throwaway sweep script /tmp/sw/sweep.py (not in repo) driving `plant_T(inner=False, delay_s=8.7 ms)`, ACT_TC 0.033. It reproduces the draft's current set (6.5/8.5/1.2/2.4: PM 33.2, att fc 0.90, att PM 56.7). Targets: pred PM >= 47 (model over-predicts 1.5-2.5 deg), GM >= 6 dB, separation 3-5x.

Columns: PM/GM/fc of L = F T (gain 1.0); vel/pos = velocity xover (Kv/s x T) over position xover (Kp/s x closed velocity loop); att/vel = attitude-loop xover over velocity xover. Velocity xover here is 10 % above the draft's (0.39 vs 0.35 Hz current), ratios are not comparable to the K 12 table to better than ~10 %.

| att P / Kp / Kv | PM | GM dB | fc Hz | vel/pos | att/vel | att-loop PM |
|---|---|---|---|---|---|---|
| **8 / 0.6 / 2.0 (recommended)** | 52.5 | 9.6 | 0.34 | 3.5 | 3.3 | 51.9 |
| 10 / 0.6 / 2.4 (runner-up) | 54.3 | 8.3 | 0.41 | 4.2 | 3.2 | 46.5 |
| 8 / 0.6 / 2.4 | 50.4 | 8.0 | 0.41 | 4.2 | 2.7 | 51.9 |
| 8 / 0.7 / 2.2 | 49.2 | 8.7 | 0.38 | 3.3 | 2.9 | 51.9 |
| 10 / 0.7 / 2.4 | 52.1 | 8.2 | 0.41 | 3.6 | 3.2 | 46.5 |
| 10 / 0.8 / 2.4 | 50.0 | 8.1 | 0.42 | 3.2 | 3.2 | 46.5 |
| 10 / 0.9 / 2.4 | 47.9 | 8.1 | 0.42 | 2.8 | 3.2 | 46.5 |

Findings from the 40-row grid:
- PM >= 47 holds everywhere for att P 10 except Kp 0.9 at Kv >= 2.6 (47.2, 46.3); for att P 8 it needs Kp <= 0.6 (all Kv), Kp 0.7 up to Kv 2.4, Kp 0.8 up to Kv 2.0, Kp 0.9 never.
- GM 6.4-9.8 dB, always >= 6; it falls ~1.5 dB per +0.4 Kv.
- vel/pos >= 3 needs Kp <= 0.7 (att/vel falls with Kv: P 8 needs Kv <= 2.0, P 10 Kv <= 2.4 for >= 3x). Kv moves PM by only 1-2 deg per 0.2; Kp by 2-3 deg per 0.1.
- Attitude-loop PM at K 8.5: P 6.5 56.7, P 8 51.9, P 10 46.5 (GM 19.2 / 17.4 / 15.4 dB; fc 0.90 / 1.06 / 1.25 Hz) [model, `att_parts`]. P 10 is thin on the attitude loop after the model bias.
- Recommended = lowest Kp, highest Kv with both ratios >= 3 at P 8 (safer attitude loop). Runner-up = P 10: more bandwidth (fc 0.41 vs 0.34 Hz, owner prefers responsiveness) but attitude PM 46.5 is below 47 before bias.

## z
Current z gains: Z_P 1, Z_VP 4 (diag_ab.md; MPC_Z_* stock 1.0 / 4.0 / 2.0 / 0.0 in diag_cde.md). No script predicts z margins; G2ACCEL_PM.md only states "z has no tilt lag, PM 60" (measured, not a model I can vary). Not modelled here.

## Unverified
- All numbers are model output; att P 8/10 are extrapolations beyond the 6.5 logs, K 8.5 is the logged K.
- Velocity/position crossovers use my own cascade split, not a scorer definition.
- Plant gain 0.905 (x axis) only as a CSV column; y axis (gain 0.97 + 42 ms lag) not run.
- G2.RATE PM with att P 8/10 not re-checked (attitude P should not enter the rate loop, not verified).
- Tracking/hold quality at Kp 0.6 (pos xover 0.09 Hz vs 0.19 now) not predicted; z margins not available.

## Status (S405)
K 8.5 table done, recommended 8 / 8.5 / Kp 0.6 / Kv 2.0, runner-up 10 / 8.5 / 0.6 / 2.4 (model only).
Next: P8.2.e tuning flights with the recommended set first; the owner picks between them if responsiveness is short.
