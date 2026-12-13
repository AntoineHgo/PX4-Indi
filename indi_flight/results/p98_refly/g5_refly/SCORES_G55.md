# P98 G5.5 offboard trajectories re-fly on freeze ba446c3a (24 INDI cells)

Binary sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a, freeze ba446c3a.
Flights `build/p98_g5/<cell>/` (all rc 0, exit_status ok). p85 reference: freeze 8bd32ce9 (binary 7dd93a74...), `results/p85_g5_indi/raw/`.
Scorer: `/usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py build/p98_g5/<cell> --nav 23` (unmodified). Raw outputs: `raw/<cell>.g55.txt`, last line JSON.
Limits: H <= 0.5 m (o2 0.5685 via v_rms rule), V <= 0.3 m; vel step rms3 <= 0.2, end <= 0.1, dz <= 0.3.

## Per-cell (new vs p85)

| cell | new H/V (m) | p85 H/V (m) | k1 | k2 | key2 H diff | move >30 % |
|---|---|---|---|---|---|---|
| lem6_indi_s1 | 0.2286 / 0.0878 | 0.2235 / 0.0242 | PASS | PASS | 0.0003 | yes (263 %) |
| vstep_indi_s1 | rms3 0.124 / end 0.079 / dz 0.130 | rms3 0.010 / end 0.002 / dz 0.087 | PASS | PASS | n/a | yes (3850 %) |
| indi_g55_o2_circle_z_s1 | 0.2490 / 0.0330 | 0.2356 / 0.0702 | PASS | PASS | 0.0003 | yes (53 %) |
| indi_g55_o3_lemniscate_gust_s1 | 0.2217 / 0.0304 | 0.2144 / 0.0182 | PASS | PASS | 0.0002 | yes (67 %) |
| indi_g55_o4_lemniscate_payload_s1 | 0.2295 / 0.0357 | 0.2285 / 0.0245 | PASS | PASS | 0.0003 | yes (46 %) |
| indi_g55_o5_zsine_com_shift_s1 | 0.0232 / 0.0341 | 0.0321 / 0.0200 | PASS | PASS | 0.0000 | yes (70 %) |
| indi_g55_o6_zsine_mass_s1 | 0.0500 / 0.0257 | 0.0408 / 0.0350 | PASS | PASS | 0.0001 | no (27 %) |
| indi_g55_o7_lemniscate_tau2_s1 | 0.2304 / 0.0743 | 0.2192 / 0.0308 | PASS | PASS | 0.0001 | yes (141 %) |
| lem6_indi_s2 | 0.2244 / 0.0835 | 0.2241 / 0.0158 | PASS | PASS | 0.0006 | yes (430 %) |
| vstep_indi_s2 | rms3 0.118 / end 0.075 / dz 0.112 | rms3 0.014 / end 0.009 / dz 0.122 | PASS | PASS | n/a | yes (743 %) |
| indi_g55_o2_circle_z_s2 | 0.2420 / 0.0577 | 0.2467 / 0.0298 | PASS | PASS | 0.0001 | yes (94 %) |
| indi_g55_o3_lemniscate_gust_s2 | 0.2381 / 0.0314 | 0.2168 / 0.0390 | PASS | PASS | 0.0004 | no (20 %) |
| indi_g55_o4_lemniscate_payload_s2 | 0.2282 / 0.0310 | 0.2191 / 0.0439 | PASS | PASS | 0.0003 | no (29 %) |
| indi_g55_o5_zsine_com_shift_s2 | 0.0409 / 0.0278 | 0.0357 / 0.0773 | PASS | PASS | 0.0000 | yes (64 %) |
| indi_g55_o6_zsine_mass_s2 | 0.0566 / 0.0140 | 0.0559 / 0.0238 | PASS | PASS | 0.0001 | yes (41 %) |
| indi_g55_o7_lemniscate_tau2_s2 | 0.2330 / 0.0615 | 0.2302 / 0.0355 | PASS | PASS | 0.0002 | yes (73 %) |
| lem6_indi_s3 | 0.2306 / 0.0353 | 0.2219 / 0.0586 | PASS | PASS | 0.0002 | yes (40 %) |
| vstep_indi_s3 | rms3 0.129 / end 0.068 / dz 0.126 | rms3 0.011 / end 0.009 / dz 0.152 | PASS | PASS | n/a | yes (1073 %) |
| indi_g55_o2_circle_z_s3 | 0.2411 / 0.0442 | 0.2408 / 0.0468 | PASS | PASS | 0.0001 | no (6 %) |
| indi_g55_o3_lemniscate_gust_s3 | 0.2278 / 0.0294 | 0.2228 / 0.0363 | PASS | PASS | 0.0000 | no (19 %) |
| indi_g55_o4_lemniscate_payload_s3 | 0.2228 / 0.0257 | 0.2220 / 0.0414 | PASS | PASS | 0.0004 | yes (38 %) |
| indi_g55_o5_zsine_com_shift_s3 | 0.0420 / 0.0175 | 0.0511 / 0.0497 | PASS | PASS | 0.0001 | yes (65 %) |
| indi_g55_o6_zsine_mass_s3 | 0.0412 / 0.0380 | 0.0531 / 0.0535 | PASS | PASS | 0.0001 | no (29 %) |
| indi_g55_o7_lemniscate_tau2_s3 | 0.2255 / 0.0316 | 0.2056 / 0.0286 | PASS | PASS | 0.0003 | no (11 %) |

## Per-scenario summary

| scenario | new worst H / V | p85 worst H / V | k1 | k2 | max key2 H diff | row |
|---|---|---|---|---|---|---|
| o1_lemniscate | H 0.2306 / V 0.0878 | H 0.2241 / V 0.0586 | 3/3 | 3/3 | 0.0006 | PASS |
| offb_vel_step | rms3 0.129 / end 0.079 / dz 0.130 | rms3 0.014 / end 0.009 / dz 0.152 | 3/3 | 3/3 | n/a | PASS |
| o2_circle_z | H 0.2490 / V 0.0577 | H 0.2467 / V 0.0702 | 3/3 | 3/3 | 0.0003 | PASS |
| o3_lemniscate_gust | H 0.2381 / V 0.0314 | H 0.2228 / V 0.0390 | 3/3 | 3/3 | 0.0004 | PASS |
| o4_lemniscate_payload | H 0.2295 / V 0.0357 | H 0.2285 / V 0.0439 | 3/3 | 3/3 | 0.0004 | PASS |
| o5_zsine_com_shift | H 0.0420 / V 0.0341 | H 0.0511 / V 0.0773 | 3/3 | 3/3 | 0.0001 | PASS |
| o6_zsine_mass | H 0.0566 / V 0.0380 | H 0.0559 / V 0.0535 | 3/3 | 3/3 | 0.0001 | PASS |
| o7_lemniscate_tau2 | H 0.2330 / V 0.0743 | H 0.2302 / V 0.0355 | 3/3 | 3/3 | 0.0003 | PASS |

Tally: key 1 24/24, key 2 24/24. Key disagreements on verdict: none. Invalid lists empty; nav_not_expected 0 at every cell. Scorer errors: none (all 24 rc 0).
Row result: **PASS 24/24** (G5.5 row).

Notes:
- Worst H over all cells 0.2490 m (o2_circle_z s1, lim 0.5685); worst V 0.0878 m (o1 lem6 s1, lim 0.3). Max key-2 H diff 0.0006 m (lem6 s2).
- offb_vel_step key-1 rms3 rose from ~0.010-0.014 m/s (p85) to 0.118-0.129 m/s (limit 0.2). Scorer `mean last 3 s` reads ~2.12 m/s vs 2.0 setpoint, i.e. a steady ~+0.12 m/s vx offset in the hold, not oscillation. All still PASS; flagged as a >30 % move.
