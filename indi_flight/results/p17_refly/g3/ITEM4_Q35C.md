# G3 re-fly on ac424d5c20 (47b8d27a), item 4 under the Q35 C guard (facts, as ../../p16_refly/g3b/ITEM4_Q35C.md)

Guard (GATES.md, D-OWNER-Q35 / Q62 item 4 A): a draw where PID also fails item 4 is a test defect, reported for both
stacks and not counted against INDI, ONLY IF INDI's value is not worse than PID's.
Limits: horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m. Both stacks fail on horizontal only. "Value" = horizontal RMS.

| draw | INDI key 2 = key 1 (m) | PID (m) | vert INDI / PID (m) | horiz INDI worse? | outcome | v5 | v4 | faults in draw |
|---|---|---|---|---|---|---|---|---|
| 22 | 0.518 | 0.819 | 0.041 / 0.052 | no | not counted | 0.503 F | 0.340 P | frozen |
| 41 | 0.570 | 0.812 | 0.044 / 0.040 | no | not counted | 0.564 F | 0.425 P | - |
| 89 | 0.574 | 0.786 | 0.041 / 0.058 | no | not counted | 0.550 F | 0.424 P | - |
| 114 | 0.601 | 0.810 | 0.040 / 0.039 | no | not counted | 0.580 F | 0.492 P | frozen, dropout |
| 116 | 0.512 | 0.817 | 0.071 / 0.051 | no | not counted | 0.501 F | 0.498 P | dropout |
| 118 | 0.591 | 0.823 | 0.050 / 0.092 | no | not counted | 0.577 F | 0.500 P | - |
| 125 | 0.545 | 0.754 | 0.044 / 0.067 | no | not counted | 0.518 F | 0.359 P | - |
| 135 | 0.599 | 0.829 | 0.077 / 0.058 | no | not counted | 0.571 F | 0.538 F | frozen |
| 136 | 0.543 | 0.839 | 0.032 / 0.047 | no | not counted | 0.547 F | 0.567 F | - |
| 137 | 0.562 | 0.826 | 0.040 / 0.063 | no | not counted | 0.548 F | 0.531 F | - |
| 138 | 0.560 | 0.840 | 0.034 / 0.046 | no | not counted | 0.563 F | 0.545 F | frozen |

## Result
- INDI item-4 fails: 11 raw (key 1 = key 2 on every draw), 11 shared with PID, 11 not counted, **0 counted** against INDI.
- Vertical RMS: INDI higher than PID on 41, 114, 116, 135 (all within 0.3 m), lower on the other seven.
- PID reference: build/g3p6/p98_pid/checks key 2 (PID fails item 4 on 150/150). sampler_seed equal on all 150 draws.
- Same 11 draws as v5. Horizontal value higher than v5 on 9, lower on 136 and 138.

## Not verified / limits
- Metric choice (horizontal) follows the precedent. One flight per stack and draw; PID not re-flown.
- Draws 75, 76, 143 have no INDI score (RC1.md).
