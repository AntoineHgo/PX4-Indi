# p16 R4 G2.RATE and G2.STEP_YAW scores, freeze 4d47c8d3 (18 cells)

Source: build/p16_refly/g2g4/. Raw outputs: build/p16_refly/score/r4/ (rate_k1_*, rate_k2_*, rate_holes_*, step_yaw_*; rc.txt). Binary sha256 prefix in run.json: cdb0d9c4 on all 55 G2/G4 and STEP_RP cells (firmware 4d47c8d3b3). Scorers unedited, /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps (rebuilt with pip --target), host, no docker. Criteria: GATES.md S521 (limits of the 84a82071 re-fly). Drivers: score_scripts/ (run_r2r4.sh, run_g4.sh, gen.py). "v4" = r3f value of the same cell (freeze 84a82071, binary 688d81b6).
Limits: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required (both keys).

Result: G2.RATE margins 15/15 PASS on both keys, all valid (v4 14/15: pitch_400hz_s1 INVALID on key 1 as flown; see r3f/REFLY_PITCH400_S1.md). G2.STEP_YAW 3/3 PASS on both keys (v4 3/3).
Holes (informational, not in the margin verdict): hole report FAIL on 4 of 15 rate cells (v4 8 of 15), rc 1 in rc.txt: pitch_400hz_s2, roll_267hz_s1, yaw_400hz_s1, yaw_267hz_s1, each one indi_control_status hole (331-542 ms). Not investigated.
Worst key-1 margins (PM / GM / DM ms): roll 48.24 / 8.37 / 37.1; pitch 48.31 / 8.42 / 37.0; yaw 57.14 / 13.26 / 38.2.

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report | v4 k1 PM / GM / DM ms |
|---|---|---|---|---|---|---|---|---|---|---|
| pitch_800hz_s1 | 51.67 | 9.00 | 37.1 | 51.67 | 9.00 | 37.1 | True/True | PASS | PASS | 52.16 / 8.83 / 37.6 |
| pitch_800hz_s2 | 51.64 | 9.00 | 37.0 | 51.65 | 9.00 | 37.0 | True/True | PASS | PASS | 52.26 / 8.86 / 37.6 |
| pitch_400hz_s1 | 50.09 | 8.42 | 39.6 | 50.10 | 8.43 | 39.6 | True/True | PASS | PASS | 50.95 / 8.15 / 40.6 |
| pitch_400hz_s2 | 50.05 | 8.43 | 39.6 | 50.07 | 8.43 | 39.6 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 440 ms) | 50.89 / 7.99 / 41.1 |
| pitch_267hz_s1 | 48.31 | 8.43 | 39.6 | 48.32 | 8.43 | 39.6 | True/True | PASS | PASS | 49.47 / 7.82 / 41.4 |
| roll_800hz_s1 | 51.59 | 8.98 | 37.1 | 51.60 | 8.98 | 37.1 | True/True | PASS | PASS | 52.28 / 8.85 / 37.7 |
| roll_800hz_s2 | 51.74 | 8.97 | 37.2 | 51.74 | 8.97 | 37.2 | True/True | PASS | PASS | 52.19 / 8.85 / 37.6 |
| roll_400hz_s1 | 49.99 | 8.40 | 39.6 | 50.00 | 8.40 | 39.6 | True/True | PASS | PASS | 51.33 / 8.04 / 41.1 |
| roll_400hz_s2 | 50.15 | 8.43 | 39.7 | 50.16 | 8.43 | 39.7 | True/True | PASS | PASS | 51.15 / 8.16 / 40.8 |
| roll_267hz_s1 | 48.24 | 8.37 | 39.4 | 48.26 | 8.37 | 39.4 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 542 ms) | 49.75 / 7.99 / 41.0 |
| yaw_800hz_s1 | 57.91 | 14.05 | 38.5 | 57.92 | 14.05 | 38.5 | True/True | PASS | PASS | 58.37 / 14.02 / 39.1 |
| yaw_800hz_s2 | 57.85 | 14.60 | 38.2 | 57.86 | 14.61 | 38.2 | True/True | PASS | PASS | 58.52 / 13.96 / 38.9 |
| yaw_400hz_s1 | 58.17 | 13.75 | 42.3 | 58.17 | 13.81 | 42.3 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 331 ms) | 59.13 / 13.64 / 43.4 |
| yaw_400hz_s2 | 58.36 | 13.73 | 42.5 | 58.37 | 13.76 | 42.6 | True/True | PASS | PASS | 59.11 / 13.57 / 43.3 |
| yaw_267hz_s1 | 57.14 | 13.26 | 43.0 | 57.18 | 13.36 | 43.0 | True/True | PASS | FAIL: indi_control_status (controller, 1 hole(s), max 429 ms) | 58.66 / 13.07 / 44.4 |

## G2.STEP_YAW (45 deg step; overshoot <= 5 %, 2 % settle <= 1350 ms)

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle ms | verdict | v4 k1 OS % / settle ms |
|---|---|---|---|---|---|---|---|
| yaw s1 | 0.13 | 1035.00 | 0.13 | 1035.0 | 0.00 / 1261.2 | PASS | 0.12 / 1023.75 |
| yaw s2 | 0.09 | 1018.75 | 0.09 | 1018.8 | 0.00 / nan | PASS | 0.15 / 1040.00 |
| yaw s3 | 0.27 | 1031.25 | 0.27 | 1031.2 | 0.00 / 1138.8 | PASS | 0.13 / 1027.50 |
