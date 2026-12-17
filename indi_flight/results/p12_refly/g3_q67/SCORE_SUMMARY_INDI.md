# G3 P6 final-score tally (g3p6_final_score.sh)

Rules: key 1 re-scored with --skip-nav-change; early-exit draws (run.json g3_timeline.early_exit) scored by the two exit wrappers
(item 1 only, items 2-5 NOT REACHED, counted neither pass nor fail); item-2 key disagreement counts as FAIL. Chatter is not item 2.

## b150: 150 scored of 150 draws with a run json

| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |
|---|---|---|---|---|---|---|
| 1 | 147/0 | 147/0 | 0 | - | - | - |
| 2 | 110/9 | 110/9 | 9 | [13, 30, 34, 55, 74, 82, 88, 92, 102] | [13, 30, 34, 55, 74, 82, 88, 92, 102] | - |
| 3 | 119/0 | 119/0 | 0 | - | - | - |
| 4 | 115/4 | 115/4 | 4 | [135, 136, 137, 138] | [135, 136, 137, 138] | - |
| 5 | 107/12 | 107/12 | 12 | [12, 46, 47, 54, 100, 102, 108, 138, 145, 146, 147, 149] | [12, 46, 47, 54, 100, 102, 108, 138, 145, 146, 147, 149] | - |

- draws with any item fail on either key (items 1-6 as the tally): 23: [12, 13, 30, 34, 46, 47, 54, 55, 74, 82, 88, 92, 100, 102, 108, 135, 136, 137, 138, 145, 146, 147, 149]
- draws with no fail on either key, not early exit: 96
- early-exit draws (28): [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 79, 86, 87, 91, 98, 103, 117, 120, 124, 139, 140, 148]
- missing/unscored draws (3): [75, 76, 143]

Per-draw (items 1-5, P/F/NR):

| draw | key1 | key2 | agree |
|---|---|---|---|
| 0 | P P P P P | P P P P P | yyyyy |
| 1 | P P P P P | P P P P P | yyyyy |
| 2 | P P P P P | P P P P P | yyyyy |
| 3 | P P P P P | P P P P P | yyyyy |
| 4 | P P P P P | P P P P P | yyyyy |
| 5 | P P P P P | P P P P P | yyyyy |
| 6 | P P P P P | P P P P P | yyyyy |
| 7 | P P P P P | P P P P P | yyyyy |
| 8 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 9 | P P P P P | P P P P P | yyyyy |
| 10 | P P P P P | P P P P P | yyyyy |
| 11 | P P P P P | P P P P P | yyyyy |
| 12 | P P P P F | P P P P F | yyyyy |
| 13 | P F P P P | P F P P P | yyyyy |
| 14 | P P P P P | P P P P P | yyyyy |
| 15 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 16 | P P P P P | P P P P P | yyyyy |
| 17 | P P P P P | P P P P P | yyyyy |
| 18 | P P P P P | P P P P P | yyyyy |
| 19 | P P P P P | P P P P P | yyyyy |
| 20 | P P P P P | P P P P P | yyyyy |
| 21 | P P P P P | P P P P P | yyyyy |
| 22 | P P P P P | P P P P P | yyyyy |
| 23 | P P P P P | P P P P P | yyyyy |
| 24 | P P P P P | P P P P P | yyyyy |
| 25 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 26 | P P P P P | P P P P P | yyyyy |
| 27 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 28 | P P P P P | P P P P P | yyyyy |
| 29 | P P P P P | P P P P P | yyyyy |
| 30 | P F P P P | P F P P P | yyyyy |
| 31 | P P P P P | P P P P P | yyyyy |
| 32 | P P P P P | P P P P P | yyyyy |
| 33 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 34 | P F P P P | P F P P P | yyyyy |
| 35 | P P P P P | P P P P P | yyyyy |
| 36 | P P P P P | P P P P P | yyyyy |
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
| 47 | P P P P F | P P P P F | yyyyy |
| 48 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 49 | P P P P P | P P P P P | yyyyy |
| 50 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 51 | P P P P P | P P P P P | yyyyy |
| 52 | P P P P P | P P P P P | yyyyy |
| 53 | P P P P P | P P P P P | yyyyy |
| 54 | P P P P F | P P P P F | yyyyy |
| 55 | P F P P P | P F P P P | yyyyy |
| 56 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 57 | P P P P P | P P P P P | yyyyy |
| 58 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 59 | P P P P P | P P P P P | yyyyy |
| 60 | P P P P P | P P P P P | yyyyy |
| 61 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 62 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 63 | P P P P P | P P P P P | yyyyy |
| 64 | P P P P P | P P P P P | yyyyy |
| 65 | P P P P P | P P P P P | yyyyy |
| 66 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 67 | P P P P P | P P P P P | yyyyy |
| 68 | P P P P P | P P P P P | yyyyy |
| 69 | P P P P P | P P P P P | yyyyy |
| 70 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 71 | P P P P P | P P P P P | yyyyy |
| 72 | P P P P P | P P P P P | yyyyy |
| 73 | P P P P P | P P P P P | yyyyy |
| 74 | P F P P P | P F P P P | yyyyy |
| 75 | - | - - - - - | ----- |
| 76 | - | - - - - - | ----- |
| 77 | P P P P P | P P P P P | yyyyy |
| 78 | P P P P P | P P P P P | yyyyy |
| 79 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 80 | P P P P P | P P P P P | yyyyy |
| 81 | P P P P P | P P P P P | yyyyy |
| 82 | P F P P P | P F P P P | yyyyy |
| 83 | P P P P P | P P P P P | yyyyy |
| 84 | P P P P P | P P P P P | yyyyy |
| 85 | P P P P P | P P P P P | yyyyy |
| 86 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 87 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 88 | P F P P P | P F P P P | yyyyy |
| 89 | P P P P P | P P P P P | yyyyy |
| 90 | P P P P P | P P P P P | yyyyy |
| 91 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 92 | P F P P P | P F P P P | yyyyy |
| 93 | P P P P P | P P P P P | yyyyy |
| 94 | P P P P P | P P P P P | yyyyy |
| 95 | P P P P P | P P P P P | yyyyy |
| 96 | P P P P P | P P P P P | yyyyy |
| 97 | P P P P P | P P P P P | yyyyy |
| 98 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 99 | P P P P P | P P P P P | yyyyy |
| 100 | P P P P F | P P P P F | yyyyy |
| 101 | P P P P P | P P P P P | yyyyy |
| 102 | P F P P F | P F P P F | yyyyy |
| 103 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 104 | P P P P P | P P P P P | yyyyy |
| 105 | P P P P P | P P P P P | yyyyy |
| 106 | P P P P P | P P P P P | yyyyy |
| 107 | P P P P P | P P P P P | yyyyy |
| 108 | P P P P F | P P P P F | yyyyy |
| 109 | P P P P P | P P P P P | yyyyy |
| 110 | P P P P P | P P P P P | yyyyy |
| 111 | P P P P P | P P P P P | yyyyy |
| 112 | P P P P P | P P P P P | yyyyy |
| 113 | P P P P P | P P P P P | yyyyy |
| 114 | P P P P P | P P P P P | yyyyy |
| 115 | P P P P P | P P P P P | yyyyy |
| 116 | P P P P P | P P P P P | yyyyy |
| 117 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 118 | P P P P P | P P P P P | yyyyy |
| 119 | P P P P P | P P P P P | yyyyy |
| 120 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 121 | P P P P P | P P P P P | yyyyy |
| 122 | P P P P P | P P P P P | yyyyy |
| 123 | P P P P P | P P P P P | yyyyy |
| 124 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 125 | P P P P P | P P P P P | yyyyy |
| 126 | P P P P P | P P P P P | yyyyy |
| 127 | P P P P P | P P P P P | yyyyy |
| 128 | P P P P P | P P P P P | yyyyy |
| 129 | P P P P P | P P P P P | yyyyy |
| 130 | P P P P P | P P P P P | yyyyy |
| 131 | P P P P P | P P P P P | yyyyy |
| 132 | P P P P P | P P P P P | yyyyy |
| 133 | P P P P P | P P P P P | yyyyy |
| 134 | P P P P P | P P P P P | yyyyy |
| 135 | P P P F P | P P P F P | yyyyy |
| 136 | P P P F P | P P P F P | yyyyy |
| 137 | P P P F P | P P P F P | yyyyy |
| 138 | P P P F F | P P P F F | yyyyy |
| 139 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 140 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 141 | P P P P P | P P P P P | yyyyy |
| 142 | P P P P P | P P P P P | yyyyy |
| 143 | - | - - - - - | ----- |
| 144 | P P P P P | P P P P P | yyyyy |
| 145 | P P P P F | P P P P F | yyyyy |
| 146 | P P P P F | P P P P F | yyyyy |
| 147 | P P P P F | P P P P F | yyyyy |
| 148 | P NR NR NR NR | P NR NR NR NR | yyyyy |
| 149 | P P P P F | P P P P F | yyyyy |

