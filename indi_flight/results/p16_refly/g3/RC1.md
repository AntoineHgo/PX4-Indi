# G3 B150 INDI re-fly on 4d47c8d3: rc 1 draws 75, 76, 143

Same cause as v4 (../../p12_refly/g3_q67/RC1.md): DO_SET_MODE (INDI) refused, ack result 1 (TEMPORARILY_REJECTED),
then the harness gives up after 30 s in phase 'indi_entry'. All before the event segment, so before any plant fault.

- build/p16_g3_loop.out lines 1130-1131 (075), 1138-1139 (076), 2136-2137 (143): `ack False`, then
  `FAILED RunError: wall timeout (30s) in phase 'indi_entry'`. No other `ack False` or FAILED line in the file.
- nav_state sequence 4, 17, 4, 2 on all three: INDI (23) never entered.

| draw | ack 176 (ulg s) | rate 2 s before (rad/s) | at command | main axis, last 10 s peak | tilt max | height (m) |
|---|---|---|---|---|---|---|
| 75 | 0 at 43.41, 1 at 55.43 | 0.10-3.11 | 0.10 | roll 3.11 | 2.7 deg | 2.70-2.97 |
| 76 | 0 at 44.19, 1 at 56.20 | 0.02-6.31 | 4.18 | pitch 6.32 | 5.4 deg | 2.59-2.94 |
| 143 | 0 at 44.55, 1 at 56.56 | 1.13-4.41 | 1.82 | pitch 4.41 | 4.0 deg | 2.44-2.91 |

(Tilt and height over the whole airborne span, from sim_ground_truth; height excludes the first 3 s after 1 m.)

## Loss of control
None on these three: tilt <= 5.4 deg, horizontal deviation <= 0.07 m from the median, no ground contact or landed flag
after take-off, no NaN. The logs end in flight when the harness aborts
(85.4 / 86.2 / 86.6 s).
There is a body-rate oscillation in POSCTL (stock controller, before INDI), up to 6.5 rad/s on draw 76. v4 shows
the same ranges (6.30 on 76), so it is draw-bound.

## Not verified
- Cause of the rate oscillation (not analysed; open since p98).
- The refusal is matched to the 1 rad/s entry bound by rate values (all three exceed it in the window); the refusal
  reason is not decoded. Draw 75 is at 0.10 rad/s at the command sample itself, with 3 rad/s in the same window.
