# FIX F7 S503: report v4 ch 07, C, 06 fixes (no build, no commit)
Freeze 84a82071 / binary 688d81b6. Paths under report/pdf_v4/chapters/.
- 5: 07_validation.tex "No v4 verdict for G2 att" replaced by "not passed" (GATE_STATUS v4.G2.ATT, SCORES_R2_G2ACCEL.md).
- 6: C_traceability.tex first table, row G2.ATT added (NOT PASSED, accel xy cells 6/7, PM 44.96; SCORES_R2_G2ACCEL.md, D-V4-G2ACCEL).
- 7: 07 g3_b150 STALE marker removed; figure is regenerated on 84a82071 (FIGS_G3_V4.md); caption notes PID item 4 bar is raw, Q35 C not applied to it.
- 8: 07 subsection "Tracking compared with the PID reference": STALE comments removed, numbers replaced by FIGS_G3_V4.md values (RMS 0.223/0.782 m, z 77/119, INDI 0.14-0.57 m, effort 0.0167/0.0136, fault 0.229/0.221 vs 0.774/0.785 m); dropped unverifiable ratios (1.26, 3.2x, "higher on all 119"); "3 wall timeouts" -> 3 refused at entry; closing "INDI weakness in the 31 unscored draws" sentence replaced by pointer to items 2, 5.
- 9: 07 p10 batch: labelled as flown on ba446c3a, not repeated on 84a82071, owner directive 2026-12-14, no gate verdict, figures only (figures untouched per TASK8_FIGS.md).
- 19: C_traceability.tex "Current frozen configuration ba446c3a" -> "Previous ... (history)" (C:9, C:141 name 84a82071).
- 20: 07 N4 row PID cell: N4 number removed, Q68 placeholder.
- 21: 07 N4 paragraph: sentence with 271/281 ms gaps on 0986b4b7 removed.
- 22: 06_analysis.tex 95a59131 rate DM "40 to 44 ms" -> "37.5 to 44.3 ms" (results/p12_refly/g2g4/SCORES_R4_G2RATE.md; review said 44.4, file max is 44.3).
- 23: 07 G4 row: cruise R20 0.03211 % key 1, 0.03219 % key 2 (SCORES_R3_G4.md per review).
- 24: 07 G5.9 row INDI cell: G5.9K 3/3 first second 0.01 %, G5.9b/G5.9d not computed (SCORES_R6.md).
- 25: C_traceability.tex history: Q35 C guard applied on 84a82071 (ITEM4_Q35C.md).
- 00_*, 10_*: checked, no change needed (N4 = Q68 placeholder; ba446c3a mentions are labelled comparisons).
- Not touched: findings 1-4, 10-18 (08_limits.tex, other agent). 07 text of G2 att table row (line 52) already "not passed".
