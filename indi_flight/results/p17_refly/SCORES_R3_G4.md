# p17 G2/G4 INDI re-fly scores, G4 (18 cells), firmware ac424d5c20

Source: build/p17_refly/g2g4/indi_g4_*. Raw outputs: build/p17_refly/score/r3/ (checks_, g4m_, g4m2_, chat1_, chat2_, windows.txt). Firmware pr/indi-control ac424d5c20; binary sha256 prefix 47b8d27a in all run.json of g2g4 (47), g5 (33), r6 (39); the commit string is recorded only in the three g57 run.json. /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps, host, no docker. Scorers unedited. Criteria: GATES.md S527. "v5" = same cell in ../p16_refly (binary cdb0d9c4).
Verdict limits (R20 % / R4 % / C20 / clip): hover quiet 1/3/0.004/0, typical 1.5/4/0.006/0, harsh 3/6/0.012/0.001; cruise R20 and C20 = hover x1.5, cruise R4 reported not judged.

Counts: G4.PROFILES 18/18 key 1 PASS, 18/18 key 2 PASS (v5 18/18 both). G4.CHATTER 18/18 on both keys: hover 9/9 unflagged; cruise 9/9 flagged at the 33.0-33.3 Hz harness line and PASS with stated limit (D-OWNER-G4CHATTER). Clip fraction 0 in all 18.
INVALID / NOT-COMPUTED / FAIL: none.
Worst key-1 values: hover R20 0.0027 / 0.0051 / 0.0070 % (quiet/typical/harsh, limits 1/1.5/3), C20 0.000021 / 0.000084 / 0.000127 (0.004/0.006/0.012); cruise R20 max 0.0318 % (harsh; strictest limit 1.5), C20 max 0.000786 (strictest limit 0.006).
Against v5: hover R20 0.0027 / 0.0052 / 0.0070; cruise R20 max 0.0321, C20 max 0.0008.

## G4.PROFILES

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | v5 key 1 R20 / R4 / C20 (verdict) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002675 | 0.008247 | 2.03e-05 | 0 | 0.002675 | 0.008248 | 2.03e-05 | 0 | PASS | PASS | 0.002717 / 0.008674 / 2.08e-05 (PASS) |
| indi_g4_hover_quiet_s2 | 1 / 3 / 0.004 / 0 | 0.002663 | 0.007559 | 1.98e-05 | 0 | 0.002664 | 0.007559 | 1.98e-05 | 0 | PASS | PASS | 0.002717 / 0.009282 / 2.08e-05 (PASS) |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002707 | 0.00848 | 2.06e-05 | 0 | 0.002707 | 0.00848 | 2.06e-05 | 0 | PASS | PASS | 0.002674 / 0.007753 / 2.02e-05 (PASS) |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005104 | 0.01664 | 8.37e-05 | 0 | 0.005104 | 0.01664 | 8.37e-05 | 0 | PASS | PASS | 0.005116 / 0.01608 / 8.36e-05 (PASS) |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005117 | 0.01674 | 8.36e-05 | 0 | 0.005117 | 0.01674 | 8.36e-05 | 0 | PASS | PASS | 0.005134 / 0.0164 / 8.39e-05 (PASS) |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.005119 | 0.01613 | 8.36e-05 | 0 | 0.005119 | 0.01613 | 8.36e-05 | 0 | PASS | PASS | 0.00515 / 0.0166 / 8.38e-05 (PASS) |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.006973 | 0.01758 | 0.000127 | 0 | 0.006973 | 0.01758 | 0.000127 | 0 | PASS | PASS | 0.006978 / 0.01752 / 0.000127 (PASS) |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.006963 | 0.01713 | 0.000127 | 0 | 0.006964 | 0.01713 | 0.000127 | 0 | PASS | PASS | 0.006952 / 0.0178 / 0.000127 (PASS) |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.00699 | 0.01723 | 0.000127 | 0 | 0.006991 | 0.01723 | 0.000127 | 0 | PASS | PASS | 0.006971 / 0.01723 / 0.000127 (PASS) |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03134 | 0.0544 | 0.000776 | 0 | 0.03145 | 0.05459 | 0.000776 | 0 | PASS | PASS | 0.03166 / 0.1054 / 0.000789 (PASS) |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.03132 | 0.05413 | 0.000775 | 0 | 0.03143 | 0.05433 | 0.000775 | 0 | PASS | PASS | 0.03162 / 0.1062 / 0.000788 (PASS) |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.03124 | 0.05458 | 0.000776 | 0 | 0.03135 | 0.05478 | 0.000776 | 0 | PASS | PASS | 0.0317 / 0.1061 / 0.00079 (PASS) |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03151 | 0.0618 | 0.00078 | 0 | 0.03162 | 0.06202 | 0.00078 | 0 | PASS | PASS | 0.03184 / 0.114 / 0.000795 (PASS) |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03145 | 0.06093 | 0.000779 | 0 | 0.03156 | 0.06114 | 0.000779 | 0 | PASS | PASS | 0.03167 / 0.109 / 0.000792 (PASS) |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03137 | 0.06142 | 0.000781 | 0 | 0.03148 | 0.06164 | 0.000781 | 0 | PASS | PASS | 0.03184 / 0.1143 / 0.000794 (PASS) |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.03177 | 0.08993 | 0.000786 | 0 | 0.03189 | 0.09027 | 0.000786 | 0 | PASS | PASS | 0.03212 / 0.1277 / 0.0008 (PASS) |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03175 | 0.08835 | 0.000783 | 0 | 0.03187 | 0.08868 | 0.000783 | 0 | PASS | PASS | 0.03209 / 0.1288 / 0.0008 (PASS) |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.03174 | 0.0927 | 0.000786 | 0 | 0.03185 | 0.09301 | 0.000786 | 0 | PASS | PASS | 0.0319 / 0.1279 / 0.000796 (PASS) |

## G4.CHATTER

| run | key 1 flagged (after entry skip) | key 1 flagged windows (line, RMS) | key 2 flagged | key 2 worst line | G4.CHATTER key 1 | G4.CHATTER key 2 | v5 key 1 flagged |
|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | no | 20.0 Hz, ratio 93, rms 1.53e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s2 | no | 0 | no | 23.0 Hz, ratio 73, rms 1.22e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s3 | no | 0 | no | 22.25 Hz, ratio 81, rms 1.34e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s1 | no | 0 | no | 32.25 Hz, ratio 137, rms 5.61e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s2 | no | 0 | no | 70.0 Hz, ratio 119, rms 3.81e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s3 | no | 0 | no | 70.0 Hz, ratio 147, rms 3.83e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s1 | no | 0 | no | 70.0 Hz, ratio 648, rms 9.56e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s2 | no | 0 | no | 32.0 Hz, ratio 759, rms 9.26e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s3 | no | 0 | no | 70.0 Hz, ratio 852, rms 9.87e-05, motors - | PASS (no flag) | PASS (no flag) | no |
| indi_g4_cruise_quiet_s1 | yes | 56.8-86.8 (33.0-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 50357, rms 6.81e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s2 | yes | 55.5-85.5 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 55066, rms 6.81e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s3 | yes | 55.8-85.8 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 62223, rms 6.86e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s1 | yes | 55.8-85.8 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 11571, rms 6.84e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s2 | yes | 55.9-85.9 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 12608, rms 6.82e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s3 | yes | 55.8-85.8 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 1254, rms 6.75e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s1 | yes | 55.6-85.6 (33.3-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 4088, rms 6.93e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s2 | yes | 56.5-85.5 (33.0-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 4085, rms 6.97e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s3 | yes | 55.9-85.9 (33.0-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 5301, rms 6.77e-04, motors m0,m1,m2,m3 | PASS with stated limit | PASS with stated limit | yes |
