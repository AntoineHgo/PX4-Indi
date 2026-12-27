# p16 G2/G4 INDI re-fly scores, G4 (18 cells), freeze 4d47c8d3

Source: build/p16_refly/g2g4/indi_g4_*. Raw outputs: build/p16_refly/score/r3/ (checks_, g4m_, g4m2_, chat1_, chat2_, windows.txt). Binary sha256 prefix in run.json: cdb0d9c4 on all 55 G2/G4 and STEP_RP cells (firmware 4d47c8d3b3). Scorers unedited, /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps (rebuilt with pip --target), host, no docker. Criteria: GATES.md S521 (limits of the 84a82071 re-fly). Drivers: score_scripts/ (run_r2r4.sh, run_g4.sh, gen.py). "v4" = r3f value of the same cell (freeze 84a82071, binary 688d81b6).
Verdict limits (R20 % / R4 % / C20 / clip): hover quiet 1/3/0.004/0, typical 1.5/4/0.006/0, harsh 3/6/0.012/0.001; cruise R20 and C20 = hover x1.5, cruise R4 reported not judged.

Counts: G4.PROFILES 18/18 key 1 PASS, 18/18 key 2 PASS (v4 18/18 both). G4.CHATTER 18/18 on both keys: hover 9/9 unflagged; cruise 9/9 flagged at the 33.3 Hz harness line and PASS with stated limit (D-OWNER-G4CHATTER), same as v4. Hover flagged cells: 0. Clip fraction 0 in all 18.
INVALID / NOT-COMPUTED: none in G4.

## G4.PROFILES

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | v4 key 1 R20 / R4 / C20 (verdict) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002717 | 0.008674 | 2.08e-05 | 0 | 0.002717 | 0.008674 | 2.08e-05 | 0 | PASS | PASS | 0.002645 / 0.008184 / 2.03e-05 (PASS) |
| indi_g4_hover_quiet_s2 | 1 / 3 / 0.004 / 0 | 0.002717 | 0.009282 | 2.08e-05 | 0 | 0.002717 | 0.009282 | 2.08e-05 | 0 | PASS | PASS | 0.002661 / 0.008218 / 2.01e-05 (PASS) |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002674 | 0.007753 | 2.02e-05 | 0 | 0.002674 | 0.007753 | 2.02e-05 | 0 | PASS | PASS | 0.002655 / 0.008 / 2.02e-05 (PASS) |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005116 | 0.01608 | 8.36e-05 | 0 | 0.005116 | 0.01608 | 8.36e-05 | 0 | PASS | PASS | 0.005144 / 0.01648 / 8.42e-05 (PASS) |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005134 | 0.0164 | 8.39e-05 | 0 | 0.005135 | 0.0164 | 8.39e-05 | 0 | PASS | PASS | 0.005126 / 0.0168 / 8.4e-05 (PASS) |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.00515 | 0.0166 | 8.38e-05 | 0 | 0.00515 | 0.0166 | 8.38e-05 | 0 | PASS | PASS | 0.005149 / 0.01649 / 8.38e-05 (PASS) |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.006978 | 0.01752 | 0.000127 | 0 | 0.006978 | 0.01752 | 0.000127 | 0 | PASS | PASS | 0.007028 / 0.01842 / 0.000128 (PASS) |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.006952 | 0.0178 | 0.000127 | 0 | 0.006952 | 0.0178 | 0.000127 | 0 | PASS | PASS | 0.007016 / 0.01807 / 0.000127 (PASS) |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.006971 | 0.01723 | 0.000127 | 0 | 0.006971 | 0.01723 | 0.000127 | 0 | PASS | PASS | 0.006988 / 0.01776 / 0.000127 (PASS) |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03166 | 0.1054 | 0.000789 | 0 | 0.03177 | 0.1058 | 0.000789 | 0 | PASS | PASS | 0.03154 / 0.1112 / 0.000788 (PASS) |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.03162 | 0.1062 | 0.000788 | 0 | 0.03173 | 0.1066 | 0.000788 | 0 | PASS | PASS | 0.03147 / 0.1125 / 0.000788 (PASS) |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.0317 | 0.1061 | 0.00079 | 0 | 0.03181 | 0.1065 | 0.00079 | 0 | PASS | PASS | 0.03158 / 0.1065 / 0.000788 (PASS) |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03184 | 0.114 | 0.000795 | 0 | 0.03194 | 0.1144 | 0.000795 | 0 | PASS | PASS | 0.03175 / 0.1111 / 0.000793 (PASS) |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03167 | 0.109 | 0.000792 | 0 | 0.03179 | 0.1095 | 0.000792 | 0 | PASS | PASS | 0.03174 / 0.1105 / 0.000792 (PASS) |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03184 | 0.1143 | 0.000794 | 0 | 0.03194 | 0.1146 | 0.000794 | 0 | PASS | PASS | 0.03161 / 0.1102 / 0.000792 (PASS) |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.03212 | 0.1277 | 0.0008 | 0 | 0.03223 | 0.1282 | 0.0008 | 0 | PASS | PASS | 0.03198 / 0.1289 / 0.000798 (PASS) |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03209 | 0.1288 | 0.0008 | 0 | 0.03219 | 0.1292 | 0.0008 | 0 | PASS | PASS | 0.03211 / 0.1329 / 0.000801 (PASS) |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.0319 | 0.1279 | 0.000796 | 0 | 0.03201 | 0.1284 | 0.000796 | 0 | PASS | PASS | 0.03196 / 0.1282 / 0.000798 (PASS) |

## G4.CHATTER

| run | key 1 flagged (after entry skip) | key 1 flagged windows (line, RMS) | key 2 flagged | key 2 worst line | G4.CHATTER key 1 | G4.CHATTER key 2 | v4 key 1 flagged |
|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | no | 21.0 Hz, ratio 79, rms 1.19e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s2 | no | 0 | no | 22.75 Hz, ratio 81, rms 1.18e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s3 | no | 0 | no | 23.0 Hz, ratio 80, rms 1.21e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s1 | no | 0 | no | 70.0 Hz, ratio 124, rms 4.09e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s2 | no | 0 | no | 32.0 Hz, ratio 133, rms 4.16e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s3 | no | 0 | no | 32.5 Hz, ratio 159, rms 4.77e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s1 | no | 0 | no | 70.0 Hz, ratio 845, rms 1.02e-04, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s2 | no | 0 | no | 70.0 Hz, ratio 826, rms 9.72e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s3 | no | 0 | no | 70.0 Hz, ratio 866, rms 9.90e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_cruise_quiet_s1 | yes | 55.6-85.6 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 48510, rms 6.82e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s2 | yes | 55.9-84.9 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 25194, rms 6.76e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s3 | yes | 55.9-85.9 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 51504, rms 6.85e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s1 | yes | 55.9-85.9 (33.3-33.3 Hz, 6.7e-04) | yes | 33.25 Hz, ratio 7549, rms 6.83e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s2 | yes | 56.5-85.5 (33.0-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 11037, rms 6.79e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s3 | yes | 55.9-85.9 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 1252, rms 6.87e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s1 | yes | 55.8-85.8 (33.3-33.5 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 4180, rms 6.78e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s2 | yes | 56.0-86.0 (32.8-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 4797, rms 6.96e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s3 | yes | 55.7-85.7 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 4443, rms 6.81e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
