# p17 G5 R1 re-fly (firmware ac424d5c20): keyed scores vs v5 (p16_refly)

33 INDI flights in `build/p17_refly/g5/`. Scorer outputs build/p17_refly/score/g5/ (rc list `g5_rc.txt`, all rc 0). Firmware pr/indi-control ac424d5c20; binary sha256 prefix 47b8d27a in all run.json of g2g4 (47), g5 (33), r6 (39); the commit string is recorded only in the three g57 run.json. /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps, host, no docker. Scorers unedited. Criteria: GATES.md S527. "v5" = same cell in ../p16_refly (binary cdb0d9c4).
Command: `p17_refly/score_scripts/score_g5_r3f.sh`.
No FAIL, INVALID, NOT-COMPUTED or key disagreement.
Worst against v5: G5.2 x settle 1.99 s vs 0.003 s and x overshoot 0.191 vs 0.100 m; G5.3M vmax 5.447 vs 5.236 m/s (limit 5.5); G5.5 V max 0.082 vs 0.059 m; vstep end abs(vx) 0.081 vs 0.079 m/s (limit 0.1).

## Per row
| row | cells | key 1 | key 2 | row result | worst value vs limit | v5 |
|---|---|---|---|---|---|---|
| G5.2 velocity steps | 3 | 3/3 | 3/3 | PASS | z os 0.053 m vs 0.3; x os 0.191 m vs 0.5; x settle 1.99 s vs 4; min z d 1.99 m vs >= 1; min x d 2.96 m vs >= 2 | 3/3, 3/3; 0.017, 0.100, 0.003, 1.97, 2.96 |
| G5.3M mission | 3 | 3/3 | 3/3 | PASS | worst wp 0.041 m (k1) / 0.039 m (k2) vs 1.0; vmax 5.447 m/s vs 5.5 | 3/3, 3/3; 0.083 / 0.063; 5.236 |
| G5.3H hold in wind | 3 | 3/3 | 3/3 | PASS | RMS 0.059 m vs 0.3; max 0.099 m | 3/3, 3/3; 0.059, 0.101 |
| G5.5 offboard (lem6, vstep, o2-o7) | 24 | 24/24 | 24/24 | PASS | H 0.2431 m vs 0.5685 (o2); H 0.2339 m vs 0.5 (lem6); V 0.0825 m vs 0.3; vstep rms3 0.128 vs 0.2; vstep end abs(vx) 0.081 vs 0.1 | 24/24, 24/24; 0.2455, -, 0.0593, 0.139, 0.079 |

## G5.5 groups (max over 3 seeds, key 1)
| group | H max m | V max m | verdict |
|---|---|---|---|
| o2 circle_z | 0.2431 | 0.0418 | 3/3 |
| o3 lemniscate_gust | 0.2202 | 0.0692 | 3/3 |
| o4 lemniscate_payload | 0.2330 | 0.0356 | 3/3 |
| o5 zsine_com_shift | 0.0689 | 0.0338 | 3/3 |
| o6 zsine_mass | 0.0558 | 0.0596 | 3/3 |
| o7 lemniscate_tau2 | 0.2307 | 0.0824 | 3/3 |
| lem6 (o1_lemniscate) | 0.2339 | 0.0384 | 3/3 |

vstep per seed, rms3 / end abs(vx) / dz: s1 0.128/0.081/0.100; s2 0.116/0.079/0.112; s3 0.122/0.076/0.134. 3/3 both keys.
Pre-step hover (informational): max / RMS m s1 0.045/0.027, s2 0.025/0.015, s3 0.024/0.013.
