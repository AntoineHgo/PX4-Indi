# S493 R4 G2.RATE and G2.STEP_YAW scores on freeze 95a59131 (18 cells)

Scored with /usr/bin/python3 on the host, no docker, no scorer edited. Raw outputs in build/p12_g2g4/score/r4/ (rate_k1_*, rate_k2_*, rate_holes_*, step_yaw_*; rc.txt has every exit status). Script: indi_flight/results/p12_refly/g2g4/score_scripts/run_r2r4.sh.
Binary sha: all 47 run.json carry 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647 (p98 was 3d97667b...). Flight check: status 47/47 rc 0, no FAILED line in the .out files, disturbance.csv non-empty for every rate cell (pitch_800hz_s2, the p98 INVALID, is valid now).

Limits as p85/p98: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required (both keys). Last column = p98 (ba446c3a) k1 PM / GM / DM ms of the same cell.

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report | p98 k1 PM / GM / DM ms |
|---|---|---|---|---|---|---|---|---|---|---|
| pitch_800hz_s1 | 52.15 | 8.82 | 37.5 | 52.15 | 8.82 | 37.6 | True/True | PASS | PASS | 45.34 / 10.65 / 24.1 |
| pitch_800hz_s2 | 52.20 | 8.85 | 37.6 | 52.20 | 8.85 | 37.6 | True/True | PASS | PASS | INVALID / INVALID / INVALID |
| pitch_400hz_s1 | 51.05 | 8.12 | 40.7 | 51.07 | 8.12 | 40.7 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 411 ms) | 45.41 / 9.13 / 26.4 |
| pitch_400hz_s2 | 51.12 | 8.16 | 40.8 | 51.13 | 8.16 | 40.8 | True/True | PASS | PASS | 45.49 / 9.16 / 26.7 |
| pitch_267hz_s1 | 49.91 | 7.97 | 41.1 | 49.95 | 7.97 | 41.1 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 406 ms) | 46.07 / 9.75 / 29.8 |
| roll_800hz_s1 | 52.18 | 8.84 | 37.6 | 52.19 | 8.84 | 37.6 | True/True | PASS | PASS | 45.33 / 10.70 / 24.1 |
| roll_800hz_s2 | 52.39 | 8.85 | 37.7 | 52.39 | 8.85 | 37.7 | True/True | PASS | PASS | 45.96 / 10.72 / 24.8 |
| roll_400hz_s1 | 51.09 | 8.15 | 40.8 | 51.10 | 8.15 | 40.8 | True/True | PASS | PASS | 45.19 / 9.17 / 26.4 |
| roll_400hz_s2 | 51.11 | 8.12 | 40.7 | 51.12 | 8.12 | 40.8 | True/True | PASS | PASS | 45.26 / 9.19 / 26.8 |
| roll_267hz_s1 | 49.93 | 7.99 | 41.2 | 49.96 | 7.99 | 41.3 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 280 ms) | 45.54 / 9.74 / 29.5 |
| yaw_800hz_s1 | 58.56 | 14.16 | 39.0 | 58.56 | 14.19 | 39.0 | True/True | PASS | PASS | 49.84 / 10.81 / 25.2 |
| yaw_800hz_s2 | 58.49 | 14.53 | 38.9 | 58.48 | 14.53 | 38.9 | True/True | PASS | PASS | 49.91 / 10.71 / 25.1 |
| yaw_400hz_s1 | 59.18 | 13.73 | 43.4 | 59.20 | 13.76 | 43.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 410 ms) | 51.50 / 11.31 / 28.8 |
| yaw_400hz_s2 | 59.25 | 13.47 | 43.3 | 59.27 | 13.51 | 43.3 | True/True | PASS | PASS | 51.17 / 11.30 / 28.3 |
| yaw_267hz_s1 | 58.57 | 13.17 | 44.3 | 58.59 | 13.27 | 44.3 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 704 ms) | 52.06 / 11.59 / 32.1 |

Exit status: g2_rate_cell.py and g2_rate_key2_cli.py 30/30 rc 0; hole_report.py rc 1 on the 5 cells with FAIL (it exits 1 on FAIL, output complete).

Tally per axis (rate):

- roll: 5/5 margins PASS (both keys), hole report PASS 4/5; min PM 49.93 (roll_267hz_s1), min GM 7.99 dB (roll_267hz_s1), min DM 37.6 ms (roll_800hz_s1).
- pitch: 5/5 margins PASS, hole report PASS 3/5; min PM 49.91 (pitch_267hz_s1), min GM 7.97 dB (pitch_267hz_s1), min DM 37.5 ms (pitch_800hz_s1).
- yaw: 5/5 margins PASS, hole report PASS 3/5; min PM 58.49 (yaw_800hz_s2), min GM 13.17 dB (yaw_267hz_s1), min DM 38.9 ms (yaw_800hz_s2).
- Total G2.RATE margins 15/15 PASS on both keys, k1/k2 agree within 0.2 deg / 0.15 dB / 0.2 ms.
- Hole report FAIL cells (5): every one is a single indi_control_status hole (280-704 ms, 100 Hz status topic), no rate-loop topic (sensor_gyro, vehicle_angular_velocity, actuator_motors) has a hole in any cell. Same class as p98 D-AUTO-C-P85HOLES (does not touch the margins); the p98 roll_800hz_s1 / roll_400hz_s1 hole FAILs on rate-loop topics did not recur.

## Change against p98 (stated, not a seed effect)

All 15 cells moved the same way: PM +4 to +9 deg (p98 45.2-52.3, now 49.9-59.3), DM +12 to +14 ms (24-32 ms, now 37.5-44.3), GM -1.0 to -1.9 dB on roll/pitch (p98 9.1-10.7, now 7.97-8.85) and +1.6 to +3.4 dB on yaw (p98 10.7-11.6, now 13.2-14.5). The same-cell seed spread is at most 0.6 deg PM and 0.1 dB GM in p98 and 0.3 deg / 0.05 dB in this batch, so these shifts are far outside it; they follow the new freeze. GM on roll/pitch is the smallest margin now (7.97 dB, limit 6). Cause not investigated here.

## G2.STEP_YAW (45 deg step; overshoot <= 5 %, 2 % settle <= 1350 ms)

Commands: g2_step_metrics.py --sp-source trajectory_setpoint build/p12_g2g4/score/r4/step_yaw_k1.json build/p12_g2g4/indi_g2step_yaw_s{1,2,3} ; t127_step_metrics_key.py --sp-source trajectory_setpoint build/p12_g2g4/indi_g2step_yaw_s<n> build/p12_g2g4/score/r4/step_yaw_k2_s<n>.md (all rc 0).

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle ms | verdict | p98 k1 OS % / settle ms |
|---|---|---|---|---|---|---|---|
| yaw s1 | 0.14 | 1021.25 | 0.14 | 1021.2 | 0.00 / 1282.5 | PASS | 0.04 / 1038.75 |
| yaw s2 | 0.13 | 1026.25 | 0.13 | 1026.2 | 0.00 / 1302.5 | PASS | 0.08 / 1051.25 |
| yaw s3 | 0.07 | 1028.75 | 0.07 | 1028.8 | 0.00 / 1511.2 | PASS | 0.03 / 1041.25 |

Tally G2.STEP_YAW: 3/3 PASS both keys (worst overshoot 0.14 %, worst settle 1029 ms of 1350). Note: truth (gt_g2) settle is now finite (p98: NaN) and is 1512 ms on s3, above 1350; the verdict is on est_g2 as in p85/p98 (P6 precedent: truth settle is not a gate input). Flagged for the owner.

## Commands (cwd repo root; R=build/p12_g2g4, O=build/p12_g2g4/score/r4, B=indi_flight/bench, /usr/bin/python3)

    g2_rate_cell.py     $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k1_<run>.json
    g2_rate_key2_cli.py $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k2_<run>.json
    hole_report.py      $R/<run>/z.ulg --out $O/rate_holes_<run>.json
    g2_step_metrics.py --sp-source trajectory_setpoint $O/step_yaw_k1.json $R/indi_g2step_yaw_s{1,2,3}
    t127_step_metrics_key.py --sp-source trajectory_setpoint $R/indi_g2step_yaw_s<n> $O/step_yaw_k2_s<n>.md

(rate Hz 800, 400, 267 from the cell name; 267 Hz cells passed --rate-hz 267.)

Information only (scorer k1 json `alt`, command-based c, not the verdict): alt GM 6.81-7.43 dB on roll/pitch (limit 6), PM >= 50.7, 15/15 alt pass.
