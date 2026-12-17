# G3 B150 INDI re-fly on 84a82071: rc 1 draws 75, 76, 143

Class for all three: INDI mode entry refused by the vehicle (DO_SET_MODE ack result 1, TEMPORARILY_REJECTED), surfaced by the harness as RunError after the 30 s wall timeout in phase 'indi_entry'. Same as on ba446c3a (../p98_refly/RC1_75_76_143.md): same three draws. Not a crash, not a loss of control.

Timing: sim abort at 84.84 / 86.54 / 86.44 s (loop out); status.txt rows for 75, 76, 143 are rc 1 (end times 00:50:03Z, 00:51:34Z, 03:42:47Z, about 91 s apart on 75-76).

Evidence:
- build/q67_b150_loop.out lines 1084-1085 (075), 1092-1093 (076), 2068-2069 (143): `INDI DO_SET_MODE ack False` at sim_t 54.83 / 56.53 / 56.44, then `FAILED RunError: wall timeout (30s) in phase 'indi_entry'` at sim_t 84.84 / 86.54 / 86.44. Grep finds `ack False` only on these three draws; 413 lines `ack True` elsewhere.
- ulg vehicle_command_ack (ulog2csv, command 176), ulg time base equals sim time here: 075 result 0 at 42.83 s (earlier mode change) then result 1 at 54.84 s; 076 result 0 at 44.52, result 1 at 56.54; 143 result 0 at 44.43, result 1 at 56.45. Result 1 = MAV_RESULT_TEMPORARILY_REJECTED.
- vehicle_status: nav_state set {2, 4, 17} on all three, last sample 84.84 / 86.54 / 86.45 s; no INDI nav_state (23) reached (draw 74 on ba446c3a reached 23).
- Body rate in the 2 s before the rejected command (vehicle_angular_velocity, |omega|): 075 0.09-3.09 rad/s (1.05 at command); 076 0.02-6.26 (6.13 at command); 143 1.12-4.38 (1.44 at command). The entry rate bound is 1 rad/s (kMaxEntryRate_rad_s, McIndiControl.cpp entryAllowedAtAttitudeAndRate, per p98 RC1 note); all three exceed it within that window and at the command.
- Scorer: build/q67_score/b150/checks/run_075_lhs.key1.txt etc. have no scored json (no INDI hold window); summary rows `-`.

Same draws as ba446c3a (75, 76, 143): the refusal is repeatable and draw-bound, not a one-off CPU effect.

Not verified:
- Cause of the 0.1-6 rad/s body-rate activity while holding POSCTL on these draws (not analysed; same open point as p98 RC1).
- The link between the rate bound and the rejection is by the p98 code reading and the rate values above; the arming_check_reply and event arguments were not decoded here (event ids appear with arg0 = 0 in this log, not the arg0 = 6 pattern noted in p98, so the p98 event reading was not reproduced).
- Not re-flown (no flying in this task); the three draws stay unscored.
