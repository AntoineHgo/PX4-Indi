# FIX F8 S503: 08_limits.tex corrections (freeze 84a82071, binary 688d81b6)
1 | Section "Acceleration loop phase margin" rewritten as a limit of a not-passed row; xy PM 44.96-47.94, GM 7.30-8.10, DM 319.1-363.1; z 58.46-62.37 / 16.05-16.23 / 238.5-258.7; reserve text removed; ba446c3a cause analysis labelled as ba446c3a only | r3f/SCORES_R2_G2ACCEL.md
2 | Rate loop worst PM 49.47 (pitch 267 Hz s1), GM 7.82, DM 37.6, 15/15; "highest gain that meets 45" removed; pitch400 s1 re-fly 51.14/51.15; host-load 44.87/45.84 kept, labelled earlier freeze | r3f/SCORES_R4_G2RATE.md
3 | "one G2 row that does not pass" replaced: step, accel and att not passed; rate and yaw step pass | GATE_STATUS.tsv v4.G2.*
4 | G3 intro: items 2, 5 fail on 9 / 12 of 119, item 4 four draws shared with PID (0 counted), items 1, 3 none; ba446c3a 34/1/9/15 as history | g3_q67/SCORES_INDI.md
10 | Step RP result for 84a82071: OS 13.77-24.03 %, gap -5.89..-7.02 %, settle k1 never 5/6 and 1012 ms, k2 677-972 ms, jerk 8 44.15 / 44.61 %; 8bd32ce9 and 95a59131 ranges as history; ba446c3a removed; caption updated; note that the figure was not redrawn | r3f/SCORES_STEP_RP.md
11 | Yaw step settle 1023.75-1040.00 ms, OS 0.12-0.15 % | r3f/SCORES_R4_G2RATE.md
12 | Item 2 paragraph: final failing draws listed; per-draw cause (65, 90, 104, 109, 142, 146) stated as ba446c3a only, none fail on 84a82071, final failures not traced; "other 28" removed | g3_q67/SCORES_INDI.md
13 | Item 5: 12 fail (11 INDI only, 147 shared); weak-motor classification stated as ba446c3a only; draws 100, 147 still fail, 18, 113 no longer | g3_q67/SCORES_INDI.md
14 | Item 4: 4 failures (135-138); item 3: 0 failures (123 was ba446c3a) | g3_q67/SCORES_INDI.md
15 | Open xcheck bin text replaced by the A-86 pair: y_amp1.0_s3 2.55 Hz and z_amp1.0_s3 0.40 Hz; 8 of 11 cells, 17 bins, 15 F5 class | r3f/EXPLAIN_XCHECK_R3F.md
16 | G5.5 vstep rms3 0.104 to 0.120 m/s (review said 0.118/0.104/0.120 and worst 0.120: file agrees); "mean x velocity 2.12" removed (no final source) | r3f/SCORES_G5_R1.md
17 | Logging-gap paragraph: no ba446c3a N4 numbers; 8/15 rate-cell hole fails, status gaps 280-804 ms; N4 hole row marked [pending owner decision Q68]; 0.053 % hole fraction and 5.26 s heartbeat delay removed (no final source) | r3f/SCORES_R4_G2RATE.md, 07_validation.tex marker
18 | Chatter 6.7-6.9e-4 (84a82071); G5.2 3/3 both keys, x settle 0.08 s, ba446c3a original-band numbers labelled; link-loss old reference 1.012 / 1.016 s (2 of 3, third 0.013), flag 0.010 s 3/3; entry thrust 1.12-1.26 % | r3f/SCORES_R3_G4.md, SCORES_G5_R1.md, SCORES_R6.md
Other: 8 Hz peak note now says "not repeated on 84a82071"; EKF section "not flown on 84a82071"; the review value for finding 17 (n1n4_fs1 285 ms) was not written, per the N4 rule. The step_rp_overlay figure file itself is not regenerated.
