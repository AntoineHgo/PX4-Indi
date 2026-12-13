# P98 R4 G2.RATE and G2.STEP_YAW scores on freeze ba446c3a (18 re-flown cells)

Scored with /usr/bin/python3 on the host, no docker, no scripts edited. Raw outputs in indi_flight/results/p98_refly/g2g4_refly/r4/. Runs in build/p98_g2g4/ (not touched).

## Binary sha check (run.json['p85'])
18/18 runs (15 rate, 3 yaw step) carry binary_sha256 = 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a. Stack indi in all. Deviations: none.

Limits as p85: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required (both keys). Hole report PASS/FAIL from hole_report.py (topic list from its json). Last column = p85 k1 PM / GM / DM ms of the same cell.

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report | p85 k1 PM / GM / DM ms |
|---|---|---|---|---|---|---|---|---|---|---|
| roll_800hz_s1 | 45.33 | 10.70 | 24.1 | 45.30 | 10.66 | 24.1 | True/True | PASS | FAIL: sim_ground_truth (sim, 10 hole(s), max 14 ms), vehicle_attitude_groundtruth (sim-info, 10960 hole(s), max 14 ms), vehicle_angular_velocity_groundtruth (sim-info, 11039 hole(s), max 14 ms), vehicle_local_position_groundtruth (sim-info, 10984 hole(s), max 14 ms), sensor_gyro (sim, 11 hole(s), max 14 ms), vehicle_angular_velocity (controller, 14 hole(s), max 15 ms), actuator_motors (controller, 17 hole(s), max 15 ms), indi_control_status (controller, 1 hole(s), max 24 ms) | 45.51 / 10.86 / 23.8 |
| roll_800hz_s2 | 45.96 | 10.72 | 24.8 | 45.97 | 10.68 | 24.8 | True/True | PASS | PASS | 45.52 / 10.94 / 23.8 |
| roll_400hz_s1 | 45.19 | 9.17 | 26.4 | 45.21 | 9.18 | 26.4 | True/True | PASS | FAIL: vehicle_local_position_setpoint (controller, 0 hole(s), max 24 ms) | 45.64 / 9.12 / 26.5 |
| roll_400hz_s2 | 45.26 | 9.19 | 26.8 | 45.28 | 9.20 | 26.8 | True/True | PASS | PASS | 45.58 / 9.12 / 26.4 |
| roll_267hz_s1 | 45.54 | 9.74 | 29.5 | 45.60 | 9.79 | 29.5 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 771 ms) | 45.63 / 9.72 / 29.2 |
| pitch_800hz_s1 | 45.34 | 10.65 | 24.1 | 45.33 | 10.62 | 24.1 | True/True | PASS | FAIL: vehicle_attitude_groundtruth (sim-info, 11326 hole(s), max 4 ms), vehicle_angular_velocity_groundtruth (sim-info, 11385 hole(s), max 4 ms), vehicle_local_position_groundtruth (sim-info, 11344 hole(s), max 4 ms), indi_control_status (controller, 1 hole(s), max 281 ms) | 45.40 / 10.89 / 23.7 |
| pitch_800hz_s2 | INVALID | INVALID | INVALID | INVALID | INVALID | INVALID | False/False | INVALID |  | 45.48 / 10.88 / 23.8 |
| pitch_400hz_s1 | 45.41 | 9.13 | 26.4 | 45.43 | 9.15 | 26.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 402 ms) | 45.61 / 9.10 / 26.5 |
| pitch_400hz_s2 | 45.49 | 9.16 | 26.7 | 45.51 | 9.17 | 26.7 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 422 ms) | 45.65 / 9.12 / 26.5 |
| pitch_267hz_s1 | 46.07 | 9.75 | 29.8 | 46.10 | 9.78 | 29.9 | True/True | PASS | PASS | 45.67 / 9.72 / 29.3 |
| yaw_800hz_s1 | 49.84 | 10.81 | 25.2 | 49.80 | 10.80 | 25.2 | True/True | PASS | PASS | 49.92 / 10.69 / 24.9 |
| yaw_800hz_s2 | 49.91 | 10.71 | 25.1 | 49.90 | 10.72 | 25.1 | True/True | PASS | PASS | 49.97 / 10.67 / 24.9 |
| yaw_400hz_s1 | 51.50 | 11.31 | 28.8 | 51.51 | 11.35 | 28.8 | True/True | PASS | PASS | 51.32 / 11.29 / 28.4 |
| yaw_400hz_s2 | 51.17 | 11.30 | 28.3 | 51.21 | 11.34 | 28.3 | True/True | PASS | PASS | 51.52 / 11.37 / 28.6 |
| yaw_267hz_s1 | 52.06 | 11.59 | 32.1 | 52.09 | 11.62 | 32.1 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 556 ms) | 52.30 / 11.72 / 31.8 |

Tally per axis (rate):

- roll: 5 cells, margins PASS 5/5, hole report PASS 2/5; min PM 45.19 (roll_400hz_s1), min GM 9.17 (roll_400hz_s1), min DM 24.1 ms (roll_800hz_s1); hole FAIL topics: sim_ground_truth x1, vehicle_attitude_groundtruth x1, vehicle_angular_velocity_groundtruth x1, vehicle_local_position_groundtruth x1, sensor_gyro x1, vehicle_angular_velocity x1, actuator_motors x1, indi_control_status x2, vehicle_local_position_setpoint x1
- pitch: 5 cells, margins PASS 4/5, hole report PASS 1/5; min PM 45.33 (pitch_800hz_s1), min GM 9.13 (pitch_400hz_s1), min DM 24.1 ms (pitch_800hz_s1); INVALID: pitch_800hz_s2: disturbance.csv empty (k1 refused "no torque columns or too few rows", no k1 json; k2 IndexError, no k2 json; hole report json written, not scored); hole FAIL topics: vehicle_attitude_groundtruth x1, vehicle_angular_velocity_groundtruth x1, vehicle_local_position_groundtruth x1, indi_control_status x3
- yaw: 5 cells, margins PASS 5/5, hole report PASS 4/5; min PM 49.80 (yaw_800hz_s1), min GM 10.71 (yaw_800hz_s2), min DM 25.1 ms (yaw_800hz_s2); hole FAIL topics: indi_control_status x1

## G2.STEP_YAW (45 deg step; overshoot <= 5 %, 2 % settle <= 1350 ms)

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle | verdict | p85 k1 OS % / settle ms |
|---|---|---|---|---|---|---|---|
| yaw s1 | 0.04 | 1038.75 | 0.04 | 1038.80 | 0.00 / nan | PASS | 0.02 / 1000.00 |
| yaw s2 | 0.08 | 1051.25 | 0.08 | 1051.20 | 0.00 / nan | PASS | 0.00 / 1048.75 |
| yaw s3 | 0.03 | 1041.25 | 0.03 | 1041.20 | 0.00 / nan | PASS | 0.11 / 1031.25 |

Tally G2.STEP_YAW: 3/3 PASS both keys. No FAIL.

## Commands (cwd repo root; R=build/p98_g2g4, O=indi_flight/results/p98_refly/g2g4_refly/r4, B=indi_flight/bench, python /usr/bin/python3)
```
g2_rate_cell.py          $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k1_<run>.json
g2_rate_key2_cli.py     $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k2_<run>.json
hole_report.py          $R/<run>/z.ulg --out $O/rate_holes_<run>.json
g2_step_metrics.py --sp-source trajectory_setpoint $O/step_yaw_k1.json $R/indi_g2step_yaw_s{1,2,3}
t127_step_metrics_key.py --sp-source trajectory_setpoint $R/indi_g2step_yaw_s<n> $O/step_yaw_k2_s<n>.md
```
<rate Hz: 800, 400, 267 from the cell name; 267 Hz cells passed --rate-hz 267>

## Verdict reading (S471, orchestrator)
- pitch_800hz_s2 INVALID: the flight FAILED (driver .out: wall timeout 96 s in phase inj_wait, sim stalled at t=71.5 s;
  empty disturbance.csv) although status.txt says rc 0 (loop.sh records the wrapper rc, not the driver verdict:
  rc 0 does not prove a good flight; scorers caught it). Re-fly.
- Hole report: indi_control_status-only FAILs (roll 267, pitch 400 s1/s2, yaw 267) and sim-info ground-truth topics
  (pitch_800hz_s1) do not touch the margins, per D-AUTO-C-P85HOLES. roll_800hz_s1 has holes on GATES rate-loop topics
  (vehicle_angular_velocity 14, actuator_motors 17, sensor_gyro 11, max 15 ms): re-fly per the G2 hole precedent.
  roll_400hz_s1 flags vehicle_local_position_setpoint (0 holes, max 24 ms), a topic outside the precedent: re-fly.
- Margins: every valid cell PASS both keys (roll PM >= 45.19, pitch >= 45.33, yaw >= 49.80; GM >= 9.13 dB; DM >= 24.1
  ms), within 0.5 deg of p85; k1/k2 agree. G2.STEP_YAW 3/3 PASS both keys.
- Row R4 closes after the 3 re-flies (pitch_800hz_s2, roll_800hz_s1, roll_400hz_s1); old and new values both kept.
