# P9.6.RS re-score summary: G3 items 1-5, PRE vs NEW (T1-T3) rules

Source: RS_B150_PRE.md, RS_B150_NEW.md, RS_PID60_PRE.md, RS_PID60_NEW.md (all rc=0, status ALL DONE 01:56:35 CET).
Counts are failing draws. "Combined" = fail on either key (item-2 key disagreement counts as FAIL, per file rules).
NEW = new rules T1-T3; PRE = --pre-q62 (inferred from the file names and README).

## B150 INDI (150 draws; 29 early-exit draws, items 2-5 not reached)

| item | PRE key1 | PRE key2 | PRE combined | NEW key1 | NEW key2 | NEW combined | key agree PRE / NEW |
|---|---|---|---|---|---|---|---|
| 1 | 4 | 4 | 4 | 4 | 4 | 4 | yes / yes |
| 2 | 18 | 15 | 19 | 13 | 13 | 13 | no (5 draws) / yes |
| 3 | 0 | 0 | 0 | 0 | 0 | 0 | yes / yes |
| 4 | 19 | 19 | 19 | 19 | 19 | 19 | yes / yes |
| 5 | 21 | 21 | 21 | 17 | 17 | 17 | yes / yes |

Item-2 key disagreements under PRE: draws 10 (key1 P, key2 F), 34, 74, 82, 88 (key1 F, key2 P).
Item 2 draws whose verdict changed PRE -> NEW:
- key1: 3 F->P, 10 P->F, 75 F->P, 82 F->P, 88 F->P, 107 F->P, 143 F->P
- key2: 3 F->P, 34 P->F, 74 P->F, 75 F->P, 107 F->P, 143 F->P
Item 5 draws whose verdict changed PRE -> NEW (both keys): 26, 49, 96, 123 (all F->P).
Items 1, 3, 4: no verdict changes.

## PID60 (60 draws; no early-exit draws)

| item | PRE key1 | PRE key2 | PRE combined | NEW key1 | NEW key2 | NEW combined | key agree PRE / NEW |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 | 0 | yes / yes |
| 2 | 1 | 0 | 1 | 0 | 0 | 0 | no (draw 21) / yes |
| 3 | 1 | 1 | 1 | 1 | 1 | 1 | yes / yes |
| 4 | 60 | 60 | 60 | 60 | 60 | 60 | yes / yes |
| 5 | 0 | 0 | 0 | 0 | 0 | 0 | yes / yes |

Item 2 draw whose verdict changed PRE -> NEW: 21 (key1 F->P; key2 already P).
Item 3 failing draw in both rules and both keys: 44.

## Key disagreements (PRE only; none under NEW)
- B150 item 2: draw 10 (key1 P, key2 F); draw 34 (key1 F, key2 P); draw 74 (key1 F, key2 P); draw 82 (key1 F, key2 P); draw 88 (key1 F, key2 P).
- PID60 item 2: draw 21 (key1 F, key2 P).

## Notes
- PID60 item 4 fails in all 60 draws under both keys and both rules. Not investigated here; reported as the file shows it.
- Draws 58, 70, 103, 140 (B150 item 1) fail under both rules; they are also early-exit draws.
