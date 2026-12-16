# P12 G5.5 offboard trajectories re-fly on freeze 95a59131 (24 INDI cells) vs p98 (ba446c3a)

Binary sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647, freeze 95a59131.
Flights `build/p12_g5/<cell>/` (all rc 0, status.txt). p98 reference: results/p98_refly/g5_refly/SCORES_G55.md.
Scorer: `/usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py build/p12_g5/<cell> --nav 23` (unmodified; key 1 and key 2 inside).
Raw outputs: `raw/<cell>.g55.txt`, last line JSON. Velocity step cells use the same scorer (rms3/vend/dz keys).
Limits: H <= 0.5 m (o2 0.5685 via v_rms rule), V <= 0.3 m; vel step rms3 <= 0.2, end <= 0.1, dz <= 0.3.

## Row result
| row | key 1 | key 2 | row result | key disagreement | invalid / not-computed | scorer error | p98 (ba446c3a) |
|---|---|---|---|---|---|---|---|
| G5.5 (o1 lem6 x3, offb_vel_step x3, o2-o7 x18) | 24/24 | 24/24 | PASS 24/24 | none on verdict; max key-2 H diff 0.00065 m | none (invalid lists empty, nav_not_expected 0) | none | 24/24 |

## Per-cell (new / p98 worst)
| cell | new H / V (m) | k1 | k2 | p98 H / V (m) |
|---|---|---|---|---|
| lem6_indi_s1 | 0.2376 / 0.0562 | PASS | PASS | 0.2286 / 0.0878 |
| lem6_indi_s2 | 0.2279 / 0.0621 | PASS | PASS | 0.2244 / 0.0835 |
| lem6_indi_s3 | 0.2231 / 0.0790 | PASS | PASS | 0.2306 / 0.0353 |
| vstep_indi_s1 | rms3 0.122 / end 0.087 / dz 0.114 | PASS | PASS | rms3 0.124 / end 0.079 / dz 0.130 |
| vstep_indi_s2 | rms3 0.135 / end 0.079 / dz 0.121 | PASS | PASS | rms3 0.118 / end 0.075 / dz 0.112 |
| vstep_indi_s3 | rms3 0.114 / end 0.087 / dz 0.113 | PASS | PASS | rms3 0.129 / end 0.068 / dz 0.126 |
| indi_g55_o2_circle_z_s1 | 0.2476 / 0.0386 | PASS | PASS | 0.2490 / 0.0330 |
| indi_g55_o2_circle_z_s2 | 0.2534 / 0.0440 | PASS | PASS | 0.2420 / 0.0577 |
| indi_g55_o2_circle_z_s3 | 0.2410 / 0.0958 | PASS | PASS | 0.2411 / 0.0442 |
| indi_g55_o3_lemniscate_gust_s1 | 0.2225 / 0.0353 | PASS | PASS | 0.2217 / 0.0304 |
| indi_g55_o3_lemniscate_gust_s2 | 0.2264 / 0.0225 | PASS | PASS | 0.2381 / 0.0314 |
| indi_g55_o3_lemniscate_gust_s3 | 0.2383 / 0.0184 | PASS | PASS | 0.2278 / 0.0294 |
| indi_g55_o4_lemniscate_payload_s1 | 0.2326 / 0.0368 | PASS | PASS | 0.2295 / 0.0357 |
| indi_g55_o4_lemniscate_payload_s2 | 0.2338 / 0.0324 | PASS | PASS | 0.2282 / 0.0310 |
| indi_g55_o4_lemniscate_payload_s3 | 0.2369 / 0.0428 | PASS | PASS | 0.2228 / 0.0257 |
| indi_g55_o5_zsine_com_shift_s1 | 0.0391 / 0.0313 | PASS | PASS | 0.0420 / 0.0341 |
| indi_g55_o5_zsine_com_shift_s2 | 0.0395 / 0.0248 | PASS | PASS | 0.0409 / 0.0278 |
| indi_g55_o5_zsine_com_shift_s3 | 0.0341 / 0.0267 | PASS | PASS | 0.0420 / 0.0175 |
| indi_g55_o6_zsine_mass_s1 | 0.0423 / 0.0264 | PASS | PASS | 0.0500 / 0.0257 |
| indi_g55_o6_zsine_mass_s2 | 0.0375 / 0.0509 | PASS | PASS | 0.0566 / 0.0140 |
| indi_g55_o6_zsine_mass_s3 | 0.0515 / 0.0296 | PASS | PASS | 0.0412 / 0.0380 |
| indi_g55_o7_lemniscate_tau2_s1 | 0.2206 / 0.0392 | PASS | PASS | 0.2304 / 0.0743 |
| indi_g55_o7_lemniscate_tau2_s2 | 0.2361 / 0.0419 | PASS | PASS | 0.2330 / 0.0615 |
| indi_g55_o7_lemniscate_tau2_s3 | 0.2250 / 0.0349 | PASS | PASS | 0.2255 / 0.0316 |

## Per-scenario worst (new vs p98)
| scenario | new worst H / V (m) | limit | p98 worst H / V (m) | k1 | k2 |
|---|---|---|---|---|---|
| o1_lemniscate (lem6) | H 0.2376 / V 0.0790 | 0.5 / 0.3 | H 0.2306 / V 0.0878 | 3/3 | 3/3 |
| offb_vel_step | rms3 0.135 / end 0.087 / dz 0.121 | 0.2 / 0.1 / 0.3 | rms3 0.129 / end 0.079 / dz 0.130 | 3/3 | 3/3 |
| o2_circle_z | H 0.2534 / V 0.0958 | 0.5685 / 0.3 | H 0.2490 / V 0.0577 | 3/3 | 3/3 |
| o3_lemniscate_gust | H 0.2383 / V 0.0353 | 0.5 / 0.3 | H 0.2381 / V 0.0314 | 3/3 | 3/3 |
| o4_lemniscate_payload | H 0.2369 / V 0.0428 | 0.5 / 0.3 | H 0.2295 / V 0.0357 | 3/3 | 3/3 |
| o5_zsine_com_shift | H 0.0395 / V 0.0313 | 0.5 / 0.3 | H 0.0420 / V 0.0341 | 3/3 | 3/3 |
| o6_zsine_mass | H 0.0515 / V 0.0509 | 0.5 / 0.3 | H 0.0566 / V 0.0380 | 3/3 | 3/3 |
| o7_lemniscate_tau2 | H 0.2361 / V 0.0419 | 0.5 / 0.3 | H 0.2330 / V 0.0743 | 3/3 | 3/3 |

Tally: key 1 24/24, key 2 24/24. Worst H over all cells 0.2534 m (o2_circle_z s2, lim 0.5685); worst V 0.0958 m (o2_circle_z s3, lim 0.3).
Max |H key2 - H key1| 0.00065 m; max |V key2 - V key1| 0.00014 m. Row result: **PASS 24/24**.
Velocity step: all three seeds pass both keys, with rms3 0.114-0.135 m/s (lim 0.2), so the p98 steady vx offset (~0.12 m/s) is seen again at a similar size; not separately investigated.
