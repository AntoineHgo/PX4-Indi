# G3 B150 INDI re-fly on ac424d5c20 (47b8d27a): rc 1 draws 75, 76, 143

status.txt: 147 rc 0, 3 rc 1. 150 run jsons (none missing), all with binary_sha256 47b8d27a. Loop log: build/p17_refly_chain.out.

## 75, 76, 143: INDI entry refused, as on v5 (../../p16_refly/g3b/RC1.md)
- Log lines 1258-1259 (075), 1266-1267 (076), 2242-2243 (143): `INDI DO_SET_MODE ack False`, then
  `FAILED RunError: wall timeout (30s) in phase 'indi_entry'`. No other `ack False` or `FAILED` line in the file.
- run json: exit_status failed, same error. nav_state 4, 17, 4, 2 on all three: INDI (23) never entered. Before the event segment.

| draw | ack 176 (ulg s) | peak rate 2 s before the refusal, p / q / r (rad/s) | v5 p / q / r | tilt max (deg) |
|---|---|---|---|---|
| 75 | 0 at 29.63, 1 at 41.65 | 3.06 / 0.29 / 0.08 | 3.07 / 0.30 / 0.08 | 2.7 |
| 76 | 0 at 31.62, 1 at 43.63 | 0.03 / 6.28 / 0.01 | 0.03 / 6.27 / 0.01 | 5.4 |
| 143 | 0 at 31.53, 1 at 43.54 | 1.22 / 4.38 / 0.27 | 1.20 / 4.38 / 0.27 | 4.0 |

Ack result 1 = TEMPORARILY_REJECTED. No NaN in the rates; not landed at log end. Script: `../score_scripts/g3_rc1.py`.
Draw 93 (wall timeout in landing on v5) flew with rc 0 here.

## Not verified
- Refusal reason not decoded (all three exceed the 1 rad/s entry bound). Rate oscillation not analysed.
- Horizontal deviation, height range and ground contact of these three not recomputed.
