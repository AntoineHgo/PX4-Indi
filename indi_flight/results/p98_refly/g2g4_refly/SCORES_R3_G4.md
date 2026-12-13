# P9.8.R3 G4 INDI re-fly scores (18 cells, 17 scored, 1 INVALID)

Counts: G4.PROFILES 17/17 key 1 PASS, 17/17 key 2 PASS, key agreement 17/17. G4.CHATTER 17/17 PASS (key 1), 17/17 PASS (key 2), 17/17 PASS on both keys. Hover flagged cells: 0.
Scoring: the p85 score.sh loop was re-run unedited in docker with D=build/p98_g2g4/<cell> (`indi_flight/results/p98_refly/run_wt_f5.sh -n r3g4 -t 3000 -- bash build/p98_g2g4/r3_work/run_r3.sh <17 valid cells>`), scorers from indi_flight/bench/ unedited, checks.py from results/p6_g4_pretest_s319. Verdicts from the limits in the p85 table (hover quiet 1/3/0.004/0, typical 1.5/4/0.006/0, harsh 3/6/0.012/0.001; cruise R20 and C20 x1.5; cruise R4 reported). Raw per-cell outputs: `indi_flight/results/p98_refly/g2g4_refly/r3/<cell>.*`.

## G4.PROFILES (limits unchanged)

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | p85 key 1 R20 | p85 key 1 C20 | p85 key 1 verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002766 | 0.008414 | 2.58e-05 | 0 | 0.002765 | 0.008414 | 2.58e-05 | 0 | PASS | PASS | 0.002719 | 2.525e-05 | PASS |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002763 | 0.008781 | 2.58e-05 | 0 | 0.002763 | 0.008781 | 2.58e-05 | 0 | PASS | PASS | 0.002735 | 2.492e-05 | PASS |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005918 | 0.01934 | 9.14e-05 | 0 | 0.005918 | 0.01934 | 9.14e-05 | 0 | PASS | PASS | 0.005858 | 9.083e-05 | PASS |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005832 | 0.01904 | 9.08e-05 | 0 | 0.005832 | 0.01904 | 9.08e-05 | 0 | PASS | PASS | 0.005894 | 9.129e-05 | PASS |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.005864 | 0.01902 | 9.15e-05 | 0 | 0.005864 | 0.01902 | 9.15e-05 | 0 | PASS | PASS | 0.005893 | 9.195e-05 | PASS |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.01017 | 0.02793 | 0.000155 | 0 | 0.01017 | 0.02793 | 0.000155 | 0 | PASS | PASS | 0.0101 | 1.542e-04 | PASS |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.01005 | 0.02745 | 0.000154 | 0 | 0.01005 | 0.02745 | 0.000154 | 0 | PASS | PASS | 0.01005 | 1.540e-04 | PASS |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.01014 | 0.0271 | 0.000154 | 0 | 0.01014 | 0.0271 | 0.000154 | 0 | PASS | PASS | 0.01007 | 1.540e-04 | PASS |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03232 | 0.1488 | 0.000809 | 0 | 0.03243 | 0.1493 | 0.000809 | 0 | PASS | PASS | 0.03201 | 8.019e-04 | PASS |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.032 | 0.1594 | 0.000808 | 0 | 0.03209 | 0.1598 | 0.000808 | 0 | PASS | PASS | 0.03217 | 8.063e-04 | PASS |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.03219 | 0.1509 | 0.000809 | 0 | 0.0323 | 0.1515 | 0.000809 | 0 | PASS | PASS | 0.03207 | 8.048e-04 | PASS |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03249 | 0.1789 | 0.000813 | 0 | 0.03261 | 0.1796 | 0.000813 | 0 | PASS | PASS | 0.03187 | 7.942e-04 | PASS |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03221 | 0.1852 | 0.000807 | 0 | 0.0323 | 0.1858 | 0.000807 | 0 | PASS | PASS | 0.03214 | 8.046e-04 | PASS |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03199 | 0.1816 | 0.0008 | 0 | 0.0321 | 0.1822 | 0.0008 | 0 | PASS | PASS | 0.03175 | 7.946e-04 | PASS |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.03261 | 0.2841 | 0.000807 | 0 | 0.03273 | 0.2851 | 0.000807 | 0 | PASS | PASS | 0.0317 | 7.803e-04 | PASS |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03229 | 0.2915 | 0.000803 | 0 | 0.03241 | 0.2926 | 0.000803 | 0 | PASS | PASS | 0.03174 | 7.782e-04 | PASS |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.03187 | 0.3007 | 0.000784 | 0 | 0.03198 | 0.3018 | 0.000784 | 0 | PASS | PASS | 0.032 | 7.882e-04 | PASS |

## Key agreement

Key 1 and key 2 verdicts agree on 17/17 scored cells.

## G4.CHATTER

| run | key 1 flagged (after entry skip) | key 1 flagged windows / worst line | key 2 flagged | key 2 worst line | limit | G4.CHATTER key 1 | G4.CHATTER key 2 | p85 key 1 flagged |
|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | no | 22.25 Hz, ratio 63, rms 1.19e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_quiet_s3 | no | 0 | no | 20.25 Hz, ratio 74, rms 1.88e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s1 | no | 0 | no | 70.00 Hz, ratio 151, rms 4.25e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s2 | no | 0 | no | 70.00 Hz, ratio 140, rms 3.79e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_typical_s3 | no | 0 | no | 70.00 Hz, ratio 120, rms 3.62e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s1 | no | 0 | no | 70.00 Hz, ratio 771, rms 9.72e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s2 | no | 0 | no | 70.00 Hz, ratio 803, rms 9.95e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_hover_harsh_s3 | no | 0 | no | 69.75 Hz, ratio 776, rms 1.02e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS (no flag) | PASS (no flag) | no |
| indi_g4_cruise_quiet_s1 | yes | 53.5-83.5 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 2271, rms 7.02e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s2 | yes | 53.5-83.5 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 566, rms 6.72e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_quiet_s3 | yes | 54.3-84.3 (33.3-33.5 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 3080, rms 6.87e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s1 | yes | 54.8-83.8 (33.3-33.3 Hz, 7.0e-04) | yes | 33.25 Hz, ratio 2778, rms 7.12e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s2 | yes | 53.4-83.4 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 571, rms 6.71e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_typical_s3 | yes | 54.3-84.3 (33.3-33.3 Hz, 7.1e-04) | yes | 33.25 Hz, ratio 2167, rms 6.75e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s1 | yes | 54.1-84.1 (33.3-33.3 Hz, 6.9e-04) | yes | 33.25 Hz, ratio 487, rms 6.73e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s2 | yes | 53.5-83.5 (33.3-33.3 Hz, 6.7e-04) | yes | 33.25 Hz, ratio 436, rms 6.36e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |
| indi_g4_cruise_harsh_s3 | yes | 53.3-83.3 (33.3-33.3 Hz, 6.8e-04) | yes | 33.25 Hz, ratio 398, rms 6.90e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit | PASS with stated limit | yes |

## INVALID / NOT-COMPUTED

- indi_g4_hover_quiet_s2: INVALID, RunError wall timeout (300s) in phase hold, sim t=104.12 (real FAILED line, .out line 9). Not scored; no metrics or verdict.
- None else. All 17 other cells have only the benign COM_RC_OVERRIDE "PARAM SKIPPED" line matching grep FAILED (not a run failure), and flight.ulg present.
