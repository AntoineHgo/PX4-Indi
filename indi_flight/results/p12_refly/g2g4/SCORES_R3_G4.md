# S493 R3 G4 INDI re-fly scores on freeze 95a59131 (18 cells, 18 scored, 0 INVALID)

Counts: G4.PROFILES 18/18 key 1 PASS, 18/18 key 2 PASS, key agreement 18/18. G4.CHATTER 18/18 PASS on both keys (hover 9/9 strictly unflagged on both keys; cruise 9/9 flagged at the 33.3 Hz harness line and PASS with stated limit, D-OWNER-G4CHATTER, as in p85 and p98). Hover flagged cells: 0. Clip fraction 0 in all 18.
Scoring: the p85 score.sh loop re-run in docker (px4-indi-sim image: the host python lacks scipy, which checks.py and the g4 scorers need) with only the data path changed, D=build/p12_g2g4/$N instead of build/p85/$N (copy: indi_flight/results/p12_refly/g2g4/score_scripts/run_g4.sh; diff to results/p85_g4/score.sh is that one line). Command: `indi_project/docker/run.sh -n s493g4 -t 3000 -e G4OUT=build/p12_g2g4/score/r3 -- bash build/p12_g2g4/score/run_g4.sh`. Scorers in indi_flight/bench/ and checks.py (results/p6_g4_pretest_s319) unedited. All .err files empty. Raw outputs: build/p12_g2g4/score/r3/ (checks_, g4m_, g4m2_, chat1_, chat2_, windows.txt).
Verdict limits as p98 (R20 % / R4 % / C20 / clip): hover quiet 1/3/0.004/0, typical 1.5/4/0.006/0, harsh 3/6/0.012/0.001; cruise R20 and C20 = hover x1.5, cruise R4 reported not judged. Last column = p98 (ba446c3a) key 1 R20 / R4 / C20 (verdict).
Flight check: 18/18 G4 flights rc 0, no FAILED line, flight.ulg present; hover_quiet_s2 (INVALID in p98, wall timeout) is valid now.

## G4.PROFILES

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | p98 key 1 R20 / R4 / C20 (verdict) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002626 | 0.007557 | 1.99e-05 | 0 | 0.002626 | 0.007557 | 1.99e-05 | 0 | PASS | PASS | 0.002766 / 0.008414 / 2.58e-05 (PASS) |
| indi_g4_hover_quiet_s2 | 1 / 3 / 0.004 / 0 | 0.002688 | 0.00946 | 2.06e-05 | 0 | 0.002688 | 0.00946 | 2.06e-05 | 0 | PASS | PASS | n/a |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002633 | 0.008293 | 2e-05 | 0 | 0.002633 | 0.008293 | 2e-05 | 0 | PASS | PASS | 0.002763 / 0.008781 / 2.58e-05 (PASS) |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005166 | 0.01691 | 8.42e-05 | 0 | 0.005166 | 0.01691 | 8.42e-05 | 0 | PASS | PASS | 0.005918 / 0.01934 / 9.14e-05 (PASS) |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005125 | 0.01664 | 8.39e-05 | 0 | 0.005125 | 0.01664 | 8.39e-05 | 0 | PASS | PASS | 0.005832 / 0.01904 / 9.08e-05 (PASS) |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.005138 | 0.01628 | 8.41e-05 | 0 | 0.005138 | 0.01627 | 8.41e-05 | 0 | PASS | PASS | 0.005864 / 0.01902 / 9.15e-05 (PASS) |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.007022 | 0.0178 | 0.000128 | 0 | 0.007022 | 0.0178 | 0.000128 | 0 | PASS | PASS | 0.01017 / 0.02793 / 0.000155 (PASS) |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.007022 | 0.01774 | 0.000128 | 0 | 0.007021 | 0.01774 | 0.000128 | 0 | PASS | PASS | 0.01005 / 0.02745 / 0.000154 (PASS) |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.007031 | 0.01837 | 0.000128 | 0 | 0.007031 | 0.01837 | 0.000128 | 0 | PASS | PASS | 0.01014 / 0.0271 / 0.000154 (PASS) |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03139 | 0.1052 | 0.000788 | 0 | 0.03151 | 0.1056 | 0.000788 | 0 | PASS | PASS | 0.03232 / 0.1488 / 0.000809 (PASS) |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.03162 | 0.1072 | 0.000789 | 0 | 0.03173 | 0.1076 | 0.000789 | 0 | PASS | PASS | 0.032 / 0.1594 / 0.000808 (PASS) |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.03162 | 0.1095 | 0.00079 | 0 | 0.0317 | 0.1098 | 0.00079 | 0 | PASS | PASS | 0.03219 / 0.1509 / 0.000809 (PASS) |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03179 | 0.1129 | 0.000794 | 0 | 0.03188 | 0.1133 | 0.000794 | 0 | PASS | PASS | 0.03249 / 0.1789 / 0.000813 (PASS) |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03167 | 0.1101 | 0.000792 | 0 | 0.03178 | 0.1104 | 0.000792 | 0 | PASS | PASS | 0.03221 / 0.1852 / 0.000807 (PASS) |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03179 | 0.1162 | 0.000792 | 0 | 0.03191 | 0.1166 | 0.000792 | 0 | PASS | PASS | 0.03199 / 0.1816 / 0.0008 (PASS) |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.03196 | 0.1304 | 0.000799 | 0 | 0.03207 | 0.1309 | 0.000799 | 0 | PASS | PASS | 0.03261 / 0.2841 / 0.000807 (PASS) |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03198 | 0.1342 | 0.000799 | 0 | 0.03207 | 0.1346 | 0.000799 | 0 | PASS | PASS | 0.03229 / 0.2915 / 0.000803 (PASS) |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.03191 | 0.1298 | 0.000798 | 0 | 0.03203 | 0.1303 | 0.000798 | 0 | PASS | PASS | 0.03187 / 0.3007 / 0.000784 (PASS) |

Worst margins (key 1): highest R20 / limit is 0.0211 (cruise_quiet_s3: 0.0316 of 1.5), highest C20 / limit is 0.132 (cruise_quiet_s3: 0.000791 of 0.006); hover worst R20 / limit 0.0034 (typical, 0.00517 of 1.5), hover worst C20 / limit 0.0107 (hover_harsh, 0.000128 of 0.012). All cells use under 14 percent of every limit. Clip 0 everywhere.

## Key agreement

Key 1 and key 2 verdicts agree on 18/18 cells; R20 agrees to 4 digits on hover, within 0.4 percent on cruise.

## G4.CHATTER

Rule: line peak > 20 x median and RMS >= 5e-4 in >= 3 consecutive 4 s windows, --indi-window entry,exit --entry-skip-s 3.0. Cruise flags the 33.3 Hz harness line (stated limit, D-OWNER-G4CHATTER); a hover flag would be a failure.

| run | key 1 flagged (after entry skip) | key 1 flagged windows (line, RMS) | key 2 flagged | key 2 worst line | G4.CHATTER key 1 | G4.CHATTER key 2 | p98 key 1 flagged |
|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | no | 25.25 Hz, ratio 64, rms 1.00e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s2 | no | 0 | no | 20.25 Hz, ratio 83, rms 1.41e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s3 | no | 0 | no | 23.25 Hz, ratio 68, rms 1.19e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s1 | no | 0 | no | 32.25 Hz, ratio 139, rms 4.72e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s2 | no | 0 | no | 32.25 Hz, ratio 140, rms 5.61e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s3 | no | 0 | no | 70.0 Hz, ratio 144, rms 4.16e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s1 | no | 0 | no | 70.0 Hz, ratio 772, rms 1.02e-04, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s2 | no | 0 | no | 70.0 Hz, ratio 775, rms 1.03e-04, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s3 | no | 0 | no | 32.25 Hz, ratio 875, rms 9.31e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_cruise_quiet_s1 | yes | 56.1-85.1 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 24433, rms 6.87e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s2 | yes | 55.4-85.4 (33.0-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 37587, rms 6.80e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s3 | yes | 55.0-85.0 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 62680, rms 6.78e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s1 | yes | 54.9-84.9 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 8988, rms 6.88e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s2 | yes | 55.2-85.2 (33.3-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 6057, rms 6.84e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s3 | yes | 56.2-85.2 (33.0-33.5 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 6467, rms 6.86e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s1 | yes | 56.1-86.1 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 5016, rms 6.91e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s2 | yes | 55.0-84.0 (33.3-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 3989, rms 6.93e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s3 | yes | 56.2-86.2 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 2071, rms 6.88e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |

## INVALID / NOT-COMPUTED

None. 18/18 cells have metrics from both keys and both chatter scripts.

## Change against p98

Hover R20 is lower: harsh 0.0070 (p98 0.0101), typical 0.0051 (p98 0.0059), quiet 0.0026-0.0027 (p98 0.0028); cruise R4 0.105-0.134 (p98 0.149-0.301), cruise R20 and C20 unchanged within 2 percent. Hover R4 and C20 move with R20. Seed spread is under 5 percent within each profile, so the harsh hover and cruise-harsh R4 shifts are a freeze effect, not seed noise; all in the favourable direction. Cruise chatter lines are the same 33.3 Hz harness line at 6.4-7.1e-4 RMS in p98 and now.
