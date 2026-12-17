# r3f R4 G2.RATE and G2.STEP_YAW scores on binary 688d81b6 (18 cells)

Scored with /usr/bin/python3 (PYTHONPATH=/tmp/f1_pydeps for scipy) on the host, no docker, no scorer edited. Raw outputs: build/r3f_688d/score/r4/ (rate_k1_*, rate_k2_*, rate_holes_*, step_yaw_*; rc.txt has every exit status). Driver: indi_flight/results/p12_refly/r3f/score_scripts/run_r2r4.sh; tables built by gen.py (same dir).
Binary sha: all 47 run.json carry 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74. Flight status: 47/47 rc 0 (g2g4_status.txt).
Limits as S493: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required (both keys). Last column = S493 (95a59131) key-1 PM / GM / DM ms of the same cell (indi_flight/results/p12_refly/g2g4/SCORES_R4_G2RATE.md), not p98.

Result: G2.RATE margins 14/15 PASS on both keys. 1 INVALID: pitch_400hz_s1 on key 1, cause from g2_rate_cell.py output: `gap 102.5 ms > 30 ms (3 status periods) in c` (measured esc_status torque source; key-1 cross-check valid False). Key 2 on the same flight is valid and PASS (PM 51.18 / GM 8.12 / DM 40.7 ms). Key-1 numbers are shown, not dropped. G2.STEP_YAW 3/3 PASS.
Holes (informational, not in the margin verdict): hole report FAIL on 8 of 15 rate cells. Most are single indi_control_status holes (280-804 ms). New compared with S493: yaw_800hz_s1 has holes on rate-loop topics (vehicle_angular_velocity 229, actuator_motors 244, max 9 ms each), and pitch_400hz_s2 / pitch_267hz_s1 have sensor_gyro and sim_ground_truth holes (max 10-16 ms). Not investigated here.
Worst key-1 margins (PM / GM / DM ms): roll 49.75 / 7.99 (roll_267hz_s1) / 37.6 (roll_800hz_s2); pitch 49.47 / 7.82 (pitch_267hz_s1) / 37.6 (pitch_800hz_s1); yaw 58.37 / 13.07 (yaw_267hz_s1) / 38.9 (yaw_800hz_s2).

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report | S493 k1 PM / GM / DM ms |
|---|---|---|---|---|---|---|---|---|---|---|
| pitch_800hz_s1 | 52.16 | 8.83 | 37.6 | 52.16 | 8.83 | 37.6 | True/True | PASS | PASS | 52.15 / 8.82 / 37.5 |
| pitch_800hz_s2 | 52.26 | 8.86 | 37.6 | 52.26 | 8.86 | 37.6 | True/True | PASS | PASS | 52.20 / 8.85 / 37.6 |
| pitch_400hz_s1 | 50.95 | 8.15 | 40.6 | 51.18 | 8.12 | 40.7 | False/True | INVALID | FAIL: indi_control_status (controller, 1 hole(s), max 280 ms) | 51.05 / 8.12 / 40.7 |
| pitch_400hz_s2 | 50.89 | 7.99 | 41.1 | 50.90 | 7.99 | 41.1 | True/True | PASS | FAIL: sim_ground_truth (sim, 76 hole(s), max 11 ms), sensor_gyro (sim, 51 hole(s), max 10 ms), indi_control_status (controller, 1 hole(s), max 540 ms) | 51.12 / 8.16 / 40.8 |
| pitch_267hz_s1 | 49.47 | 7.82 | 41.4 | 49.50 | 7.81 | 41.4 | True/True | PASS | FAIL: sim_ground_truth (sim, 42 hole(s), max 16 ms), sensor_gyro (sim, 37 hole(s), max 16 ms), vehicle_torque_setpoint (controller, 2 hole(s), max 15 ms), indi_control_status (controller, 1 hole(s), max 291 ms) | 49.91 / 7.97 / 41.1 |
| roll_800hz_s1 | 52.28 | 8.85 | 37.7 | 52.28 | 8.85 | 37.7 | True/True | PASS | PASS | 52.18 / 8.84 / 37.6 |
| roll_800hz_s2 | 52.19 | 8.85 | 37.6 | 52.21 | 8.85 | 37.6 | True/True | PASS | PASS | 52.39 / 8.85 / 37.7 |
| roll_400hz_s1 | 51.33 | 8.04 | 41.1 | 51.34 | 8.04 | 41.1 | True/True | PASS | PASS | 51.09 / 8.15 / 40.8 |
| roll_400hz_s2 | 51.15 | 8.16 | 40.8 | 51.16 | 8.16 | 40.8 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 370 ms) | 51.11 / 8.12 / 40.7 |
| roll_267hz_s1 | 49.75 | 7.99 | 41.0 | 49.78 | 7.99 | 41.1 | True/True | PASS | PASS | 49.93 / 7.99 / 41.2 |
| yaw_800hz_s1 | 58.37 | 14.02 | 39.1 | 58.36 | 13.94 | 39.2 | True/True | PASS | FAIL: sim_ground_truth (sim, 222 hole(s), max 9 ms), sensor_gyro (sim, 229 hole(s), max 9 ms), vehicle_angular_velocity (controller, 229 hole(s), max 9 ms), vehicle_torque_setpoint (controller, 144 hole(s), max 9 ms), actuator_motors (controller, 244 hole(s), max 9 ms) | 58.56 / 14.16 / 39.0 |
| yaw_800hz_s2 | 58.52 | 13.96 | 38.9 | 58.53 | 13.97 | 38.9 | True/True | PASS | PASS | 58.49 / 14.53 / 38.9 |
| yaw_400hz_s1 | 59.13 | 13.64 | 43.4 | 59.14 | 13.69 | 43.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 410 ms) | 59.18 / 13.73 / 43.4 |
| yaw_400hz_s2 | 59.11 | 13.57 | 43.3 | 59.11 | 13.61 | 43.3 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 280 ms) | 59.25 / 13.47 / 43.3 |
| yaw_267hz_s1 | 58.66 | 13.07 | 44.4 | 58.70 | 13.18 | 44.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 804 ms) | 58.57 / 13.17 / 44.3 |

## G2.STEP_YAW (45 deg step; overshoot <= 5 %, 2 % settle <= 1350 ms)

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle ms | verdict | S493 k1 OS % / settle ms |
|---|---|---|---|---|---|---|---|
| yaw s1 | 0.12 | 1023.75 | 0.12 | 1023.8 | 0.00 / 1231.2 | PASS | 0.14 / 1021.25 |
| yaw s2 | 0.15 | 1040.00 | 0.15 | 1040.0 | 0.00 / 1322.5 | PASS | 0.13 / 1026.25 |
| yaw s3 | 0.13 | 1027.50 | 0.13 | 1027.5 | 0.00 / nan | PASS | 0.07 / 1028.75 |
