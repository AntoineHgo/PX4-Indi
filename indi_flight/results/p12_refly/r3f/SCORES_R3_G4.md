# r3f G2/G4 INDI re-fly scores (18 cells) on binary 688d81b6

Scoring: the S493 score.sh loop (indi_flight/results/p12_refly/g2g4/score_scripts/run_g4.sh) run on the host with /usr/bin/python3 and PYTHONPATH=/tmp/f1_pydeps instead of docker, data path build/r3f_688d/g2g4/ instead of build/p12_g2g4/. Scorers in indi_flight/bench/ and checks.py (results/p6_g4_pretest_s319) unedited. Raw outputs: build/r3f_688d/score/r3/ (checks_, g4m_, g4m2_, chat1_, chat2_, windows.txt). Table built by gen.py (same dir).
Binary sha: all 18 G4 run.json carry 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74. Flight status 18/18 rc 0.
Verdict limits as S493 (R20 % / R4 % / C20 / clip): hover quiet 1/3/0.004/0, typical 1.5/4/0.006/0, harsh 3/6/0.012/0.001; cruise R20 and C20 = hover x1.5, cruise R4 reported not judged. Last column = S493 (95a59131) key 1 values (indi_flight/results/p12_refly/g2g4/SCORES_R3_G4.md), not p98.

Counts: G4.PROFILES 18/18 key 1 PASS, 18/18 key 2 PASS. G4.CHATTER 18/18 PASS on both keys: hover 9/9 unflagged on both keys; cruise 9/9 flagged at the 33.3 Hz harness line and PASS with stated limit (D-OWNER-G4CHATTER, same as S493). Hover flagged cells: 0. Clip fraction 0 in all 18.
INVALID / NOT-COMPUTED: none in G4.

## G4.PROFILES

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | S493 key 1 R20 / R4 / C20 (verdict) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002645 | 0.008184 | 2.03e-05 | 0 | 0.002645 | 0.008184 | 2.03e-05 | 0 | PASS | PASS | 0.002626 / 0.007557 / 1.99e-05 (PASS) |
| indi_g4_hover_quiet_s2 | 1 / 3 / 0.004 / 0 | 0.002661 | 0.008218 | 2.01e-05 | 0 | 0.002661 | 0.008219 | 2.01e-05 | 0 | PASS | PASS | 0.002688 / 0.00946 / 2.06e-05 (PASS) |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002655 | 0.008 | 2.02e-05 | 0 | 0.002655 | 0.008 | 2.02e-05 | 0 | PASS | PASS | 0.002633 / 0.008293 / 2e-05 (PASS) |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005144 | 0.01648 | 8.42e-05 | 0 | 0.005144 | 0.01647 | 8.42e-05 | 0 | PASS | PASS | 0.005166 / 0.01691 / 8.42e-05 (PASS) |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005126 | 0.0168 | 8.4e-05 | 0 | 0.005126 | 0.0168 | 8.4e-05 | 0 | PASS | PASS | 0.005125 / 0.01664 / 8.39e-05 (PASS) |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.005149 | 0.01649 | 8.38e-05 | 0 | 0.005149 | 0.01649 | 8.38e-05 | 0 | PASS | PASS | 0.005138 / 0.01628 / 8.41e-05 (PASS) |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.007028 | 0.01842 | 0.000128 | 0 | 0.007028 | 0.01843 | 0.000128 | 0 | PASS | PASS | 0.007022 / 0.0178 / 0.000128 (PASS) |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.007016 | 0.01807 | 0.000127 | 0 | 0.007016 | 0.01807 | 0.000127 | 0 | PASS | PASS | 0.007022 / 0.01774 / 0.000128 (PASS) |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.006988 | 0.01776 | 0.000127 | 0 | 0.006988 | 0.01776 | 0.000127 | 0 | PASS | PASS | 0.007031 / 0.01837 / 0.000128 (PASS) |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03154 | 0.1112 | 0.000788 | 0 | 0.03165 | 0.1116 | 0.000788 | 0 | PASS | PASS | 0.03139 / 0.1052 / 0.000788 (PASS) |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.03147 | 0.1125 | 0.000788 | 0 | 0.03158 | 0.1129 | 0.000788 | 0 | PASS | PASS | 0.03162 / 0.1072 / 0.000789 (PASS) |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.03158 | 0.1065 | 0.000788 | 0 | 0.03168 | 0.1069 | 0.000788 | 0 | PASS | PASS | 0.03162 / 0.1095 / 0.00079 (PASS) |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03175 | 0.1111 | 0.000793 | 0 | 0.03187 | 0.1115 | 0.000793 | 0 | PASS | PASS | 0.03179 / 0.1129 / 0.000794 (PASS) |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03174 | 0.1105 | 0.000792 | 0 | 0.03185 | 0.1109 | 0.000792 | 0 | PASS | PASS | 0.03167 / 0.1101 / 0.000792 (PASS) |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03161 | 0.1102 | 0.000792 | 0 | 0.03172 | 0.1106 | 0.000792 | 0 | PASS | PASS | 0.03179 / 0.1162 / 0.000792 (PASS) |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.03198 | 0.1289 | 0.000798 | 0 | 0.0321 | 0.1294 | 0.000798 | 0 | PASS | PASS | 0.03196 / 0.1304 / 0.000799 (PASS) |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03211 | 0.1329 | 0.000801 | 0 | 0.03219 | 0.1332 | 0.000801 | 0 | PASS | PASS | 0.03198 / 0.1342 / 0.000799 (PASS) |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.03196 | 0.1282 | 0.000798 | 0 | 0.03208 | 0.1286 | 0.000798 | 0 | PASS | PASS | 0.03191 / 0.1298 / 0.000798 (PASS) |

## G4.CHATTER

| run | key 1 flagged (after entry skip) | key 1 flagged windows (line, RMS) | key 2 flagged | key 2 worst line | G4.CHATTER key 1 | G4.CHATTER key 2 | S493 key 1 flagged |
|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | no | 20.25 Hz, ratio 66, rms 1.57e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s2 | no | 0 | no | 22.25 Hz, ratio 69, rms 1.39e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s3 | no | 0 | no | 22.5 Hz, ratio 76, rms 1.18e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s1 | no | 0 | no | 32.25 Hz, ratio 141, rms 5.35e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s2 | no | 0 | no | 32.25 Hz, ratio 135, rms 5.19e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s3 | no | 0 | no | 32.0 Hz, ratio 142, rms 4.30e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s1 | no | 0 | no | 70.25 Hz, ratio 745, rms 1.00e-04, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s2 | no | 0 | no | 70.0 Hz, ratio 730, rms 9.63e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s3 | no | 0 | no | 70.0 Hz, ratio 915, rms 9.90e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_cruise_quiet_s1 | yes | 56.2-85.2 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 1345, rms 6.81e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s2 | yes | 55.4-85.4 (33.3-33.3 Hz, 6.7e-04) | yes | 33.25 Hz, ratio 669, rms 6.73e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s3 | yes | 55.6-85.6 (32.8-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 46800, rms 6.87e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s1 | yes | 55.5-85.5 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 7142, rms 6.78e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s2 | yes | 55.1-85.1 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 9374, rms 6.76e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s3 | yes | 55.3-85.3 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 10110, rms 6.89e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s1 | yes | 55.4-85.4 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 736, rms 6.78e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s2 | yes | 55.0-85.0 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 4833, rms 6.89e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s3 | yes | 56.1-85.1 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 4878, rms 6.94e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
