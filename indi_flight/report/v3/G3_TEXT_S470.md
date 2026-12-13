# G3 text change list (07_validation.tex sec:val_g3 + summary row; 08_limits.tex sec:lim_g3)

Sources: GATES.md (G3 design, T1-T3 amendment l.978, verdict l.996, item definitions l.259-271), results/p98_refly/{SCORES_INDI,SCORES_PID,SCORE_SUMMARY_INDI,SCORE_SUMMARY_PID,ITEM4_Q35C,RC1_75_76_143}.md, results/p96_g3_amend/RS_SUMMARY.md, results/p93_g3_classify/{ITEM1,ITEM25,ITEM4}.md, results/p95_f3/TRACE.md, results/p95_f4/PROBE.md, DECISIONS.md (D-P95-F3, D-P95-F4).

## 07_validation.tex
- Summary row G3: 49/150 draws fail an item; per-item PID 0/7/1/150/3 -- SCORE_SUMMARY_INDI/PID.
- Test description: 150 draws, master seed 20261207, ranges -- GATES G3 table; SCORE_SUMMARY_INDI header. Wind 0-8 / gust 12 kept from v2 (GATES G3 table still lists 0-5, gust 3-9; Q40 change not re-checked in GATES here).
- Scored populations 147 / 119, 28 early exits, 3 unscored -- SCORE_SUMMARY_INDI, SCORES_INDI.
- T1, T2, T3 with original criterion (whole flight; 0.3 m and 3 deg vs q_d; grids 0.72-0.75 s apart) -- GATES l.978-995, GATES l.259-271.
- Old campaign under T1-T3: item 2 19 -> 13, item 5 21 -> 17 -- RS_SUMMARY.
- Verdict NOT PASSED, items 2/3/5 INDI-only, 49 fail / 70 clean -- GATES l.996, SCORE_SUMMARY_INDI.
- Table tab:val_g3_items (fails, INDI-only, shared) -- SCORES_PID section 1-2.
- Item 1 0 LOC; old four draws pass -- SCORES_INDI.
- Item 2: 34, PID 7, shared 107; six 2 Hz draws all in the failing list -- SCORES_PID, TRACE title. 6 of 20 new-only draws were old item-5 draws -- SCORES_INDI.
- Item 3: draw 123 (INDI), 21 (PID) -- SCORES_PID.
- Item 4: nine draws, table, margins, Q35 C guard text and both flags (horizontal RMS metric; key-1 RMS not compared) -- ITEM4_Q35C. Old-freeze GNSS-delay driver (18/19, 0.55 vs 0.22 m, 26/59) -- ITEM4.md.
- Item 5: 15, PID 3, shared 147; old-freeze grouping 5-1/5-2/5-3 -- SCORES_INDI, SCORES_PID.
- Entry refusals 75/76/143, 1 rad/s guard, rates 3.0/6.3/4.4 peak, 2.7/5.4/2.0 at command, tilt < 5.1 deg, draw 74 control -- RC1_75_76_143.md; PID item fails there -- SCORES_PID section 3.
- Harshest-wind PID paragraph: carried over from v2 unchanged.
## 08_limits.tex
- Item 2 2 Hz mode (1.66-2.25 Hz, 0.5-0.7 deg, 7-11 dps, damping 0.04, PID 0.1-1.8 dps, peaking 1.3-2.7, no change) -- TRACE.md, DECISIONS D-P95-F3.
- Item 5 onset peak numbers (1.22/1.28 -> 0.94/1.01 m, -22 %, t90, 0.96/1.03 m, rate +6-7 %, reasons for default 0.2) -- PROBE.md, D-P95-F4.
- GNSS-delay sensitivity (0.22 / 0.55 m, 18 of 26 vs 1 of 59, R2 0.63, 15 ms tolerance proposed) -- ITEM4.md.
- Item 1 / draw 70 / early exit 28, weak-motor remover: from v2 text + ITEM1.md, count updated to 28.
## Figure
g3_b150 regenerated into pdf_v3/figures from SCORE_SUMMARY_INDI/PID by /tmp/g3fig/mk.py (uses bench/report_figs_v2/style.py, output dir overridden; script not committed to repo).
## Unverified / disagreements
- 29 vs 28 early exits (old vs new campaign), 150 vs 147 scored (SCORE_SUMMARY_INDI header says 150, lists 75/76/143 missing; per-draw table used).
- PID item 3 fail: draw 21 in the re-fly, draw 44 in the earlier PID60 (RS_SUMMARY); different flights.
- F3 probe outcome (fix probe allowed by D-P95-F3) not read; text says no firmware change, which D-FREEZE-ba446c3a supports.
- Item 3 draw 123 value and cause; item 5/item 2 causes on this freeze; item 4 GNSS driver on the new nine: not re-examined.
