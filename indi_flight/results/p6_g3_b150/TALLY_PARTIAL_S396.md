# G3 P6 final-score tally (g3p6_final_score.sh)

Rules: key 1 re-scored with --skip-nav-change; early-exit draws (run.json g3_timeline.early_exit) scored by the two exit wrappers
(item 1 only, items 2-5 NOT REACHED, counted neither pass nor fail); item-2 key disagreement counts as FAIL. Chatter is not item 2.

## b150: 87 scored of 94 draws with a run json

| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |
|---|---|---|---|---|---|---|
| 1 | 85/2 | 85/2 | 2 | [58, 70] | [58, 70] | - |
| 2 | 61/7 | 63/5 | 8 | [3, 30, 34, 65, 74, 75, 82] | [3, 10, 30, 65, 75] | [10, 34, 74, 82] |
| 3 | 68/0 | 68/0 | 0 | - | - | - |
| 4 | 64/4 | 64/4 | 4 | [24, 28, 32, 47] | [24, 28, 32, 47] | - |
| 5 | 60/8 | 60/8 | 8 | [12, 18, 26, 36, 46, 47, 49, 78] | [12, 18, 26, 36, 46, 47, 49, 78] | - |

- draws with any item fail on either key (items 1-6 as the tally): 21: [3, 10, 12, 18, 24, 26, 28, 30, 32, 34, 36, 46, 47, 49, 58, 65, 70, 74, 75, 78, 82]
- draws with no fail on either key, not early exit: 49
- early-exit draws (21): [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 76, 79, 86, 87, 91]
- missing/unscored draws (7): [87, 88, 89, 90, 91, 92, 93]

Per-draw (items 1-5, P/F/NR):

| draw | key1 | key2 | agree |
|---|---|---|---|
| 0 | P P P P P | P P P P P | yyyyy |
| 1 | P P P P P | P P P P P | yyyyy |
| 2 | P P P P P | P P P P P | yyyyy |
| 3 | P F P P P | P F P P P | yyyyy |
| 4 | P P P P P | P P P P P | yyyyy |
| 5 | P P P P P | P P P P P | yyyyy |
| 6 | P P P P P | P P P P P | yyyyy |
| 7 | P P P P P | P P P P P | yyyyy |
| 8 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 9 | P P P P P | P P P P P | yyyyy |
| 10 | P P P P P | P F P P P | yNyyy |
| 11 | P P P P P | P P P P P | yyyyy |
| 12 | P P P P F | P P P P F | yyyyy |
| 13 | P P P P P | P P P P P | yyyyy |
| 14 | P P P P P | P P P P P | yyyyy |
| 15 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 16 | P P P P P | P P P P P | yyyyy |
| 17 | P P P P P | P P P P P | yyyyy |
| 18 | P P P P F | P P P P F | yyyyy |
| 19 | P P P P P | P P P P P | yyyyy |
| 20 | P P P P P | P P P P P | yyyyy |
| 21 | P P P P P | P P P P P | yyyyy |
| 22 | P P P P P | P P P P P | yyyyy |
| 23 | P P P P P | P P P P P | yyyyy |
| 24 | P P P F P | P P P F P | yyyyy |
| 25 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 26 | P P P P F | P P P P F | yyyyy |
| 27 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 28 | P P P F P | P P P F P | yyyyy |
| 29 | P P P P P | P P P P P | yyyyy |
| 30 | P F P P P | P F P P P | yyyyy |
| 31 | P P P P P | P P P P P | yyyyy |
| 32 | P P P F P | P P P F P | yyyyy |
| 33 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 34 | P F P P P | P P P P P | yNyyy |
| 35 | P P P P P | P P P P P | yyyyy |
| 36 | P P P P F | P P P P F | yyyyy |
| 37 | P P P P P | P P P P P | yyyyy |
| 38 | P P P P P | P P P P P | yyyyy |
| 39 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 40 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 41 | P P P P P | P P P P P | yyyyy |
| 42 | P P P P P | P P P P P | yyyyy |
| 43 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 44 | P P P P P | P P P P P | yyyyy |
| 45 | P P P P P | P P P P P | yyyyy |
| 46 | P P P P F | P P P P F | yyyyy |
| 47 | P P P F F | P P P F F | yyyyy |
| 48 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 49 | P P P P F | P P P P F | yyyyy |
| 50 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 51 | P P P P P | P P P P P | yyyyy |
| 52 | P P P P P | P P P P P | yyyyy |
| 53 | P P P P P | P P P P P | yyyyy |
| 54 | P P P P P | P P P P P | yyyyy |
| 55 | P P P P P | P P P P P | yyyyy |
| 56 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 57 | P P P P P | P P P P P | yyyyy |
| 58 | F NR NR NR NR | F NR NR NR NR | yyyyy |
| 59 | P P P P P | P P P P P | yyyyy |
| 60 | P P P P P | P P P P P | yyyyy |
| 61 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 62 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 63 | P P P P P | P P P P P | yyyyy |
| 64 | P P P P P | P P P P P | yyyyy |
| 65 | P F P P P | P F P P P | yyyyy |
| 66 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 67 | P P P P P | P P P P P | yyyyy |
| 68 | P P P P P | P P P P P | yyyyy |
| 69 | P P P P P | P P P P P | yyyyy |
| 70 | F NR NR NR NR | F NR NR NR NR | yyyyy |
| 71 | P P P P P | P P P P P | yyyyy |
| 72 | P P P P P | P P P P P | yyyyy |
| 73 | P P P P P | P P P P P | yyyyy |
| 74 | P F P P P | P P P P P | yNyyy |
| 75 | P F P P P | P F P P P | yyyyy |
| 76 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 77 | P P P P P | P P P P P | yyyyy |
| 78 | P P P P F | P P P P F | yyyyy |
| 79 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 80 | P P P P P | P P P P P | yyyyy |
| 81 | P P P P P | P P P P P | yyyyy |
| 82 | P F P P P | P P P P P | yNyyy |
| 83 | P P P P P | P P P P P | yyyyy |
| 84 | P P P P P | P P P P P | yyyyy |
| 85 | P P P P P | P P P P P | yyyyy |
| 86 | P NR NR NR NR | P NR NR NR NR | yyyyy |

## pid60: 40 scored of 42 draws with a run json

| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |
|---|---|---|---|---|---|---|
| 1 | 40/0 | 40/0 | 0 | - | - | - |
| 2 | 39/1 | 40/0 | 1 | [21] | - | [21] |
| 3 | 40/0 | 40/0 | 0 | - | - | - |
| 4 | 0/40 | 0/40 | 40 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39] | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39] | - |
| 5 | 40/0 | 40/0 | 0 | - | - | - |

- draws with any item fail on either key (items 1-6 as the tally): 40: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39]
- draws with no fail on either key, not early exit: 0
- early-exit draws (0): []
- missing/unscored draws (2): [40, 41]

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

