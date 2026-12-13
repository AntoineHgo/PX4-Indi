# INDI report v3 outline (results-first, Q60 B). Draft, S445, 2026-12-13

v2 sources: indi_flight/report/pdf_v2/chapters/*.tex (V2/). Status: READY = numbers final;
WAITS-G3 = needs P9.8.S verdict; WAITS-REFLY = needs P9.8.R re-fly of 8bd32ce9 rows; NEW-TEXT = write now.
Results dir R = indi_flight/results/.

| # | Chapter | Content | v2 source reused | Feeding results | Status |
|---|---------|---------|-----------------|-----------------|--------|
| 1 | Summary of results | One-page verdict + headline table, one line per gate row (G1..G6, N) with limit, INDI value, PID value, verdict | V2/00_summary.tex, V2/07_validation.tex sec:val_summary (l.24) | R/p85_verdicts/VERDICTS.md, R/p94_g2accelz/SCORES.md, R/p91_step_rp_shaped/SCORES.md, R/p96_g3_amend/RS_SUMMARY.md, GATES.md | WAITS-G3 + WAITS-REFLY (table rows for G2/G4/G5 move to final after P9.8.R; G3 row after P9.8.S) |
| 2 | INDI vs tuned PID | Same method and budget; lemniscate 3 speeds, steps, corner, wind/gust/payload; INDI and PID, seeds 1-3 | none (new in v2 era: P8) ; figure style from V2/figures | R/p84b_campaign/COMPARISON.md, R/p84a_pretest/README.md, R/p85_g2_pid/SCORES.md, R/p85_g5_pid/SCORES.md, R/p85_g4/SCORES.md | READY for P8.4 numbers (freeze 0986b4b7 era); WAITS-REFLY if the comparison is re-flown on ba446c3a; G3 PID60 part WAITS-G3 |
| 3 | Design: architecture | Mode, allocator, model, signal flow; stock zero diff | V2/03_architecture.tex | design/ (01_inner_loop_design.md, 02_outer_loop_design.md) | READY |
| 4 | Design: inner loop | Rate/accel INDI, act. time constant, K 8.5, motor gain learning | V2/04_inner_loop.tex | R/p82f3_freeze/README.md, design/tuning/G2ACCEL_PM.md, design/tuning/DIAG_STEP1.md | READY for gains; NEW-TEXT for F1 (stale rpm), F2 (re-entry) |
| 5 | Design: outer loop | Position/velocity/accel loop, z fix (collective along measured z_b), F5 xy offset estimate (MC_INDI_XY_VI_Z 0.2, clamp 2.0) | V2/05_outer_loop.tex, V2/06_analysis.tex | design/tuning/ZFIX.md, ZFIX_KEY2.md, R/p95_f5/README.md, R/p95_f5b/README.md | NEW-TEXT (z fix, F5); rest READY |
| 6 | Validation G2 | Margins (RATE, ATT, ACCEL xy/z), steps (STEP_RP shaped jerk 4, STEP_YAW) | V2/07_validation.tex sec:val_g2 (l.77) | R/p85_g2/SCORES.md, R/p94_g2accelz/SCORES.md, R/p91_step_rp_shaped/SCORES.md | WAITS-REFLY (G2.RATE/ATT/ACCEL/STEP_YAW on ba446c3a or three-part skip); STEP_RP NOT PASSED is final |
| 7 | Validation G3 | 150 draws, items 1-5, amended T1-T3, PID60, per-item figure, failing-draw classification | V2/07_validation.tex sec:val_g3 (l.142), fig g3_b150 | R/p98_refly/status.txt (raw build/g3p6/p98_b150), R/p96_g3_amend/RS_SUMMARY.md, R/p93_g3_classify/ITEM1.md ITEM25.md ITEM4.md, R/p95_f1..f5/ (probes), R/p97_freeze/README.md | WAITS-G3 (P9.8.I/P running, scoring P9.8.S) |
| 8 | Validation G4, G5, N | Chatter/profiles, velocity steps, wind, link, N rows; G5.11 removed | V2/07_validation.tex sec:val_g4 (l.193), val_g5 (l.234), val_n (l.315) | R/p85_g4/SCORES.md, R/p85_g5_indi/SCORES.md, R/p98_refly/ROWS_8BD32CE9.md | WAITS-REFLY (G4 18, G5.2/5.3/5.5 re-fly; N rows READY unless touched) |
| 9 | Limits | STEP_RP shaped fail, ACCEL PM 31 (feedback plant), G3 stated limits (F3 2 Hz, F4 item 5, F5 floor), harness artefacts | V2/08_limits.tex | R/p95_f3/TRACE.md, R/p95_f4/PROBE.md, R/p95_f5/DIAG.md, design/tuning/X91.md, G2ACCEL_PM.md | WAITS-G3 for G3 limits; rest NEW-TEXT |
| 10 | Bring-up checklist | Defaults, identification procedure, entry bounds (tilt 20 deg, rate 1 rad/s), parameters table | V2/09_bringup.tex, V2/A_parameters.tex, report/06_bringup_checklist.md | R/p97_freeze/README.md (params), design/tuning/ | NEW-TEXT (F2 entry refusal, new params), numbers READY |
| 11 | Conclusion | Verdicts, what is not achieved | V2/10_conclusion.tex | as chapter 1 | WAITS-G3 + WAITS-REFLY |
| A | History and errata | Freeze chain 0986b4b7 -> 8bd32ce9 -> ba446c3a, P6 un-identified set audit, amended scorers, review changes, traceability | V2/B_review_changes.tex, V2/C_traceability.tex, report/A_history_errata.md | PLAN.tsv P8/P9, JOURNAL.md decision ids | NEW-TEXT (traceability rows finalised after P9.8) |

Count: READY 2 (ch 3, plus ch 2 numbers for P8.4), WAITS-G3 and/or WAITS-REFLY 6 (ch 1, 6, 7, 8, 9, 11), mixed NEW-TEXT 4 (ch 4, 5, 10, A).

## v2 statements now outdated (all in V2/chapters/)
- Freeze id D-FREEZE-0986b4b7: C_traceability.tex l.93, l.108 (then 8bd32ce9, now D-FREEZE-ba446c3a, R/p97_freeze/README.md).
- G5.11 (removed, D-OWNER-G511-REMOVED): 07_validation.tex l.68 (summary row), l.299 (paragraph); 08_limits.tex l.130 (section lim_ekf); C_traceability.tex l.34; also intro/gate list check.
- STEP_RP definition (15 deg step, 2.628 m/s^2 request, never settles, overshoot 3.9-6.2 %): 07_validation.tex l.132; 08_limits.tex l.39-41 and l.31; 00_summary.tex l.22; C_traceability.tex l.25. Now shaped step jerk 4, NOT PASSED 0/6 on overshoot (P9.1).
- G2.ACCEL z invalid cell (cross-check phase 10.3 deg vs 10): 07_validation.tex l.107, l.114; 08_limits.tex l.14; 07 summary row l.53. Now amended to GATES text, z PASSED (P9.4, D-OWNER-Q61).
- G3 numbers (52 of 150 draws fail, item counts, draw 70 cause): 07_validation.tex l.56, l.142-190 and fig g3_b150; 08_limits.tex l.56-118; 00_summary.tex, 10_conclusion.tex l.16; C_traceability.tex l.26-30. Replace with P9.8.S numbers under amended T1-T3 (B150 item2 19->13 at re-score).
- PM 30.5-32.8 deg statement (00_summary.tex l.22, 08_limits.tex l.6-31): P8.2.a showed PM 31 real (feedback plant); reword, re-check after tuning.
- Not located: no separate v2 "G6" or N-row text checked for staleness; v2 line numbers are from grep of the .tex files at S445.
