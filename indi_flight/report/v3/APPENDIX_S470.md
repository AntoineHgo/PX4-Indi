# Appendix S470 change list
B_review_changes.tex: new section "Freeze history and amended rows" (freeze chain, G5.11 removed, STEP_RP shaped, G2.ACCEL z, G3 T1-T3, G3 re-fly verdict, G5 re-fly 33/33, G2/G4 placeholder).
C_traceability.tex: STEP_RP row split (raw history, shaped NOT PASSED); G2.ACCEL z row; G3 rows now cite p98_refly + p96_g3_amend, 0986b4b7 draw-70 marked history, rows for draws 75/76/143 and Q35 C; G5.11 split out as removed; G5 re-fly row; G2/G4 PLACEHOLDER row; freeze rows (0986b4b7, 8bd32ce9, ba446c3a); intro freeze id and D-* table updated.
Placeholders: G2/G4 re-fly scores (C row, B last bullet).

## C_traceability (S475)
Rows changed (old -> new, source); R2 = results/p6_refly2, RF = results/p98_refly/g2g4_refly:
- Intro: added RF abbreviation; R2 stated as history.
- G2.RATE: R2/SCORES_RATE.md -> RF/SCORES_R4_G2RATE.md + REFLY_HOLES_S472.md (15/15, worst PM 45.26).
- G2.ACCEL xy / G2.ATT: R2/SCORES_ACCEL.md -> RF/SCORES_R2_G2ACCEL.md, REFLY_HOLES_S472.md, p98_refly/ROWS_8BD32CE9.md.
- STEP_YAW: R2/SCORES_STEP.md -> RF/SCORES_R4_G2RATE.md (3/3); raw STEP_RP kept as history.
- STEP_RP shaped: p91_step_rp_shaped (OS 14.85-25.02) -> p98_refly/step_rp_r5/SCORES.md (0/6, OS 14.1-25.3, j8 reported only).
- G2.ACCEL z: p94_g2accelz -> RF/SCORES_R2_G2ACCEL.md (4/4, PM 58.44-61.73); p94 kept as amendment history.
- G2.RATE holes: R2/HOLE_CLASS_CHECK_S378.md -> RF/REFLY_HOLES_S472.md (old kept as history).
- G4: R2/SCORES_G4.md -> RF/SCORES_R3_G4.md + REFLY_HOLES_S472.md.
- G2/G4 PLACEHOLDER row: replaced by the three score files of the re-fly.
- G5.7-G5.9: R2/SCORES_G5B.md -> p98_refly/g5b_r6/SCORES.md (R6_TEXT_S475.md).
- N1-N5: R2/SCORES_G5B.md -> g5b_r6/SCORES.md + scores/n1_stop_distance.txt.
- G5.11: numbers (0.771 m, yaw 3/3) and q49 README removed; row says "removed", no result.
Marked Unverified (no ba446c3a source): G2.ACCEL_INV, G3.PRE, G3.WIND_PID, G5.10, v2_results_inventory row.
G3 rows were already on ba446c3a (p98_refly); unchanged.
