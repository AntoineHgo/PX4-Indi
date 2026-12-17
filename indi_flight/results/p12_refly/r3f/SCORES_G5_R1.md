# R3F G5 R1 re-fly on binary 688d81b6: keyed scores vs S494 (95a59131)

33 INDI flights, all rc 0 (`r3f/g5_status.txt`), run.json of all 33 carries binary_sha256 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74.
Raw dir `build/r3f_688d/g5/`. Scorer outputs `build/r3f_688d/score/g5/` (rc list `g5_rc.txt`, all 41 lines rc 0, no `.err`).
Commands: `r3f/score_scripts/score_g5_r3f.sh` = S494 recipe (`p6_refly2/score_g5b.sh` g52/g53m/g53h/g55 + `p85_g5_indi/prestep_hover.py`) with only the raw root changed. Python: `/usr/bin/python3` with `PYTHONPATH=/tmp/f1_pydeps`. Scorers unmodified.
Last column = S494 (95a59131) value of the same row, from `results/p12_refly/g5/SCORES.md`, `SCORES_G52_G53.md`, `SCORES_G55.md` and the S494 raw files in `g5/raw/`.
No NOT-COMPUTED, INVALID or scorer error in this set. No FAIL in any scorer output (grep FAIL = 0 over all G5 outputs).

## Per row
| row | cells | key 1 | key 2 | row result | worst value vs limit (688d) | S494 95a59131 same row |
|---|---|---|---|---|---|---|
| G5.2 velocity steps | 3 | 3/3 | 3/3 | PASS | z os 0.038 m vs 0.3; x os 0.114 m vs 0.5; x settle 0.08 s vs 4; min z d 2.00 m vs >= 1; min x d 3.00 m vs >= 2 | z os 0.075, x os 0.110, x settle 0.07 s, min x d 2.954 (k2) |
| G5.3M mission | 3 | 3/3 | 3/3 | PASS | worst wp 0.090 m (k1) / 0.044 m (k2) vs 1.0; vmax 5.226 m/s vs 5.5 | worst wp 0.112 (k1) / 0.073 (k2); vmax 5.225 |
| G5.3H hold in wind | 3 | 3/3 | 3/3 | PASS | RMS 0.076 m vs 0.3; max 0.114 m | RMS 0.061 (worst), max 0.111 |
| G5.5 offboard (lem6, vstep, o2-o7) | 24 | 24/24 | 24/24 | PASS | H max 0.2468 m vs 0.5; V max 0.1135 m vs 0.3 (lem6 s3); vstep rms3 0.120 vs 0.2; vstep |vx| end 0.065 vs 0.1 | H max 0.2534 (o2), V max 0.0958, vstep rms3 0.135, end |vx| 0.087 (doc; see note) |

Tally: 33/33 cells computed, 33/33 PASS on key 1 and key 2. G5.5 and vstep: the last-line JSON of each `*.g55.txt` has k1, k2 and verdict, all PASS for the 24 cells (vstep: k1 RESULT PASS, k2 rms3 and end-|vx| lines).

## G5.2 velocity steps (per seed; new / S494)
Limits: z os <= 0.3 m, x os <= 0.5 m, settle <= 4 s, z d >= 1, x d >= 2, no LOC.
| seed | z d m | x d m | z os m (S494) | x os m (S494) | x settle s (S494) | key 1 | key 2 |
|---|---|---|---|---|---|---|---|
| 1 | 2.00 | 3.00 | 0.037 (0.018) | 0.091 (0.110) | 0.00 (0.07) | PASS | PASS |
| 2 | 2.00 | 3.00 | 0.038 (0.009) | 0.114 (0.050) | 0.08 (0.00) | PASS | PASS |
| 3 | 2.00 | 3.00 | 0.038 (0.075) | 0.075 (0.078) | 0.00 (0.00) | PASS | PASS |

Pre-step hover (reason (i), prestep_hover.py, 3 s before first xy step; informational, not a gate), max m / RMS m, new (S494):
| seed | window s | max m | RMS m |
|---|---|---|---|
| 1 | 74.83-77.83 | 0.0634 (0.0201) | 0.0550 (0.0097) |
| 2 | 74.80-77.80 | 0.0935 (0.0403) | 0.0761 (0.0258) |
| 3 | 74.22-77.22 | 0.0541 (0.0301) | 0.0417 (0.0262) |
The windows differ from S494 (the hover window is set by the first xy step of each flight), so this line is not directly comparable.

## G5.3M mission (per seed; new / S494)
Limits: every waypoint min distance <= 1.0 m, vmax <= 5.5 m/s, nav 23 only (`nav_state_values [23]` in all three).
| seed | worst wp m k1 (S494) | worst wp m k2 (S494) | vmax m/s k1 (S494) | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 0.036 (0.017) | 0.036 (0.014) | 5.226 (5.188) | PASS | PASS |
| 2 | 0.044 (0.029) | 0.044 (0.015) | 5.209 (5.225) | PASS | PASS |
| 3 | 0.090 (0.112) | 0.032 (0.073) | 5.217 (5.222) | PASS | PASS |

## G5.3H hold in wind (per seed; new / S494)
Limit RMS <= 0.3 m. Validity: `g53h.validity.txt` prints run facts only (nav [23], GPS_DLY 110, wind fx mean first 12 s 0.184 N in all three).
| seed | RMS m k1 (S494) | max m k1 (S494) | key 1 | key 2 |
|---|---|---|---|---|
| 1 | 0.076 (0.042) | 0.114 (0.071) | PASS | PASS |
| 2 | 0.052 (0.055) | 0.094 (0.098) | PASS | PASS |
| 3 | 0.063 (0.061) | 0.089 (0.111) | PASS | PASS |

## G5.5 offboard (24 cells; new / S494 max over the 3 seeds of each group)
Limits: horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m, LOC none. Values from the k2 lines of `*.g55.txt`.
| group | cells | H max m (S494) | V max m (S494) | LOC | verdict |
|---|---|---|---|---|---|
| o2 circle_z | 3 | 0.2468 (0.2535) | 0.0595 (0.0958) | none | PASS 3/3 |
| o3 lemniscate_gust | 3 | 0.2399 (0.2379) | 0.0440 (0.0353) | none | PASS 3/3 |
| o4 lemniscate_payload | 3 | 0.2222 (0.2371) | 0.0461 (0.0429) | none | PASS 3/3 |
| o5 zsine_com_shift | 3 | 0.0560 (0.0394) | 0.0498 (0.0313) | none | PASS 3/3 |
| o6 zsine_mass | 3 | 0.0553 (0.0516) | 0.0371 (0.0508) | none | PASS 3/3 |
| o7 lemniscate_tau2 | 3 | 0.2335 (0.2355) | 0.0324 (0.0418) | none | PASS 3/3 |
| lem6 | 3 | 0.2348 (0.2371) | 0.1135 (0.0789) | none | PASS 3/3 |
| vstep (velocity step, RESULT line) | 3 | n/a | n/a | none | PASS 3/3 |

vstep (k1 `RESULT`; k2 rms(vx-2) last 3 s and |vx| end of hold), new / S494: rms3 0.118 / 0.122, 0.104 / 0.135, 0.120 / 0.114 (limit 0.2); |vx| end 0.062 / 0.075, 0.040 / 0.069, 0.065 / 0.080 (limit 0.1).
Note: the S494 SCORES.md quotes an end-of-hold |vx| worst of 0.087; the raw S494 `vstep_indi_s*.g55.txt` files give a maximum of 0.080 by the same parse used here. Not reconciled; the verdict is PASS either way.
Key agreement: the g55 scorer prints one verdict per cell; no key disagreement seen. G5.5 `o1` cells are not part of the 33 (not flown in this set, see `g5/SCORES_G55.md` for the S494 list).

## Values that moved by more than 30 % from S494
- G5.2 z overshoot s1 (+103 %), s2 (+322 %), s3 (-49 %); x overshoot s1 (-17 %), s2 (+128 %), s3 (-4 %). All far below limits.
- G5.2 pre-step hover (window differs, see above). G5.3M k1 worst-wp s1 (+112 %), s2 (+52 %), s3 (-20 %). G5.3H RMS s1 (+81 %). G5.5 V (lem6 s3 0.1135 vs 0.079 S494 worst). All verdicts unchanged.

## Thinnest margins
G5.5 vstep |vx| end 0.065 vs 0.1 (65 %); vstep rms3 0.120 vs 0.2 (60 %); G5.5 lem6 V 0.1135 vs 0.3 (38 %); G5.5 o2 H 0.2468 vs 0.5 (49 %).
