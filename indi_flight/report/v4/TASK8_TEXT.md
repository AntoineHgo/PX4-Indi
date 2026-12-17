# TASK8 text log (G2 / G4 / G5 numbers, freeze 84a82071, binary 688d81b6)

All paths under indi_flight/report/pdf_v4/chapters/.

## 06_analysis.tex
- l.52-56 rate intro: "pending / on 95a59131 all 15 met" -> 15/15 on 688d81b6, second key agrees within 0.2 dB / 0.1 deg / 0.2 ms, pitch_400hz_s1 invalid key 1 (gap 102.5 ms, ulog dropout) re-flown, PM 51.14 / GM 8.14 / DM 40.75. Source: SCORES_R4_G2RATE.md, REFLY_PITCH400_S1.md, D-AUTO-C-G2RATE-P400S1. 95a59131 comparison sentences kept, labelled.
- tab:margin_rate (9 rows): worst over seeds, key 1, pitch 400 s1 taken from the re-fly. Source: SCORES_R4_G2RATE.md, REFLY_PITCH400_S1.md. DM 40.75 written as 40.8.
- "Worst-case PM / cells meeting" -> 49.47 deg (pitch 267), worst GM 7.82, worst DM 37.6, 15 of 15.
- "Whether the gain is still limiting" -> worst roll/pitch PM 49.75 / 49.47, about 4.5 deg above limit; gain not re-tuned. (my reading of the numbers, not a source statement)
- l.~104 accel intro: pending -> NOT PASSED stated plainly: z 4/4, xy 6/7, x_amp1.0_s3 PM 44.96 < 45 (GM 8.08, DM 319.1); 46.65 on 95a59131; D-V4-G2ACCEL. 95a59131 values kept as comparison. Cross-check breaches: 8 of 11 cells; ANOMALIES note not written, marked Unverified (as in SCORES_R2_G2ACCEL.md).
- tab:margin_accel (11 rows): PM, GM(min), classic, DM from SCORES_R2_G2ACCEL.md.
- "Final-freeze summary" -> z 4 of 4 (PM >= 58.46, GM >= 16.05), xy 6 of 7, lowest xy PM 44.96.
- Captions of both tables and fig g2_margins: "(pending)" removed.
- l.~162 yaw step: -> 3/3, worst OS 0.15 %, worst settle 1040 ms vs 1350. Source: SCORES_R4_G2RATE.md. 95a59131 sentence kept.

## B_review_changes.tex
- l.119 "G2/G4/G5: [R3F: pending]" -> G2.RATE 15/15, G2.ACCEL NOT PASSED (44.96), STEP_YAW 3/3, STEP_RP 0/6, G4 18/18 + chatter 18/18, G5 R1 33/33, R6 all computed rows pass except the N4 hole-report cell; "[pending owner decision Q68]" for the N4 row and the G5 verdict. Sources: SCORES_*.md.

## Not filled
- 07_validation.tex, 00_summary.tex, C_traceability.tex: no 95a59131 / pending markers; bodies are still v3 (ba446c3a numbers, ba446c3a paths). Not rewritten here (chapters 1, 6, 8 of PLAN_V4 are separate; scope was placeholders). G4 and G5 final numbers therefore appear only in B so far.
- N4 row and G5 verdict: deliberately left for Q68.
- G5 R6 per-row prose (ch 7 G5/N sections) not yet written for v4.
