# G3 P6 final-score tally (g3p6_final_score.sh)

Rules: key 1 re-scored with --skip-nav-change; early-exit draws (run.json g3_timeline.early_exit) scored by the two exit wrappers
(item 1 only, items 2-5 NOT REACHED, counted neither pass nor fail); item-2 key disagreement counts as FAIL. Chatter is not item 2.

## pid60: 60 scored of 60 draws with a run json

| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |
|---|---|---|---|---|---|---|
| 1 | 60/0 | 60/0 | 0 | - | - | - |
| 2 | 59/1 | 60/0 | 1 | [21] | - | [21] |
| 3 | 59/1 | 59/1 | 1 | [44] | [44] | - |
| 4 | 0/60 | 0/60 | 60 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59] | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59] | - |
| 5 | 60/0 | 60/0 | 0 | - | - | - |

- draws with any item fail on either key (items 1-6 as the tally): 60: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59]
- draws with no fail on either key, not early exit: 0
- early-exit draws (0): []
- missing/unscored draws (0): []

Per-draw (items 1-5, P/F/NR):

| draw | key1 | key2 | agree |
|---|---|---|---|
| 0 | P P P F P | P P P F P | yyyyy |
| 1 | P P P F P | P P P F P | yyyyy |
| 2 | P P P F P | P P P F P | yyyyy |
| 3 | P P P F P | P P P F P | yyyyy |
| 4 | P P P F P | P P P F P | yyyyy |
| 5 | P P P F P | P P P F P | yyyyy |
| 6 | P P P F P | P P P F P | yyyyy |
| 7 | P P P F P | P P P F P | yyyyy |
| 8 | P P P F P | P P P F P | yyyyy |
| 9 | P P P F P | P P P F P | yyyyy |
| 10 | P P P F P | P P P F P | yyyyy |
| 11 | P P P F P | P P P F P | yyyyy |
| 12 | P P P F P | P P P F P | yyyyy |
| 13 | P P P F P | P P P F P | yyyyy |
| 14 | P P P F P | P P P F P | yyyyy |
| 15 | P P P F P | P P P F P | yyyyy |
| 16 | P P P F P | P P P F P | yyyyy |
| 17 | P P P F P | P P P F P | yyyyy |
| 18 | P P P F P | P P P F P | yyyyy |
| 19 | P P P F P | P P P F P | yyyyy |
| 20 | P P P F P | P P P F P | yyyyy |
| 21 | P F P F P | P P P F P | yNyyy |
| 22 | P P P F P | P P P F P | yyyyy |
| 23 | P P P F P | P P P F P | yyyyy |
| 24 | P P P F P | P P P F P | yyyyy |
| 25 | P P P F P | P P P F P | yyyyy |
| 26 | P P P F P | P P P F P | yyyyy |
| 27 | P P P F P | P P P F P | yyyyy |
| 28 | P P P F P | P P P F P | yyyyy |
| 29 | P P P F P | P P P F P | yyyyy |
| 30 | P P P F P | P P P F P | yyyyy |
| 31 | P P P F P | P P P F P | yyyyy |
| 32 | P P P F P | P P P F P | yyyyy |
| 33 | P P P F P | P P P F P | yyyyy |
| 34 | P P P F P | P P P F P | yyyyy |
| 35 | P P P F P | P P P F P | yyyyy |
| 36 | P P P F P | P P P F P | yyyyy |
| 37 | P P P F P | P P P F P | yyyyy |
| 38 | P P P F P | P P P F P | yyyyy |
| 39 | P P P F P | P P P F P | yyyyy |
| 40 | P P P F P | P P P F P | yyyyy |
| 41 | P P P F P | P P P F P | yyyyy |
| 42 | P P P F P | P P P F P | yyyyy |
| 43 | P P P F P | P P P F P | yyyyy |
| 44 | P P F F P | P P F F P | yyyyy |
| 45 | P P P F P | P P P F P | yyyyy |
| 46 | P P P F P | P P P F P | yyyyy |
| 47 | P P P F P | P P P F P | yyyyy |
| 48 | P P P F P | P P P F P | yyyyy |
| 49 | P P P F P | P P P F P | yyyyy |
| 50 | P P P F P | P P P F P | yyyyy |
| 51 | P P P F P | P P P F P | yyyyy |
| 52 | P P P F P | P P P F P | yyyyy |
| 53 | P P P F P | P P P F P | yyyyy |
| 54 | P P P F P | P P P F P | yyyyy |
| 55 | P P P F P | P P P F P | yyyyy |
| 56 | P P P F P | P P P F P | yyyyy |
| 57 | P P P F P | P P P F P | yyyyy |
| 58 | P P P F P | P P P F P | yyyyy |
| 59 | P P P F P | P P P F P | yyyyy |

