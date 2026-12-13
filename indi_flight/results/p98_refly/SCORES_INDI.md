# G3 re-fly INDI scores vs P6 B150 (facts only, no verdict)

New: `SCORE_SUMMARY_INDI.md` (freeze ba446c3a, 150 draws, master seed 20261207, 147 scored). Old: `../p6_g3_b150/SCORES_P6_G3.md` (freeze 0986b4b7, same draws, 150 scored).
The PID half of the re-fly is still flying; no pass/fail reading is made here. Rules as in both documents: key-1 skip-nav-change, early-exit draws item 1 only (items 2-5 NR), item-2 key disagreement = FAIL.

## Fail counts (key 1 / key 2 / combined), new vs old
| item | new k1 / k2 / comb | old k1 / k2 / comb |
|---|---|---|
| 1 | 0 / 0 / 0 (of 147) | 4 / 4 / 4 (of 150) |
| 2 | 34 / 34 / 34 | 18 / 15 / 19 |
| 3 | 1 / 1 / 1 | 0 / 0 / 0 |
| 4 | 9 / 9 / 9 | 19 / 19 / 19 |
| 5 | 15 / 15 / 15 | 21 / 21 / 21 |

New: no key disagreement on any item. Old: item 2 disagreements on 10, 34, 74, 82, 88.
Draws with any fail: new 49, old 52. Early-exit draws: new 28, old 29 (the difference is draw 76, unscored in the new run).

## Failing draws, new vs old (old = combined list)
- Item 1: new none. Old 58, 70, 103, 140 (all early-exit draws); all four are early-exit draws in the new run too and pass item 1.
- Item 2, both: 3, 10, 34, 65, 74, 82, 88, 90, 92, 104, 107, 138, 142, 146 (14).
  New only (20): 12, 28, 36, 41, 59, 72, 94, 99, 100, 102, 108, 109, 118, 119, 121, 126, 132, 133, 134, 144.
  Old only, scored in new and passing (3): 30, 114, 123. Old-fail draws 75, 143 are unscored in the new run (not counted as fixed).
- Item 3: new 123 (old pass on 123). Old none.
- Item 4, both (8): 96, 100, 114, 116, 135, 136, 137, 138. New only (1): 102.
  Old only (11): 24, 28, 32, 47, 89, 110, 118, 123, 125, 131, 146.
- Item 5, both (15): 12, 18, 46, 47, 78, 100, 102, 104, 108, 113, 138, 145, 146, 147, 149. New only: none.
  Old only (6): 26, 36, 49, 96, 99, 123.

Old item-2/5 group labels (ITEM25.md headings): item 2 A persistent 2 Hz line (3, 65, 90, 104, 142, 146), B 2 Hz burst (10, 30, 34, 74, 82, 88, 92, 114, 123, 138), C stock-PID phases scored as INDI (75, 107, 143); item 5 5-1 weak-motor step (12, 36, 46, 47, 78, 99, 102, 104, 108, 138, 145, 146, 149), 5-2 steady offset (18, 100, 113), 5-3 stale q_d (26, 49, 96, 123, 147).
Of the 20 new item-2 failures, 12, 36, 99, 100, 102, 108 were old item-5 group members; none was an old item-2 group member.

## Unscored (rc 1 in status.txt, `<draw> <rc> <start> <end>`)
- 75 1 2026-12-12T23:27:44Z 2026-12-12T23:29:14Z
- 76 1 2026-12-12T23:29:14Z 2026-12-12T23:30:45Z
- 143 1 2026-12-13T02:18:14Z 2026-12-13T02:19:45Z
All three ran about 90 s. The other 147 draws have rc 0.

## Not verified
- Failing lists are read from the two score documents' tables and diffed by hand; no run json, log or scorer output re-opened.
- Cause of rc 1 on 75/76/143 not checked (earlier notes say the re-fly was CPU-bound; not confirmed here).
- Old draws 75 and 143 failed item 2 as stock-PID phases scored as INDI (ITEM25 group C); 76 was an old early exit. Their new status is unknown.
- Differences between freezes (0986b4b7 vs ba446c3a) and scorer versions not reviewed, so counts may differ for scoring-rule reasons.
- The PID half is incomplete; no comparison with PID is made.
