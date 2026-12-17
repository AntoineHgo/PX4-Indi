# Review v4 S502: report text vs final score files (freeze 84a82071, binary 688d81b6)

Scope: chapters 00, 06, 07, 08, 10, B, C under report/pdf_v4/chapters/. Truth: GATE_STATUS.tsv v4.* and the cited score files. Read-only review.
Paths below are relative to indi_flight/report/pdf_v4/chapters/ (chapter file:line).

## Findings

| # | file:line | text | source value | class |
|---|---|---|---|---|
| 1 | 08_limits.tex:9-15,20,31-32 | "On the final freeze ba446c3a ... the horizontal acceleration loop passes ... 45.52 to 48.40 deg ... lowest 0.52 deg above the limit ... reserve of 0.52 deg" (section "Acceleration loop phase margin" presented as the final state, "a limit attached to a passing row") | v4.G2.ACCEL NOT PASSED: xy 6/7, x_amp1.0_s3 PM 44.96 < 45; xy PM 44.96-47.94 (SCORES_R2_G2ACCEL.md). ba446c3a is not final | BLOCKER |
| 2 | 08_limits.tex:33 | "its [rate loop] worst phase margin is 45.26 deg (roll, 400 Hz, seed 2)" in present tense; rate gain "highest value that meets 45" | final worst PM 49.47 (pitch 267 Hz), roll 400 s2 51.15 (SCORES_R4_G2RATE.md) | BLOCKER |
| 3 | 08_limits.tex:40 | "The roll and pitch step is the one G2 row that does not pass." | v4.G2.ACCEL and v4.G2.ATT are also NOT PASSED (and 07/00/10 say so) | BLOCKER |
| 4 | 08_limits.tex:76-79 | "fails the row on three items ... item 2 on 34 of 119, item 3 on 1 and item 5 on 15 ... Item 4 fails on nine draws" stated as the campaign result | final G3 (SCORES_INDI.md): items 2, 5 fail, 9 / 0 / 4 raw (0 counted) / 12 of 119; 34/1/15/9 are ba446c3a | BLOCKER |
| 5 | 07_validation.tex:126 | "No v4 verdict for G2 att is recorded in the GATES section ... or in the gate status table, and none is given here." | GATE_STATUS v4.G2.ATT = NOT PASSED (scored by accel xy cells). Same chapter table line 52 says "not passed" (self-contradiction) | MAJOR |
| 6 | C_traceability.tex:28-39 | First table (rows of the final freeze) has no G2.ATT row | GATE_STATUS has v4.G2.ATT NOT PASSED citing SCORES_R2_G2ACCEL.md | MAJOR |
| 7 | 07_validation.tex:236 | g3_b150 figure kept with marker "% STALE v3: labels and bar heights show ba446c3a counts" under a caption for the 84a82071 table | final counts 9 / 0 / 4 / 12 of 119 (ba446c3a 34/1/9/15) | MAJOR |
| 8 | 07_validation.tex:338,344,348,349,351,353,358,360,363,365,368,370,389 | Whole subsection "Tracking compared with the PID reference" carries v3 numbers (median H RMS 0.245 / 0.782 m, 119 paired draws, 0.0168 / 0.0136, 23 fault / 96 no-fault, "INDI weakness ... is in the 31 unscored draws") with STALE markers, no freeze named in text | not recomputed on 84a82071; line 389 contradicts the v4 verdict (items 2, 5 fail on scored draws) | MAJOR |
| 9 | 07_validation.tex:372-385 | p10 figure batch (RMS 0.224 / 0.786 m etc.) | stated as ba446c3a, no gate verdict; labelled, but stale freeze in the final report | MINOR |
| 10 | 08_limits.tex:52-68 | "does not pass on either freeze"; results given for 8bd32ce9 and ba446c3a only (14.1-25.3 %, jerk 8: 41.6 / 55.4 %); figure caption "14.1 to 25.2 % ... 41.6 % ... 55.4 %" | 84a82071: 13.77-24.03 %, jerk 8: 44.15 / 44.61 % (SCORES_STEP_RP.md); 07:171-176 has the right values | MAJOR |
| 11 | 08_limits.tex:62 | "yaw step ... settling 1038.75 to 1051.25 ms with 0.03 to 0.08 % overshoot" | final: 1023.75-1040.00 ms, OS 0.12-0.15 % (SCORES_R4_G2RATE.md) | MAJOR |
| 12 | 08_limits.tex:83-98 | Item 2 cause paragraph: "Six of the failing draws (65, 90, 104, 109, 142, 146)", "the other 28 failing draws" | final item 2 fails: 13, 30, 34, 55, 74, 82, 88, 92, 102 (9 draws); none of the six listed | MAJOR |
| 13 | 08_limits.tex:101 | "Eleven of the 15 failing [item 5] draws" | final 12 fail (11 INDI only) | MAJOR |
| 14 | 08_limits.tex:115,118-119 | "The nine failures of this campaign" (item 4); "Item 3. One draw (123) fails" | final item 4: 4 failures (135-138); item 3: 0 failures (123 not failing) | MAJOR |
| 15 | 08_limits.tex:36 | open xcheck bin "2.55 Hz of the re-flown cell x, amplitude 2, seed 1" | final: 2.55 Hz bin is y_amp1.0_s3, plus z_amp1.0_s3 0.40 Hz, A-86 (EXPLAIN_XCHECK_R3F.md) | MAJOR |
| 16 | 08_limits.tex:188 | "velocity error over the last 3 s is 0.118 to 0.129 m/s" | 07:479 gives 0.118, 0.104, 0.120; SCORES_G5_R1 worst 0.120 | MAJOR |
| 17 | 08_limits.tex:195 | "On ba446c3a the nine exit-silence runs show no gap above 6.25 ms; the 271 and 281 ms gaps ... did not recur" (N4 numbers) | N4 is [pending Q68]; on 84a82071 n1n4_fs1 has a 285 ms hole (SCORES_R6.md, N4_HOLE_N1N4_FS1.md); text implies no recurrence | MAJOR |
| 18 | 08_limits.tex:171,181,206,214 | Passing-row limits quoted on ba446c3a: chatter 6.7-7.1e-4, G5.2 "on ba446c3a", link-loss 1.011-1.018 s, entry thrust 1.445-1.676 % | final: chatter 6.7-6.9e-4 (SCORES_R3_G4.md), entry 1.12-1.26 %, link key 1 1.012 / 1.016 s | MINOR |
| 19 | C_traceability.tex:84 | "Current frozen configuration ba446c3a" | current freeze is 84a82071 (C:9, C:142) | MAJOR |
| 20 | 07_validation.tex:71 | N4 row PID cell: "edges 9/9, hole report failed in 2 of 9 (0986b4b7)" | N4 row should carry only the Q68 placeholder; an N4 number is present | MINOR |
| 21 | 07_validation.tex:547 | "On 0986b4b7 two flights showed gaps of 271 ms and 281 ms" in the N4 paragraph | N4 number outside the placeholder; old freeze | MINOR |
| 22 | 06_analysis.tex:31 | 95a59131 rate "delay margin 40 to 44 ms" | S493 DM column: 37.5-44.4 ms (pitch/roll 800 Hz 37.5-37.7) | MINOR |
| 23 | 07_validation.tex:57,406 | G4 "worst cruise R20 0.03211 %" for both keys in the table | key 1 0.03211, key 2 0.03219 (text line 406 is right) | MINOR |
| 24 | 07_validation.tex:66,504-506 | Row "G5.9 re-arm ... 3/3, 0.01 % ... passed, one scorer" | SCORES_R6.md: G5.9b rearm states and G5.9d NOT-COMPUTED 3/3; the 0.01 % is the G5.9K first-second change. Text explains the NC, label is loose | MINOR |
| 25 | C_traceability.tex:69 | "G3 item 4 under the Q35 C guard (not yet applied)" (history table) | applied on 84a82071 (ITEM4_Q35C.md, 0 counted); G3Q row exists in first table | MINOR |

## Verdict agreement (check 1)
All verdicts agree between 00, 06, 07 (summary table, G2/G3/G4/G5 sections), 10, B, C first table and GATE_STATUS rows: G2.RATE PASSED, G2.ACCEL NOT PASSED, G2.ATT NOT PASSED (07 table only; see 5, 6), G2.STEP_YAW PASSED, G4 PASSED, G2.STEP_RP NOT PASSED, G3 NOT PASSED, G6 NOT PASSED (requires G3), G5 open. Exceptions are findings 1-4 (ch 08 prose, v3 text).

## N4 and G5 (check 4)
N4 row (07:71, 07:546, C:35) and overall G5 (00:8,28; 07:4,445,523; 10:13,19; B:124; C:36) carry "[pending owner decision Q68]". Only N4 numbers elsewhere: findings 17, 20, 21 (all old freezes; 17 also implies no recurrence). No N4 number or verdict from 84a82071 appears.

## Verified equal (sampled, 84a82071 / 688d81b6; about 90 numbers)
- Rate table 06 (9 rows x PM/GM/DM) and 07:97-100 ranges; 49.47 / 7.82 / 37.6 worst; pitch 400 Hz s1 re-fly 51.14 / 8.14 / 40.75 (k1), 51.15 / 8.14 / 40.77 (k2); worst k2 49.50; 102.5 ms gap (host logging dropout per INVALID_PITCH400_S1.md).
- Accel table 06 (11 cells PM/GM/classic/DM), 44.96 / 8.08 / 319.1, xy PM 44.96-47.94, GM 7.30-8.10, DM 319.1-363.1, z PM 58.46-62.37, GM 16.05-16.23, DM 238.5-258.7; 8 of 11 cells and 17 bins breached, 15 F5 class, 2 outside (A-86); 95a59131 values 46.65 / 45.01 / 48.35 / 60.2 / 7.41.
- Step RP: 0/6 both keys, 13.77-24.03 %, gap -5.89 to -7.02 %, k1 never on 5 of 6 and 1012 ms, k2 677-972 ms, jerk 8 44.15 / 44.61 %; 95a59131 14.6-23.8 %. Step yaw: 3/3, 0.12-0.15 %, 1023.75-1040.00 ms, truth settle 1231.2 / 1322.5 / nan.
- G3: 23 of 150, 28 early exit, 3 refused, 96 clean; items 147 / 119 denominators; fails 0 / 9 / 0 / 4 / 12; INDI only 9 and 11; shared 4 and 1; PID 0 / 7 / 1 / 150 / 3; draw lists; item 4 values 0.538 / 0.567 / 0.531 / 0.545 vs PID 0.829 / 0.839 / 0.826 / 0.840; comparison to ba446c3a 34 / 1 / 15 (6 still, 3 new; item 5 keeps 11 gains 54); draws 75, 76, 143 rates and times.
- G4: 18/18 both keys, hover R20 0.007028, R4 0.01842, C20 1.28e-4, cruise C20 8.01e-4, cruise R20 0.03211 / 0.03219, R4 0.1329, chatter 6.7-6.9e-4, hover R20 range 0.002645-0.007028, C20 2.01e-5-1.28e-4.
- G5 R1: 33/33; z os 0.038, x os 0.114, x settle 0.08; hold RMS 0.052-0.076, max 0.089-0.114; mission wp 0.036-0.090 (k1), 0.032-0.044 (k2), vmax 5.209-5.226; G5.5 H 0.2468, V 0.1135, o5/o6 0.0560.
- R6: G5.7 thrust 1.50-2.30 %, tilt 1.09-1.23; RC exit 0.010 s, excursion <= 0.044; link 0.010 s, 0.040-0.068, key 1 1.012 / 1.016 / 0.013; kill 0.00 ms, 0.01 %, key 2 NC; N1 1.12-1.26 %, 1.10 deg, dip 0.069-0.083, stop 0.320 / 0.404 / 0.304, overshoot 0.938 / 0.887 / 0.964; N2 0.059 %, 0.49 deg; N3 RMS 0.027-0.127, tilt 14.1-14.4; N5 -0.106 to -0.042, 0.200, 0.695-0.712, 0.061-0.093.

## Check 3 and 5 summary
- v3/95a59131 numbers presented as final: findings 1-4, 10-16, 18 (ba446c3a), none from 95a59131 (95a59131 values are always labelled as earlier freeze).
- Leftover STALE markers: 07_validation.tex lines 236, 338, 344, 348, 349, 351, 353, 358, 360, 363, 365, 368, 370, 389 (finding 7, 8). No TODO/TBD/?? placeholders found in the seven chapters.

## Counts
BLOCKER 4, MAJOR 13, MINOR 8 (25 rows).
