# P16 G5 R1 re-fly on binary cdb0d9c4 (firmware 4d47c8d3b3): keyed scores vs v4 (r3f, 688d81b6)

33 INDI flights in `build/p16_refly/g5/`. Scorer outputs `build/p16_refly/score/g5/` (rc list `g5_rc.txt`, all lines rc 0, no `.err`).
Commands: `p16_refly/score_scripts/score_g5_r3f.sh` (r3f recipe, only the raw/output roots changed). `/usr/bin/python3`, `PYTHONPATH=/tmp/f1_pydeps`. Scorers unmodified.
v4 = same row from `build/r3f_688d/score/g5/`. No FAIL, INVALID, NOT-COMPUTED or key disagreement in this set; v4 had none either.

## Per row
| row | cells | key 1 | key 2 | row result | worst value vs limit (cdb0) | v4 |
|---|---|---|---|---|---|---|
| G5.2 velocity steps | 3 | 3/3 | 3/3 | PASS | z os 0.017 m vs 0.3; x os 0.100 m vs 0.5; x settle 0.003 s vs 4; min z d 1.97 m vs >= 1; min x d 2.96 m vs >= 2 | 3/3, 3/3; z os 0.038, x os 0.114, x settle 0.08 s |
| G5.3M mission | 3 | 3/3 | 3/3 | PASS | worst wp 0.083 m (k1) / 0.063 m (k2) vs 1.0; vmax 5.236 m/s vs 5.5 | 3/3, 3/3; wp 0.090 / 0.044; vmax 5.226 |
| G5.3H hold in wind | 3 | 3/3 | 3/3 | PASS | RMS 0.059 m vs 0.3; max 0.101 m | 3/3, 3/3; RMS 0.076, max 0.114 |
| G5.5 offboard (lem6, vstep, o2-o7) | 24 | 24/24 | 24/24 | PASS | H 0.2455 m vs 0.5685 (o2, scorer's H_lim); V 0.0593 m vs 0.3; vstep rms3 0.139 vs 0.2; vstep end abs(vx) 0.079 vs 0.1 | 24/24, 24/24; H 0.2468, V 0.1135, rms3 0.120, end 0.068 |

## G5.2 per seed (new / v4), k1 values
| seed | z os m | x os m | x settle s (k2) | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 0.005 (0.037) | 0.069 (0.091) | 0.000 (0.000) | PASS | PASS |
| 2 | 0.000 (0.038) | 0.049 (0.114) | 0.000 (0.077) | PASS | PASS |
| 3 | 0.017 (0.038) | 0.100 (0.075) | 0.003 (0.000) | PASS | PASS |

Pre-step hover (informational, windows differ): max / RMS m new (v4): s1 0.077/0.053 (0.063/0.055), s2 0.045/0.035 (0.094/0.076), s3 0.050/0.038 (0.054/0.042).

## G5.3M and G5.3H per seed (new / v4)
| seed | worst wp m k1 | worst wp m k2 | vmax m/s | hold RMS m | hold max m |
|---|---|---|---|---|---|
| 1 | 0.083 (0.036) | 0.018 (0.036) | 5.234 (5.226) | 0.046 (0.076) | 0.076 (0.114) |
| 2 | 0.033 (0.044) | 0.022 (0.044) | 5.216 (5.209) | 0.041 (0.052) | 0.070 (0.094) |
| 3 | 0.064 (0.090) | 0.063 (0.032) | 5.236 (5.217) | 0.059 (0.063) | 0.101 (0.089) |

All six mission/hold cells: PASS on both keys; nav 23 only.

## G5.5 groups (new / v4, max over 3 seeds)
| group | H max m | V max m | verdict |
|---|---|---|---|
| o2 circle_z | 0.2453 (0.2464) | 0.0560 (0.0595) | 3/3 |
| o3 lemniscate_gust | 0.2292 (0.2400) | 0.0592 (0.0440) | 3/3 |
| o4 lemniscate_payload | 0.2060 (0.2225) | 0.0490 (0.0460) | 3/3 |
| o5 zsine_com_shift | 0.0520 (0.0561) | 0.0577 (0.0497) | 3/3 |
| o6 zsine_mass | 0.0478 (0.0554) | 0.0492 (0.0370) | 3/3 |
| o7 lemniscate_tau2 | 0.2209 (0.2336) | 0.0536 (0.0325) | 3/3 |
| lem6 (scenario o1_lemniscate) | 0.2190 (0.2348) | 0.0570 (0.1135) | 3/3 |

vstep per seed, rms3 / end abs(vx) / dz, new (v4): s1 0.132/0.070/0.077 (0.118/0.066/0.113); s2 0.124/0.079/0.105 (0.105/0.057/0.126); s3 0.139/0.077/0.081 (0.120/0.068/0.099). 3/3 both keys.
