# G3b (be1ef261), item 4 under the Q35 C guard (facts, as ../g3/ITEM4_Q35C.md)

Guard (GATES.md, D-OWNER-Q35 / Q62 item 4 A): a draw where PID also fails item 4 is a test defect, reported for both
stacks and not counted against INDI, ONLY IF INDI's value is not worse than PID's.
Limits: horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m. Both stacks fail on horizontal only. "Value" = horizontal RMS.

| draw | INDI key 2 = key 1 (m) | PID (m) | vert INDI / PID (m) | horiz INDI worse? | outcome | first batch | v4 | faults in draw |
|---|---|---|---|---|---|---|---|---|
| 22 | 0.503 | 0.819 | 0.079 / 0.052 | no | not counted | 0.511 F | 0.340 P | frozen |
| 41 | 0.564 | 0.812 | 0.052 / 0.040 | no | not counted | 0.576 F | 0.425 P | - |
| 89 | 0.550 | 0.786 | 0.054 / 0.058 | no | not counted | 0.542 F | 0.424 P | - |
| 114 | 0.580 | 0.810 | 0.076 / 0.039 | no | not counted | 0.576 F | 0.492 P | frozen, dropout |
| 116 | 0.501 | 0.817 | 0.055 / 0.051 | no | not counted | 0.494 P | 0.498 P | dropout |
| 118 | 0.577 | 0.823 | 0.059 / 0.092 | no | not counted | 0.580 F | 0.500 P | - |
| 125 | 0.518 | 0.754 | 0.049 / 0.067 | no | not counted | 0.515 F | 0.359 P | - |
| 135 | 0.571 | 0.829 | 0.030 / 0.058 | no | not counted | 0.549 F | 0.538 F | frozen |
| 136 | 0.547 | 0.839 | 0.079 / 0.047 | no | not counted | 0.537 F | 0.567 F | - |
| 137 | 0.548 | 0.826 | 0.034 / 0.063 | no | not counted | 0.543 F | 0.531 F | - |
| 138 | 0.563 | 0.840 | 0.032 / 0.046 | no | not counted | 0.554 F | 0.545 F | frozen |

## Result
- INDI item-4 fails: 11 raw (key 1 = key 2 on every draw), 11 shared with PID, 11 not counted, **0 counted** against INDI.
- Vertical RMS: INDI higher than PID on 22, 41, 114, 116, 136 (all within 0.3 m), lower on the other six.
- PID reference: build/g3p6/p98_pid/checks key 2 (results/p98_refly/SCORES_PID.md, PID fails item 4 on 150/150).
  sampler_seed equal on all 150 draws.
- First batch had 13: 15, 87, 139 are now rpm-loss early exits (NOT REACHED); 116 is new (0.494 -> 0.501).

## Not verified / limits
- Metric choice (horizontal) follows the precedent. One flight per stack and draw; PID not re-flown.
- Draws 75, 76, 93, 143 have no INDI score (RC1.md).
