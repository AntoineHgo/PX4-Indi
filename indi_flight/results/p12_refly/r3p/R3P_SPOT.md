# R3P part 3: spot re-fly scores on freeze 84a82071 (binary 688d81b6) vs 95a59131

9 cells, all flown rc 0 (status.txt), raw in build/r3p_688d/, score outputs in build/r3p_688d/score/. /usr/bin/python3 on the host, PYTHONPATH=/tmp/indi_pr_pydeps_s482, scorers unedited. G4 and N2 scorers need scipy and ran in the px4-indi-sim image via indi_project/docker/run.sh (scripts build/r3p_688d/score/g4.sh, n2.sh, same commands as run_g4.sh and score_r6.sh with the data path changed). Old = results/p12_refly/{g2g4,g5,r6} on 95a59131; spread = min-max over that row's seeds of the same cell type.
Caution: status.txt UTCs show the 9 flights overlapped in time (04:00-04:05), i.e. they ran concurrently; the hole and validity findings on the G2.RATE cell are possibly load artefacts (not verified).

| row | cell | scorer command (cwd repo root, R=build/r3p_688d) | new | old (spread) | in spread | row limit | verdict |
|---|---|---|---|---|---|---|---|
| G2.RATE | indi_g2rate_roll_400hz_s1 k1 | bench/g2_rate_cell.py $R/<cell> --axis roll --rate-hz 400 | INVALID (flags: allocator_valid false 28/2860, motor_rpm_stale_mask, gap 32.5 ms, 1 line dropped); PM 48.83, GM 7.70, DM 39.3 ms | PM 51.09-51.11 (roll_400 s1,s2), GM 8.12-8.15, DM 40.7-40.8 | no (PM -2.3, GM -0.4, DM -1.5 ms) | PM>=45, GM>=6, DM>=2.5 ms, valid required | FAIL on validity (values themselves above limits) |
| G2.RATE | same, k2 | bench/g2_rate_key2_cli.py (same args) | valid, PM 48.51, GM 7.74, DM 39.2 | PM 51.10-51.12, GM 8.12-8.15, DM 40.8 | no | same | PASS |
| G2.RATE | same, hole report | bench/hole_report.py $R/<cell>/z.ulg | FAIL: sim 1090 holes 4.39 % (max 35 ms), controller 126 holes 2.15 % (max 534 ms) | PASS (roll_400hz_s1; 5 other cells had one controller hole 280-704 ms) | no | hole report PASS | FAIL |
| G2.ACCEL | indi_g2accel_z_amp1.0_s1 | bench/g2_accel_cell.py $R/<cell>/z.ulg --axis z --Tp 10 --dist-csv $R/<cell>/disturbance.csv --mass 0.61 | valid, PM 59.62, GM min(classic 16.20, plateau 14.69) = 14.69, DM 242.7 ms | z amp1.0 s1-s3: PM 60.23-61.46, GM 16.07-16.09, DM 247.3-255.5 | no (all three slightly below; GM plateau -1.4 dB; p98 had 14.58-16.21 GM, 58.4-60.1 PM) | PM>=45, GM>=6, DM>=2.5, valid | PASS |
| G2.STEP_YAW | indi_g2step_yaw_s1 k1 | bench/g2_step_metrics.py --sp-source trajectory_setpoint | OS 1.23 %, settle 912.5 ms, pass True | s1-s3 OS 0.07-0.14 %, settle 1021-1029 ms | no (OS higher, settle shorter) | OS<=5 %, settle<=1350 ms | PASS |
| G2.STEP_YAW | same, k2 | bench/t127_step_metrics_key.py --sp-source trajectory_setpoint | est_g2 OS 1.23 %, settle 912.5 ms; gt_g2 OS 0.00, settle 1008.8 | est_g2 same as k1; gt_g2 settle 1283-1511 | no (est and gt settle both shorter) | same | PASS |
| G4 | indi_g4_hover_harsh_s1 k1 | docker, g4.sh: checks.py; g4_metrics.py --t0 TE+3.3 --t1 +60; chatter skip key1 | R20 0.00699 % (R4 0.0181 %, C20 0.000127, clip 0), chatter none (0/62 windows) | harsh s1-s3: R20 0.007022-0.007031 %, R4 0.0178-0.01837, C20 0.000128, clip 0 | R4 yes; R20 marginal no (-0.4 %, lower); C20 0.000127 vs 0.000128 marginal no | R20<=3 %, R4<=6 %, C20<=0.012, clip<=0.001; chatter unflagged | PASS |
| G4 | same, k2 | g4_metrics_key2.py, g4_chatter_skip_key2.py | R20 0.00699, R4 0.0181, C20 0.000127; worst line 70.0 Hz ratio 915 rms 1.01e-4 | key2 R20 0.007021-0.007031, worst line ratio 772-875 rms 0.93-1.03e-4 | same as k1; ratio slightly above old range | same | PASS |
| G5 R1 (G5.5 vel step) | vstep_indi_s1 k1 | results/p6_g5_5_s311/score_g55.py $R/vstep_indi_s1 --nav 23 | rms3 0.119, end 0.071, dz 0.118 | s1-s3: rms3 0.114-0.135, end 0.079-0.087, dz 0.113-0.121 | rms3 yes, dz yes, end no (0.071 below range, better) | rms3<=0.2, end<=0.1, dz<=0.3 | PASS |
| G5 R1 | same, k2 | same scorer, k2 lines | rms 0.1188, end 0.0628, dz 0.1171 | rms 0.114-0.135, end 0.069-0.080, dz 0.109-0.119 | rms yes, dz yes, end no (0.0628 below range) | same | PASS |
| G5 R6 | n2_F_s1 | docker, bench/n2_refused_check.py <ulg> --t-req 58.12 | PASS (a-e all True), thrust step 0.0389 %, tilt 0.176 deg | s1-s3 thrust 0.0035-0.0996 %, tilt 0.217-0.364 deg | thrust yes; tilt no (0.176 below range) | thrust<=20 %, tilt<=5 deg, 0 module motor samples | PASS |
| G5 R6 N2 L | n2_L_s1 | same, --t-req 58.54 | PASS, thrust 0.0115 %, tilt 3.677 deg | s1-s3 thrust 0.042-0.088 %, tilt 0.15-0.32 deg (n2_L_s1 0.150) | no (tilt 3.68 vs 0.32 max old, 12x; still <= 5) | same | PASS |
| G5 R6 N2 L | n2_L_s2 | --t-req 58.29 | PASS, thrust 0.0019 %, tilt 0.371 deg | as above | tilt marginally above (0.371 vs 0.32) | same | PASS |
| G5 R6 N2 L | n2_L_s3 | --t-req 58.02 | PASS, thrust 0.0301 %, tilt 0.175 deg | as above | yes | same | PASS |

## N2 L full row (s1-s3)
3/3 PASS, all five checks True in each. N2 has one scorer (no second key exists in score_r6.sh; N2_RULEB_KEY2.md is a review of the rule-B change, not a second scoring key), so "both keys" is one key. Worst thrust step 0.030 % (<= 20), worst tilt change 3.677 deg (n2_L_s1; <= 5, 74 % of limit; old L seeds 0.15-0.32 deg). ESC error count still rises on L (esc[0] only: 9247 / 9936 / 9921 increments from about 52 s; scan via bench/esc_errcount_scan.py), the case the Q67 fix touches; the check does not use that signal.

## Notes
- vstep PID oddity A-82: not relevant, the cell ran INDI (drive.py ... indi) and scored as INDI; no PID leg in the score.
- Nothing unscored. Every cell has a value. n2_L_s1 tilt 3.68 deg is an outlier that should be looked at (single cell, tilt check e still passes), cause not investigated.
- G2.RATE roll_400 s1 on 688d81b6 is the one finding that blocks "unchanged": k1 INVALID plus hole FAIL on 2 classes; k2 and margins pass. Needs a sequential re-fly of that cell to separate load from firmware (not done: no flying here).
