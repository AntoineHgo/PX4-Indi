# G3 re-fly on freeze 84a82071, item 4 under the Q35 C guard (facts, applied as in results/p98_refly/ITEM4_Q35C.md)

Guard (GATES.md line 769, Q35 C yes, D-OWNER-Q35; "as written" per D-OWNER-Q62 item 4 A): "a row where PID fails item 4 on the same draw and seed is a test defect,
reported for both stacks and not counted against INDI, ONLY IF INDI's value is not worse than PID's; otherwise it counts against INDI."
Limits unchanged: horizontal RMS <= 0.5 m, vertical RMS <= 0.3 m. Both stacks fail on horizontal RMS only. "Value" read as the failing metric (horizontal RMS), as in p98.

| draw | INDI horiz RMS key2 (m) | INDI horiz key1 (m) | PID horiz RMS (m) | limit | INDI vert / PID vert (m, both pass) | PID fails item 4 | INDI worse than PID? | outcome |
|---|---|---|---|---|---|---|---|---|
| 135 | 0.538 | 0.538 | 0.829 | 0.5 | 0.082 / 0.058 | yes | no | not counted |
| 136 | 0.567 | 0.567 | 0.839 | 0.5 | 0.062 / 0.047 | yes | no | not counted |
| 137 | 0.531 | 0.531 | 0.826 | 0.5 | 0.031 / 0.063 | yes | no | not counted |
| 138 | 0.545 | 0.545 | 0.840 | 0.5 | 0.040 / 0.046 | yes | no | not counted |

## Result
- Item-4 INDI fails: 4 raw (key 1 = key 2), 4 not shared with PID, 4 not counted by the guard, 0 counted against INDI.
- PID reference: results/p98_refly (PID, 150 of 150 fail item 4; same draws, same sampler seeds, checked on draw 96; PID stack unchanged, so reused). PID values read from build/g3p6/p98_pid/checks key-2 JSON.
- ba446c3a had 9 raw item-4 fails (96, 100, 102, 114, 116, 135-138), all not counted. Now 96, 100, 102, 114, 116 pass; 135-138 still fail.

## Flags
- Metric choice as in p98 (horizontal). On vertical RMS INDI is higher than PID on some of these draws (see table); both pass the vertical limit.
- Values for draws 135-138 are key 2 (key 1 horizontal value listed; identical to 7 digits). One flight per stack and draw, no spread estimate.
- Draws 75, 76, 143 have no INDI score (RC1.md).
