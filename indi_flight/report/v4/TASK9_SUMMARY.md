# TASK9 summary, conclusion, traceability (freeze 84a82071)

Sources: GATE_STATUS.tsv v4.*; GATES.md l.1065-1090; results/p12_refly/r3f/{SCORES_*.md,README.md,N4_*.md}; results/p12_refly/g3_q67/{SCORE_SUMMARY_INDI.md,README.md}; ch 06 (accel/rate numbers), B_review_changes l.115-125.

- pdf_v4/chapters/00_summary.tex l.4-9 (verdicts: G2 accel, G2 step, G3, G6 not passed; G5 and N4 [pending Q68]); l.20-33 (numbers: rate 49.47/7.82/37.6, accel xy 44.96-47.94, z >= 58.46, G4 18/18, R1 33/33, hold 0.076, mission 0.090/5.226, traj 0.2468/0.1135, switch 2.30 %/1.23 deg, N1 1.26 %/1.10 deg, RC/link 0.010 s; G3 23/150, items 2: 9, 5: 12 (11 INDI only), 3: 0, 4: 4 shared 0 counted; STEP_RP 13.8-24.0 %). ba446c3a values (34, 1, 15) labelled comparison.
- 10_conclusion.tex "Validation outcome" and "Main limits" rewritten; v3-only statements dropped (1.66-2.25 Hz oscillation on six draws, 28 untraced item-2 fails, weak motor, earlier-campaign LOC draw 70). Outlook bullet on 2 Hz generalised to item-2/5 causes.
- C_traceability.tex: new section "Gate rows on the final freeze 84a82071" (11 rows, evidence + reproduce command from r3f/README.md and SCORES_STEP_RP.md); old table kept as "Earlier results" (history); figures paragraph, freeze paragraph and decisions table (D-FREEZE-84a82071, Q67, 95a59131, R3P-PART3, V4-G2ACCEL, G2RATE-P400S1, N2DUP) updated.

Unverified / open:
- G3 reproduce command: bench/g3p6_final_score.sh arguments not read.
- Summary says item 4 "none counts under Q35 C": from GATES.md; Q35C guard text is from ITEM4_Q35C.md.
- G2.ACCEL xcheck breaches (8 of 11 cells) have no ANOMALIES note (SCORES_R2 states it); not repeated in text.
- v4 G6 line: no v4.G6 row; cited from GATE_STATUS G6 (S244) "requires G3".
- Earlier-table rows still cite ba446c3a G2.ATT "7/7" etc.; G2 att (identified with accel xy) has no v4 row, not restated.
- 07_validation (other agent) table still shows ba446c3a G2 rows at build time.
- N4/G5 left pending; no number or interpretation written.
