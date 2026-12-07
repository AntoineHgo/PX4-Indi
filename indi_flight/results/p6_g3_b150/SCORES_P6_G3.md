# P6 G3 scores: B150 (INDI, 150 draws) and PID60 (stock PID, same draws 0-59)

Source: `TALLY_FINAL.md` (made by `bench/g3p6_final_score.sh all build/g3p6/final_partial`, exit 0; 150/150 B150 and 60/60 PID60
draws scored on both keys, 0 missing). Rules in the script: key 1 with `--skip-nav-change`; early-exit draws (rpm fault -> stock
modes) scored by the exit wrappers, item 1 only, items 2-5 NR (not reached, neither pass nor fail); item-2 key disagreement = FAIL;
chatter is not item 2. No cause search and no new analysis here. All 29 early-exit B150 logs are now `.ulg.zst` (150/150 compressed).

## Pass rule and sources
- GATES.md 337-338 (`### 3. G3 Robustness campaign`, "Campaign pass"): 0 LOC, 0 sustained oscillation, items 3-6 met in every valid run.
- GATES.md 782-783 (Owner amendment S208, Q27 item 5): no quota; every item 3-6 miss in a valid run is a failure.
- GATES.md 340 ("Reported, not pass: ... PID on 60 of the same seeds") and MODE_GATE_AMENDMENTS.md G3 rows (lines 25-45): item 1 KEEP
  (no LOC, ground-contact rule), item 2 KEEP, item 3 AMEND (horizontal/altitude only), item 4 KEEP with PID guard (Q35),
  item 5 AMEND (position reference only), item 6 DROPPED; "PID reported on 60 seeds" KEEP (line 41-42 area, last G3 row).
- PLAN.tsv 47-48: P6.G3.B150 = items 1-5, 150 runs; P6.G3.PID60 = reported, not a pass condition.
- Reading used: any failing item in any valid run fails the row (zero tolerance, no quota).

## INDI B150 (150 draws; 29 early exit)
| item | key1 P/F | key2 P/F | NR | combined P/F | failing draws (either key) |
|---|---|---|---|---|---|
| 1 no LOC | 146/4 | 146/4 | 0 | 146/4 | 58, 70, 103, 140 (all four are early-exit draws) |
| 2 no oscillation | 103/18 | 106/15 | 29 | 102/19 | 3, 10, 30, 34, 65, 74, 75, 82, 88, 90, 92, 104, 107, 114, 123, 138, 142, 143, 146 |
| 3 steady state | 121/0 | 121/0 | 29 | 121/0 | none |
| 4 tracking | 102/19 | 102/19 | 29 | 102/19 | 24, 28, 32, 47, 89, 96, 100, 110, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 146 |
| 5 recovery | 100/21 | 100/21 | 29 | 100/21 | 12, 18, 26, 36, 46, 47, 49, 78, 96, 99, 100, 102, 104, 108, 113, 123, 138, 145, 146, 147, 149 |

- Item 2 key disagreements (counted FAIL): 10 (key 2 only), 34, 74, 82, 88 (key 1 only).
- 52 draws fail at least one item; 73 non-early-exit draws pass everything; 29 early-exit draws: 25 pass item 1, 4 fail it.
- Early-exit draws (29): 8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 76, 79, 86, 87, 91, 98, 103, 117, 120, 124, 139, 140, 148.
- Item 1 draws 103 and 140 are not in the earlier known list (058, 070); not investigated here.

## INDI failures on draws 0-59 versus PID60 on the same draw
| item | INDI-failing draws 0-59 | PID60 on those draws | class |
|---|---|---|---|
| 1 | 58 | pass | INDI-only |
| 2 | 3, 10, 30, 34 | pass (all) | INDI-only |
| 3 | none | - | - |
| 4 | 24, 28, 32, 47 | fail (PID fails item 4 on all 60: known PID guard) | shared |
| 5 | 12, 18, 26, 36, 46, 47, 49 | pass (all) | INDI-only |
- INDI draws 65, 70, 74-147 failures have no PID60 counterpart (PID60 covers draws 0-59 only). Draw 70 (PID passes at 38.5 deg
  per the brief; PID60 does not contain draw 70).
- PID-only fails (INDI passes the same draw): item 2 draw 21 (key 1 only), item 3 draw 44.

## PID60 (reference, reported)
| item | key1 P/F | key2 P/F | combined F | failing draws |
|---|---|---|---|---|
| 1 | 60/0 | 60/0 | 0 | none |
| 2 | 59/1 | 60/0 | 1 | 21 (key disagreement) |
| 3 | 59/1 | 59/1 | 1 | 44 |
| 4 | 0/60 | 0/60 | 60 | all (known PID guard) |
| 5 | 60/0 | 60/0 | 0 | none |
No PID early exits.

## Item 2 land-entry lines skipped by the nav-change skip
`ITEM2_KEYS_S395.md` recomputed the skipped windows for B150 draws 10, 17, 21, 34, 35, 45, 55, 59, 60, 74 and PID60 draws 13, 19,
21, 22 (table there; INDI draw 21 has 10-48 dps 11 Hz land-entry lines, PID 21 also 11 Hz lines). It does NOT cover any other draw:
all B150 draws except those ten (incl. 75-147 and the late fails 88, 90, 92, 104, 107, 114, 123, 138, 142, 143, 146) and all other
PID60 draws have their skipped land-entry lines untabled. That document predates the final rescore (draws 75-149 were not yet scored).

## Verdicts
- **P6.G3.B150: NOT PASSED.** Items 1 (4 draws: 58, 70, 103, 140), 2 (19), 4 (19) and 5 (21) fail; item 3 passes (0/121). 52 of 150 draws fail at least one item.
- **P6.G3.PID60: reference, reported (not a pass condition).** Item 1 0, item 2 1, item 3 1, item 4 60 (known guard), item 5 0 failing draws.

## Unverified
- Item 2 key-disagreement draws (10, 34, 74, 82, 88) counted as FAIL by rule, not adjudicated.
- Land-entry skipped lines for the draws listed above are not tabled.
