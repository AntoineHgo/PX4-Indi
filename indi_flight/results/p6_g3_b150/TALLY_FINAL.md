# G3 P6 final-score tally (g3p6_final_score.sh)

Rules: key 1 re-scored with --skip-nav-change; early-exit draws (run.json g3_timeline.early_exit) scored by the two exit wrappers
(item 1 only, items 2-5 NOT REACHED, counted neither pass nor fail); item-2 key disagreement counts as FAIL. Chatter is not item 2.

## b150: 150 scored of 150 draws with a run json

| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |
|---|---|---|---|---|---|---|
| 1 | 146/4 | 146/4 | 4 | [58, 70, 103, 140] | [58, 70, 103, 140] | - |
| 2 | 103/18 | 106/15 | 19 | [3, 30, 34, 65, 74, 75, 82, 88, 90, 92, 104, 107, 114, 123, 138, 142, 143, 146] | [3, 10, 30, 65, 75, 90, 92, 104, 107, 114, 123, 138, 142, 143, 146] | [10, 34, 74, 82, 88] |
| 3 | 121/0 | 121/0 | 0 | - | - | - |
| 4 | 102/19 | 102/19 | 19 | [24, 28, 32, 47, 89, 96, 100, 110, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 146] | [24, 28, 32, 47, 89, 96, 100, 110, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 146] | - |
| 5 | 100/21 | 100/21 | 21 | [12, 18, 26, 36, 46, 47, 49, 78, 96, 99, 100, 102, 104, 108, 113, 123, 138, 145, 146, 147, 149] | [12, 18, 26, 36, 46, 47, 49, 78, 96, 99, 100, 102, 104, 108, 113, 123, 138, 145, 146, 147, 149] | - |

- draws with any item fail on either key (items 1-6 as the tally): 52: [3, 10, 12, 18, 24, 26, 28, 30, 32, 34, 36, 46, 47, 49, 58, 65, 70, 74, 75, 78, 82, 88, 89, 90, 92, 96, 99, 100, 102, 103, 104, 107, 108, 110, 113, 114, 116, 118, 123, 125, 131, 135, 136, 137, 138, 140, 142, 143, 145, 146, 147, 149]
- draws with no fail on either key, not early exit: 73
- early-exit draws (29): [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 76, 79, 86, 87, 91, 98, 103, 117, 120, 124, 139, 140, 148]
- missing/unscored draws (0): []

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
| 87 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 88 | P F P P P | P P P P P | yNyyy |
| 89 | P P P F P | P P P F P | yyyyy |
| 90 | P F P P P | P F P P P | yyyyy |
| 91 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 92 | P F P P P | P F P P P | yyyyy |
| 93 | P P P P P | P P P P P | yyyyy |
| 94 | P P P P P | P P P P P | yyyyy |
| 95 | P P P P P | P P P P P | yyyyy |
| 96 | P P P F F | P P P F F | yyyyy |
| 97 | P P P P P | P P P P P | yyyyy |
| 98 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 99 | P P P P F | P P P P F | yyyyy |
| 100 | P P P F F | P P P F F | yyyyy |
| 101 | P P P P P | P P P P P | yyyyy |
| 102 | P P P P F | P P P P F | yyyyy |
| 103 | F NR NR NR NR | F NR NR NR NR | yyyyy |
| 104 | P F P P F | P F P P F | yyyyy |
| 105 | P P P P P | P P P P P | yyyyy |
| 106 | P P P P P | P P P P P | yyyyy |
| 107 | P F P P P | P F P P P | yyyyy |
| 108 | P P P P F | P P P P F | yyyyy |
| 109 | P P P P P | P P P P P | yyyyy |
| 110 | P P P F P | P P P F P | yyyyy |
| 111 | P P P P P | P P P P P | yyyyy |
| 112 | P P P P P | P P P P P | yyyyy |
| 113 | P P P P F | P P P P F | yyyyy |
| 114 | P F P F P | P F P F P | yyyyy |
| 115 | P P P P P | P P P P P | yyyyy |
| 116 | P P P F P | P P P F P | yyyyy |
| 117 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 118 | P P P F P | P P P F P | yyyyy |
| 119 | P P P P P | P P P P P | yyyyy |
| 120 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 121 | P P P P P | P P P P P | yyyyy |
| 122 | P P P P P | P P P P P | yyyyy |
| 123 | P F P F F | P F P F F | yyyyy |
| 124 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 125 | P P P F P | P P P F P | yyyyy |
| 126 | P P P P P | P P P P P | yyyyy |
| 127 | P P P P P | P P P P P | yyyyy |
| 128 | P P P P P | P P P P P | yyyyy |
| 129 | P P P P P | P P P P P | yyyyy |
| 130 | P P P P P | P P P P P | yyyyy |
| 131 | P P P F P | P P P F P | yyyyy |
| 132 | P P P P P | P P P P P | yyyyy |
| 133 | P P P P P | P P P P P | yyyyy |
| 134 | P P P P P | P P P P P | yyyyy |
| 135 | P P P F P | P P P F P | yyyyy |
| 136 | P P P F P | P P P F P | yyyyy |
| 137 | P P P F P | P P P F P | yyyyy |
| 138 | P F P F F | P F P F F | yyyyy |
| 139 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 140 | F NR NR NR NR | F NR NR NR NR | yyyyy |
| 141 | P P P P P | P P P P P | yyyyy |
| 142 | P F P P P | P F P P P | yyyyy |
| 143 | P F P P P | P F P P P | yyyyy |
| 144 | P P P P P | P P P P P | yyyyy |
| 145 | P P P P F | P P P P F | yyyyy |
| 146 | P F P F F | P F P F F | yyyyy |
| 147 | P P P P F | P P P P F | yyyyy |
| 148 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 149 | P P P P F | P P P P F | yyyyy |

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

