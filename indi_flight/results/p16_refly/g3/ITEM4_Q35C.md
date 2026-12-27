# G3 re-fly on freeze 4d47c8d3, item 4 under the Q35 C guard (facts, as results/p12_refly/g3_q67/ITEM4_Q35C.md)

Guard (GATES.md line 769, D-OWNER-Q35 / Q62 item 4 A): a draw where PID also fails item 4 is a test defect, reported
for both stacks and not counted against INDI, ONLY IF INDI's value is not worse than PID's.
Limits: horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m. Both stacks fail on horizontal only. "Value" = horizontal RMS.

| draw | INDI key2 (m) | INDI key1 (m) | PID (m) | vert INDI/PID (m) | INDI worse? | outcome | v4 horiz | eRPM |
|---|---|---|---|---|---|---|---|---|
| 15 | 0.544 | 0.544 | 0.851 | 0.033 / 0.049 | no | not counted | NOT REACHED | loss, undetected |
| 22 | 0.511 | 0.511 | 0.819 | 0.048 / 0.052 | no | not counted | 0.340 P | - |
| 41 | 0.576 | 0.576 | 0.812 | 0.067 / 0.040 | no | not counted | 0.425 P | - |
| 87 | 0.523 | 0.523 | 0.823 | 0.031 / 0.062 | no | not counted | NOT REACHED | loss, undetected |
| 89 | 0.542 | 0.542 | 0.786 | 0.047 / 0.058 | no | not counted | 0.424 P | - |
| 114 | 0.576 | 0.576 | 0.810 | 0.033 / 0.039 | no | not counted | 0.492 P | failed frames |
| 118 | 0.580 | 0.580 | 0.823 | 0.036 / 0.092 | no | not counted | 0.500 P | - |
| 125 | 0.515 | 0.515 | 0.754 | 0.043 / 0.067 | no | not counted | 0.359 P | - |
| 135 | 0.549 | 0.549 | 0.829 | 0.085 / 0.058 | no | not counted | 0.538 F | - |
| 136 | 0.537 | 0.537 | 0.839 | 0.028 / 0.047 | no | not counted | 0.567 F | - |
| 137 | 0.543 | 0.543 | 0.826 | 0.028 / 0.063 | no | not counted | 0.531 F | - |
| 138 | 0.554 | 0.554 | 0.840 | 0.058 / 0.046 | no | not counted | 0.545 F | - |
| 139 | 0.533 | 0.533 | 0.857 | 0.044 / 0.073 | no | not counted | NOT REACHED | loss, undetected |

## Result
- INDI item-4 fails: 13 raw (key 1 = key 2), 13 shared with PID, 13 not counted, **0 counted** against INDI.
- PID reference: results/p98_refly (PID fails item 4 on 150/150); values from build/g3p6/p98_pid/checks key 2.
  Same sampler_seed on all 150 draws (checked).
- v4 had 4 raw fails (135-138), 0 counted. Now also: 22, 41, 89, 114, 118, 125 (passed on v4) and 15, 87, 139
  (NOT REACHED on v4).

## Flags
- Metric choice (horizontal) as in the precedent. INDI vertical RMS is higher than PID on some draws; all pass it.
- "eRPM" column: see SCORES_INDI.md, "Simulated eRPM loss is not detected". One flight per stack and draw.
- Draws 75, 76, 143 have no INDI score (RC1.md).
