# G2 text for report v3 (07_validation.tex, sec:val_g2 and G2 rows of tab:val_summary)

Freeze for all INDI numbers: ba446c3a (SITL binary 3d97667b) unless named. Labels kept: sec:val_g2, sec:val_summary, tab:val_summary (no new, none deleted; C_traceability and ch 08 still resolve).

## Changes per number (source)
- G2.RATE 15/15, worst PM 45.26/45.28 (roll_400hz_s2), roll/pitch PM 45.26-46.10, GM 9.13-10.86, DM 23.9-29.9; yaw PM 49.80-52.09, GM 10.71-11.62, DM 25.1-32.1: results/p98_refly/g2g4_refly/SCORES_R4_G2RATE.md plus quiet re-flies in REFLY_HOLES_S472.md (roll_800 s1 45.59/45.60, pitch_800 s2 45.68/45.69, roll_400 s1 45.84/45.86; loaded roll_400 s1 44.87/44.89). Owner Q63 q1 A.
- G1 limit statement (host load 0.4-1 deg): GATES.md "G2/G4 re-fly on freeze ba446c3a".
- G2.ACCEL xy 7/7 PM 45.52-48.40, GM 7.72-8.19, DM 321.3-369.1; z 4/4 PM 58.44-61.73, GM 14.58-16.21, DM 232.9-251.9: SCORES_R2_G2ACCEL.md (6 xy and 4 z cells) + x_amp2.0_s1 re-fly in REFLY_HOLES_S472.md (48.40/8.19/369.1). xcheck explanation: EXPLAIN_R2_XCHECK.md via SCORES_R2 verdict reading; A-78, A-79.
- G2.ATT: ROWS_8BD32CE9.md lists "G2.ATT / G2.ACCEL xy" as one row measured on the same 7 cells, re-flown on ba446c3a. Reported as shared cells, PASSED.
- PID rate (tuned, MC_INDI_EN 0, 8bd32ce9 era, binary 7dd93a74): results/p85_g2_pid/SCORES.md, roll PM 49.54-50.64, pitch 51.65-52.83, GM 7.15-7.90, DM 19.9-23.3. PID accel xy 46.56-50.60 PM, GM 15.92-16.13, DM 435.8-467.6 (same file). Reference only.
- STEP_YAW 3/3: OS 0.03-0.08 %, settle 1038.75-1051.25 ms (k1; SCORES_R4).
- STEP_RP: R5 re-fly 0/6 jerk 4 (+2 jerk 8 reported only), OS 14.1-25.3 %, j8 41.6/55.4 %: results/p98_refly/step_rp_r5/SCORES.md. Verdict NOT PASSED from P9.1 on 8bd32ce9. Raw step 15.8-17.0 %, never settles (GATES amendment, P8.5). Text says definition chosen after results known.
- Summary table: rows G2 rate, G2 att, G2 accel, G2 step r/p, G2 step yaw updated. G2 att/accel verdict now "passed".

## Unverified (also marked in the text)
- 2.55 Hz cross-check bin of x_amp2.0_s1 on other x/y cells (A-79 closing test open).
- 8 Hz peak test and yaw truth settling 1278.75-2496.25 ms: v2 numbers, freeze not stated, not re-read on ba446c3a (kept, marked).
- G2.ATT has no separate flight; identification with G2.ACCEL xy rests on ROWS_8BD32CE9.md. GATES line 129 (attitude 12/12, freeze s162) is an older, different measurement and was not used.
- Worst PM: GATES text says "45.2"; score tables give 45.26/45.28; text uses the tables.
- Some deciding rate cells have hole-report FAILs on indi_control_status only (roll_267, pitch_400 s1/s2, yaw_267) or sim-info topics; treated as not touching margins per D-AUTO-C-P85HOLES (from SCORES_R4); not stated in the text.
- Statement "31 deg on 8bd32ce9 was real" taken from OUTLINE.md (P8.2.a), not re-checked.

## Outside my scope, still outdated
- ch 08 (sec:lim_pm, sec:lim_step) and 00_summary still carry PM 30.5-32.8 and the old STEP_RP numbers; C_traceability row l.25/39 placeholder. The text in G2 points to ch:08_limits for these.
