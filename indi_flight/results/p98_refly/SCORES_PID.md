# G3 re-fly PID scores (reference) vs INDI on the same draws (facts only, no verdict)

Source: `SCORE_SUMMARY_PID.md` (PID scorer, 150 draws 0-149, key 1 and key 2 agree on every draw) and `SCORE_SUMMARY_INDI.md` (INDI half, 147 scored). Layout as `SCORES_INDI.md`. Rules as in both summaries: key-1 skip-nav-change, early-exit draws item 1 only (items 2-5 NR), item-2 key disagreement = FAIL.

## 1. Fail counts per item (key 1 / key 2 / combined)
| item | PID k1 / k2 / comb (of 150) | INDI k1 / k2 / comb (of 147 scored; items 2-5 of 119 with a verdict) |
|---|---|---|
| 1 | 0 / 0 / 0 | 0 / 0 / 0 |
| 2 | 7 / 7 / 7 | 34 / 34 / 34 |
| 3 | 1 / 1 / 1 | 1 / 1 / 1 |
| 4 | 150 / 150 / 150 | 9 / 9 / 9 |
| 5 | 3 / 3 / 3 | 15 / 15 / 15 |

PID disagreeing draws (key 1 vs key 2): none. INDI disagreeing draws: none.

Failing draws, PID (key 1 = key 2 on every item):
- Item 1: 0 none
- Item 2: 7 [21, 75, 76, 105, 107, 120, 143]
- Item 3: 1 [21]
- Item 4: 150 [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149]
- Item 5: 3 [76, 143, 147]

Failing draws, INDI:
- Item 1: 0 none
- Item 2: 34 [3, 10, 12, 28, 34, 36, 41, 59, 65, 72, 74, 82, 88, 90, 92, 94, 99, 100, 102, 104, 107, 108, 109, 118, 119, 121, 126, 132, 133, 134, 138, 142, 144, 146]
- Item 3: 1 [123]
- Item 4: 9 [96, 100, 102, 114, 116, 135, 136, 137, 138]
- Item 5: 15 [12, 18, 46, 47, 78, 100, 102, 104, 108, 113, 138, 145, 146, 147, 149]

## 2. Comparison on the same draws (draws where INDI has a verdict for that item; PID scored)

- Item 1: same-draw n=147. INDI-only 0 none. PID-only 0 none. Shared 0 none.
- Item 2: same-draw n=119. INDI-only 33 [3, 10, 12, 28, 34, 36, 41, 59, 65, 72, 74, 82, 88, 90, 92, 94, 99, 100, 102, 104, 108, 109, 118, 119, 121, 126, 132, 133, 134, 138, 142, 144, 146]. PID-only 2 [21, 105]. Shared 1 [107].
  PID fails on draws with no INDI verdict for this item (not in the comparison): 4 [75, 76, 120, 143].
- Item 3: same-draw n=119. INDI-only 1 [123]. PID-only 1 [21]. Shared 0 none.
- Item 4: same-draw n=119. INDI-only 0 none. PID-only 110 [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 41, 42, 44, 45, 46, 47, 49, 51, 52, 53, 54, 55, 57, 59, 60, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 77, 78, 80, 81, 82, 83, 84, 85, 88, 89, 90, 92, 93, 94, 95, 97, 99, 101, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 115, 118, 119, 121, 122, 123, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 141, 142, 144, 145, 146, 147, 149]. Shared 9 [96, 100, 102, 114, 116, 135, 136, 137, 138].
  PID fails on draws with no INDI verdict for this item (not in the comparison): 31 [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 75, 76, 79, 86, 87, 91, 98, 103, 117, 120, 124, 139, 140, 143, 148].
- Item 5: same-draw n=119. INDI-only 14 [12, 18, 46, 47, 78, 100, 102, 104, 108, 113, 138, 145, 146, 149]. PID-only 0 none. Shared 1 [147].
  PID fails on draws with no INDI verdict for this item (not in the comparison): 2 [76, 143].

Item 4 note: the 31 excluded draws are the 28 INDI early-exit draws (NR for items 2-5) plus 75, 76, 143 (INDI unscored).

## 3. PID on draws 75, 76, 143 (INDI rc 1 there: INDI entry refused)
- `status_pid.txt`: rc 0 for 75, 76, 143 (run window 75: 06:01:57Z-06:04:41Z; 76: 06:04:41Z-06:07:26Z; 143: 09:09:01Z-09:11:48Z).
- PID per-draw scores, items 1-5 (P/F/NR): 75 = P F P F P; 76 = P F P F F; 143 = P F P F F. Key 1 and key 2 agree on all three.
- So PID flew and scored all three normally, as part of the 150 scored.

## 4. Invalid / NOT-COMPUTED / error rows in the PID summary
- None. The PID summary lists 0 missing/unscored draws and 0 early-exit draws; every cell is P or F; no NOT-COMPUTED, INVALID or error token found. `status_pid.txt` has 150 rows, all rc 0, then DONE.
- For reference, the INDI summary has 112 NR cells (28 early-exit draws, items 2-5) and 3 unscored draws (75, 76, 143).

## Not verified
- Counts are hand-parsed from the per-draw tables of the two summaries by script; no run json, log or scorer output re-opened.
- The INDI summary header reads "150 scored of 150 draws" but its tally lists 75, 76, 143 as missing; this document uses the per-draw table (147 scored).
- Freeze and scorer version of the PID half vs the INDI half not checked, so differences may reflect scoring-rule or version differences.
- No pass/fail reading or interpretation is made.
