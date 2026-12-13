# G3 re-fly item 4 under the Q35 C guard (facts, applied as written)

Guard text (GATES.md line 769, Q35 C yes, D-OWNER-Q35; applied "as written" by D-OWNER-Q62 item 4 A, DECISIONS.md line 395):
"a row where PID fails item 4 on the same draw and seed is a test defect, reported for both stacks and not counted
against INDI, ONLY IF INDI's value is not worse than PID's; otherwise it counts against INDI."
Limits unchanged (GATES.md line 267): horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m. Both stacks fail on horizontal RMS only.

| draw | INDI horiz RMS (m) | PID horiz RMS (m) | limit | INDI vert / PID vert (m, both pass) | INDI worse than PID? | outcome |
|---|---|---|---|---|---|---|
| 96  | 0.549 | 0.789 | 0.5 | 0.046 / 0.037 | no | not counted |
| 100 | 0.555 | 0.855 | 0.5 | 0.098 / 0.053 | no | not counted |
| 102 | 0.534 | 0.835 | 0.5 | 0.058 / 0.056 | no | not counted |
| 114 | 0.548 | 0.810 | 0.5 | 0.033 / 0.039 | no | not counted |
| 116 | 0.514 | 0.817 | 0.5 | 0.077 / 0.051 | no | not counted |
| 135 | 0.514 | 0.829 | 0.5 | 0.068 / 0.058 | no | not counted |
| 136 | 0.608 | 0.839 | 0.5 | 0.065 / 0.047 | no | not counted |
| 137 | 0.556 | 0.826 | 0.5 | 0.047 / 0.063 | no | not counted |
| 138 | 0.535 | 0.840 | 0.5 | 0.062 / 0.046 | no | not counted |

## Result
- Item-4 INDI fails: 9 raw, 9 shared with PID (PID fails 150 of 150), 9 not counted by the guard, 0 counted against INDI.
- Item-4 count after the guard: 0 counted fails (9 reported for both stacks as test defects). PID has 150 raw fails (reported, not a verdict).
- G3 overall stays NOT PASSED on items 2, 3 and 5 (INDI-specific); item 4 does not change it.

## Flags (unverified or judgement)
- "Value" read as the failing metric, horizontal RMS (INDI lower on all 9, margin 0.21-0.32 m). The guard text does not name a metric.
  On vertical RMS (passing on both stacks, limits not exceeded) INDI is higher than PID on draws 96, 100, 102, 116, 135, 136, 138; if the owner meant
  a combined or vertical comparison, the outcome could differ. Not decided here.
- Values read from key-2 check JSONs (build/g3p6/p98_b150/checks, p98_pid/checks); key-1 files are text only and not read. Score summaries
  state key 1 and key 2 agree on item 4 pass/fail for every draw, but the key-1 RMS numbers were not compared.
- One flight per stack and draw, no spread estimate (as stated in GATES.md line 771). Draws 75, 76, 143 have no INDI score and are outside this table.
