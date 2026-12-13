# Review S476: report v3 text vs source notes (read-only check)

Scope: pdf_v3/chapters 00, 06, 07, 08, 10 vs v3/*.md and GATE_STATUS.tsv rows G3, G6 (S476, about 15 tool calls).

## Checked and consistent
- Gate counts 19/2/1 of 22, G3 and G6 NOT PASSED with reason (items 2/3/5 fail on draws PID passes; G6 requires G3), PID stated reference only: 00, 07 l.56/l.229-257, 08 l.67-107, 10 l.10-25 match GATE_STATUS.tsv and G3_TEXT_S470.
- G3 counts 49/150, 28 early exits, 3 refused, 147/119, items 34/1/9/15, INDI-only 33/1/0/14: same in 00, 07 tab:val_g3_items, 08, 10.
- Rate PM 45.26, accel xy PM 45.52-48.40: 00, 07, 08, 10 agree.

## BLOCKER
1. 06_analysis.tex:121 (and 98, 110): "The xy loop has a phase margin of 30.5 to 32.8 deg on all 7 cells ... does not meet the 45 deg limit". Source: LIMITS_TEXT_S474.md l.5-9 and 07:123-124: ba446c3a xy PM 45.52-48.40, row passes. Whole of 06 section "Acceleration loop" and "Interpretation" describes freeze 0986b4b7 in present tense without naming it; contradicts the summary verdict. Fix: either rewrite 06 sec:margin_accel to ba446c3a numbers (45.52-48.40, GM 7.72-8.19, DM 321.3-369.1; z 58.44-61.73, GM 14.58-16.21, DM 232.9-251.9) or open the section with "On the earlier freeze 0986b4b7 (history, not the final freeze)" and put past tense on l.121-123, 129, 140-146.

## MAJOR
2. 06_analysis.tex:62,77,84: rate-loop worst PM 46.24 (roll 800 Hz), second scorer 46.23, 46.9 to 46.2 deg trend. Final freeze: 45.26 (SUMMARY_TEXT_S476.md, 07 sec:val_g2). Fix: replace with ba446c3a table, or label the table "freeze 0986b4b7".
3. 06_analysis.tex:134-146 (step "overshoot 3.87-6.23 %", "gap 7.97-9.42 %", "No cell settles", "overshoot of 4 to 6 %", "xy low PM comes with resonant peak"): old 0986b4b7 numbers; 08:45-55 gives 8bd32ce9 15.8-17.0 % and ba446c3a 14.1-25.3 % (LIMITS_TEXT_S474.md "sec:lim_step"; the 3.87-6.23 is flagged "history, source not re-read"). Fix: name the freeze, or replace with the 08 numbers; remove "low phase margin of the xy loop" framing in l.131.
4. 06_analysis.tex:106-110 z loop "60.5 to 62.9 deg, GM >= 16.1" vs 58.44-61.73 / 14.58 (07:125). Same cause as 1; same fix.

## MINOR
5. Q40 wind flag settled: GATES.md G3 table (l.247) still says steady 0-5 m/s, peak 3-9 m/s and has no Q40 amendment. The flown 0-8 / 12 is the owner answer Q40 (DECISIONS_ARCHIVE.md l.1564-1567: "steady wind 0-8 m/s and gust peak <= 12 m/s", S293 correction, first wrote 0-10/15). Not a report error. Fix: add to 07:184 "(owner decision Q40, harsher than the original GATES table 0 to 5 / 3 to 9)", and to C_traceability. Recommend a GATES.md amendment note (outside this review).
6. PM margin flag settled: 07:124 says "0.5 deg above limit", 08:13 and 10:16 say 0.52; arithmetic 45.52-45 = 0.52. 08:31 "reserve of 0.5" also. Fix: 07:124 and 08:31 -> "0.52 deg".
7. 07:256 "previous campaign on the earlier firmware" and 08:103 "On the earlier flights": freeze not named (rule 3). Fix: name the freeze (8bd32ce9 for 08:103 per ITEM4.md old-freeze, check; 58/70/103/140 campaign freeze per ITEM1.md).
8. 07:56 summary row "item 4: 150" reads as 150 fails of 150 for PID without "of 150" for the other items; wording only. Fix: "Items 1 to 5 fail on 0, 7, 1, 150, 3 of 150 draws".
9. 00_summary l.30 "overshoot 14.1 to 25.3 % against 5 % in 0 of 6 flights" is ambiguous; 10:18 says "in 6 of 6 flights". Fix: both "above 5 % in 6 of 6 flights (0 of 6 pass)".
10. 08 sec:lim_passed G4 chatter, logging-gap paragraphs flagged Unverified on ba446c3a in LIMITS_TEXT_S474.md list 7; 08 chatter value was aligned to 6.7-7.1e-4 at l.162 by the orchestrator. Not re-read.

Counts: BLOCKER 1, MAJOR 3, MINOR 6.
