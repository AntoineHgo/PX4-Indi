# G2.RATE log holes by class (S376)

Source: `indi_flight/bench/hole_report.py` run on `build/p6_refly2/<cell>.ulg` (15 cells). Per-cell JSON and text in the scratch directory `holes/`. Sim = `sim_ground_truth` (and `sensor_gyro` for the class total). Ctrl = worst of `vehicle_angular_velocity` and `actuator_motors`. Missing % is the script's count-based fraction. Max gap is the raw largest dt.

| cell | sim % (sim_ground_truth) | sim max gap ms | ctrl % (VAV / AM worst) | ctrl max gap ms | verdict |
|---|---|---|---|---|---|
| g2rate_pitch_267hz_amp0.003_s1 | 0.0142 | 6.25 | 0.0035 | 6.25 | RE-FLY (script ctrl class 1.2187 %, 600 ms hole, not in the named topics) |
| g2rate_pitch_400hz_amp0.003_s1 | 0.0071 | 5.00 | 0.0000 | 0.00 | RE-FLY (script ctrl class 0.5445 %, 271 ms hole) |
| g2rate_pitch_400hz_amp0.003_s2 | 0.0071 | 5.00 | 0.0000 | 0.00 | OK |
| g2rate_pitch_800hz_amp0.003_s1 | 0.0153 | 2.50 | 0.0224 | 2.50 | OK |
| g2rate_pitch_800hz_amp0.003_s2 | 0.0447 | 10.00 | 0.0529 | 12.50 | OK by fraction (script ctrl FAIL on single hole: 12.5 ms excess, vehicle_local_position_setpoint 23.75 ms) |
| g2rate_roll_267hz_amp0.003_s1 | 0.0425 | 11.25 | 0.0106 | 10.00 | OK |
| g2rate_roll_400hz_amp0.003_s1 | 0.0071 | 5.00 | 0.0000 | 0.00 | OK |
| g2rate_roll_400hz_amp0.003_s2 | 0.0094 | 7.50 | 0.0000 | 7.50 | RE-FLY (script ctrl class 0.7110 %, 354 ms hole) |
| g2rate_roll_800hz_amp0.003_s1 | 0.0271 | 5.00 | 0.0353 | 6.25 | OK |
| g2rate_roll_800hz_amp0.003_s2 | 0.0083 | 3.75 | 0.0260 | 5.00 | OK |
| g2rate_yaw_267hz_amp0.006_s1 | 0.0071 | 6.25 | 0.0000 | 0.00 | RE-FLY (script ctrl class 1.6405 %, 804 ms hole) |
| g2rate_yaw_400hz_amp0.006_s1 | 0.0233 | 8.75 | 0.0000 | 8.75 | OK |
| g2rate_yaw_400hz_amp0.006_s2 | 0.0071 | 5.00 | 0.0024 | 5.00 | RE-FLY (script ctrl class 0.8988 %, 439 ms hole) |
| g2rate_yaw_800hz_amp0.006_s1 | 0.0048 | 2.50 | 0.0238 | 3.75 | OK |
| g2rate_yaw_800hz_amp0.006_s2 | 0.0259 | 3.75 | 0.0377 | 3.75 | OK |

Class results: no cell has a sim class above 0.1 % (largest sim_ground_truth value 0.0447 %, limit 0.05 % in the script). The named ctrl topics (VAV, AM) are all at or below 0.053 %. The controller class total from the script exceeds 0.1 % in 5 cells (pitch 267 s1, pitch 400 s1, roll 400 s2, yaw 267 s1, yaw 400 s2). Those long holes (0.5 to 1.6 % of samples, 270 to 800 ms) sit in a controller-class topic that the per-topic rows did not attribute. This is NOT COMPUTED per topic, because the json `topics` list lacks a row carrying that max; the cause needs a follow-up check of the script's class aggregation.

Sim_ground_truth artefact question:
1. The sim_ground_truth median logged interval equals the nominal step rate of each cell (266.7, 400 or 800 Hz), so its missing % is not explained by a lower logging rate; the holes are isolated 1-sample gaps.
2. sensor_gyro, a second sim-class topic at the same rate, shows similar hole counts in the same cells, which argues against a sim_ground_truth-only logging artefact (time coincidence not checked).
3. The `*_groundtruth` sim-info topics show about 13 % missing with a median dt at the step rate; the script excludes them from the verdict, and I did not explain them.
