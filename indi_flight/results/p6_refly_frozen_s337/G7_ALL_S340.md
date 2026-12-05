# G7 defaults check of the P6 re-fly logs, flown vs shipped (S340)

Method: g7_defaults_diff.py --flown-ulg <log> --allow MC_INDI_EN, run on every flown log (static v1 part ignored, see README S338 note).
Raw per-log tables: build/p6_refly_frozen_s337/g7_flown_s340/<run>.txt (98 original logs plus the S340 re-fly logs finished at check time).
The "g7_all mismatches: 98" line of the chain comes only from the stale static v1 part; it says nothing about flown values.

Result: every log has 34 MC_INDI_* params; the only flown != shipped differences (besides the allowed MC_INDI_EN 0 -> 1) are:

| rows | logs | param | shipped | flown |
|---|---|---|---|---|
| G5.7 (g57_s1, g57_s2, g57_s3) | 3 | MC_INDI_POS_TB | 0.3 | 1.0 |
| all other rows (G2.RATE, G2.RATE.YAW, G2.ACCEL, G4, G5.2/5.3M, G5.3H, G5.5 o1-o7 + offb_vel_step, G5.8 rc/linkq, G5.9K, G5.11, N1N4, N2, N3, N5) | all | none | | |

K_R/K_P 8.5, ACT_TC 0.033, W_MAX 2700 flown as shipped everywhere, G5.7 included (g57_params.params without the K/ACT_TC overrides worked).
G5.7 POS_TB 1.0 comes from the S327 params file (line MC_INDI_POS_TB) and is not shipped (0.3): G5.7 flew a different position time base than the other rows. Decide whether to drop that line from g57_params.params and re-fly G5.7 (3 flights, ~12 min) or accept it with a note.
