# p17 R4 G2.RATE and G2.STEP_YAW scores, firmware ac424d5c20 (18 cells)

Source: build/p17_refly/g2g4/. Raw outputs: build/p17_refly/score/r4/ (rate_k1_*, rate_k2_*, rate_holes_*, step_yaw_*; rc.txt). Firmware pr/indi-control ac424d5c20; binary sha256 prefix 47b8d27a in all run.json of g2g4 (47), g5 (33), r6 (39); the commit string is recorded only in the three g57 run.json. /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps, host, no docker. Scorers unedited. Criteria: GATES.md S527. "v5" = same cell in ../p16_refly (binary cdb0d9c4).
Limits: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required (both keys).

Result: G2.RATE margins 15/15 PASS on both keys, all valid (v5 15/15). G2.STEP_YAW 3/3 PASS on both keys (v5 3/3). No INVALID, not-computed or FAIL margin cell.
Holes (informational, not in the margin verdict): hole report FAIL (rc 1) on 5 of 15 rate cells (v5 4 of 15): pitch_267hz_s1, roll_400hz_s1, roll_400hz_s2, yaw_400hz_s1, yaw_400hz_s2, each one indi_control_status hole (350-536 ms).
Worst key-1 margins (PM / GM / DM ms): roll 48.31 / 8.40 / 37.1; pitch 48.32 / 8.40 / 37.1; yaw 56.98 / 13.14 / 38.4. Worst STEP_YAW: OS 0.29 % (<= 5), settle 1036 ms (<= 1350).
Against v5: roll 48.24 / 8.37 / 37.1; pitch 48.31 / 8.42 / 37.0; yaw 57.14 / 13.26 / 38.2; STEP_YAW OS 0.27 %, settle 1035 ms.

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report | v5 k1 PM / GM / DM ms |
|---|---|---|---|---|---|---|---|---|---|---|
| pitch_800hz_s1 | 51.70 | 8.95 | 37.1 | 51.70 | 8.95 | 37.1 | True/True | PASS | PASS | 51.67 / 9.00 / 37.1 |
| pitch_800hz_s2 | 51.75 | 8.97 | 37.1 | 51.75 | 8.97 | 37.1 | True/True | PASS | PASS | 51.64 / 9.00 / 37.0 |
| pitch_400hz_s1 | 50.13 | 8.43 | 39.7 | 50.14 | 8.43 | 39.7 | True/True | PASS | PASS | 50.09 / 8.42 / 39.6 |
| pitch_400hz_s2 | 50.08 | 8.44 | 39.6 | 50.09 | 8.44 | 39.6 | True/True | PASS | PASS | 50.05 / 8.43 / 39.6 |
| pitch_267hz_s1 | 48.32 | 8.40 | 39.5 | 48.34 | 8.40 | 39.5 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 462 ms) | 48.31 / 8.43 / 39.6 |
| roll_800hz_s1 | 51.73 | 8.98 | 37.1 | 51.73 | 8.98 | 37.1 | True/True | PASS | PASS | 51.59 / 8.98 / 37.1 |
| roll_800hz_s2 | 51.59 | 8.96 | 37.1 | 51.60 | 8.97 | 37.1 | True/True | PASS | PASS | 51.74 / 8.97 / 37.2 |
| roll_400hz_s1 | 50.05 | 8.43 | 39.8 | 50.06 | 8.43 | 39.8 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 536 ms) | 49.99 / 8.40 / 39.6 |
| roll_400hz_s2 | 50.13 | 8.40 | 39.7 | 50.15 | 8.41 | 39.7 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 536 ms) | 50.15 / 8.43 / 39.7 |
| roll_267hz_s1 | 48.31 | 8.40 | 39.5 | 48.33 | 8.40 | 39.5 | True/True | PASS | PASS | 48.24 / 8.37 / 39.4 |
| yaw_800hz_s1 | 57.95 | 14.34 | 38.4 | 57.95 | 14.33 | 38.4 | True/True | PASS | PASS | 57.91 / 14.05 / 38.5 |
| yaw_800hz_s2 | 58.18 | 14.30 | 38.7 | 58.18 | 14.30 | 38.7 | True/True | PASS | PASS | 57.85 / 14.60 / 38.2 |
| yaw_400hz_s1 | 58.13 | 13.65 | 42.3 | 58.15 | 13.68 | 42.3 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 350 ms) | 58.17 / 13.75 / 42.3 |
| yaw_400hz_s2 | 58.32 | 14.07 | 42.4 | 58.34 | 14.10 | 42.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 439 ms) | 58.36 / 13.73 / 42.5 |
| yaw_267hz_s1 | 56.98 | 13.14 | 42.8 | 57.00 | 13.25 | 42.9 | True/True | PASS | PASS | 57.14 / 13.26 / 43.0 |

## G2.STEP_YAW (45 deg step; overshoot <= 5 %, 2 % settle <= 1350 ms)

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle ms | verdict | v5 k1 OS % / settle ms |
|---|---|---|---|---|---|---|---|
| yaw s1 | 0.29 | 1007.50 | 0.29 | 1007.5 | 0.00 / 3320.0 | PASS | 0.13 / 1035.00 |
| yaw s2 | 0.18 | 1015.00 | 0.18 | 1015.0 | 0.00 / 1712.5 | PASS | 0.09 / 1018.75 |
| yaw s3 | 0.10 | 1036.25 | 0.10 | 1036.2 | 0.00 / 1452.5 | PASS | 0.27 / 1031.25 |
