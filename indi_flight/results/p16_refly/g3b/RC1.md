# G3b B150 INDI re-fly on 4d47c8d3 + sim fix 7e34cc404b (binary be1ef261): rc 1 draws 75, 76, 93, 143

status.txt: 146 rc 0, 4 rc 1. Loop log: build/p16_g3b_loop.out.

## 75, 76, 143: INDI entry refused, as on v4 and on the first batch (../g3/RC1.md)
- Log lines 1064-1065 (075), 1072-1073 (076), 2047-2048 (143): `INDI DO_SET_MODE ack False`, then
  `FAILED RunError: wall timeout (30s) in phase 'indi_entry'`. No other `ack False` in the file.
- nav_state sequence 4, 17, 4, 2 on all three: INDI (23) never entered. Before the event segment, so before any plant fault.

| draw | ack 176 (ulg s) | peak rate 2 s before the refusal, p / q / r (rad/s) | tilt max (deg) |
|---|---|---|---|
| 75 | 0 at 43.20, 1 at 55.21 | 3.07 / 0.30 / 0.08 | 2.8 |
| 76 | 0 at 44.44, 1 at 56.45 | 0.03 / 6.27 / 0.01 | 5.5 |
| 143 | 0 at 44.58, 1 at 56.59 | 1.20 / 4.38 / 0.27 | 4.2 |

No NaN in the rates; not landed at log end (85.2 / 86.5 / 86.6 s).

## 93: NEW, not scored. Harness wall-clock abort: set-up fault, not a flight failure
- Log line 1319: `FAILED RunError: wall timeout (120s) in phase 'land' (sim t=144.76)`. run.json: exit_status failed, same error.
- All scenario segments completed in INDI (settle, event, traj, hold done at sim 134.42), then `back posctl ack True`
  (136.43). The abort is in the final landing, after INDI was left by command.
- nav_state 4, 17, 4, 2, 23 (54.60), 2 (136.44), 18 Land (142.44). No firmware exit from INDI, no failsafe state.
- The vehicle was landing normally when the log ends: z -2.92 m at 142.0, -1.62 m at 144.76, vz 0.70 m/s, horizontal
  position steady within 0.04 m, tilt <= 0.22 deg after the Land command, armed, not yet landed. No NaN in the rates.
  Flight tilt max 45.7 deg (inside INDI; item 1 not scored by a key). No ulog dropouts.
- What shows the set-up fault: the landing started at sim 142.4 (about wall 145, from the log's sim/wall offset of
  about 2.6 s); the 120 s wall limit expired at wall 266 with sim time at only 144.76. So about 2.3 s of sim time passed
  in about 120 s of wall time. On draw 92 the same phase takes Land 141.56 -> disarmed 149.70. Sim time and ulog
  stop together at 144.76: the simulation stalled (or all but stopped).
- Container CPU time 2 min 23.5 s for a 276 s run, draw 92 2 min 21.8 s for 155 s (journal): consistent with an idle
  stall, not a busy loop. The journal shows no other event in the window besides cron.
- Scorers: key 2 `invalid: true` with this error; key 1 stops on the missing g3_timeline. d93 helper:
  build/p16_refly/g3b_score/d93.py. Harness rule (indi_flight/bench/g3_run_status.py): an aborted run is INVALID and
  is re-flown, never scored PASS. It has not been re-flown. Raw ulg and json: build/p16_refly/g3b/run_093_lhs.*.

## Loss of control
75, 76, 143: none (tilt <= 5.5 deg, in flight at abort). 93: none seen up to the end of the log.

## Not verified
- Why the simulation stalled on draw 93 (Gazebo, bridge, PX4 lockstep or host). Host load at the time not recorded.
- Wall time at which the sim stopped advancing: inferred, the log has no wall stamps.
- Refusal reason on 75/76/143 not decoded (all three exceed the 1 rad/s entry bound). Rate oscillation not analysed.
- Horizontal deviation and height range of 75/76/143 (given in ../g3/RC1.md) not recomputed.

## 93 re-flown

- rc: 0 (status line `b150_93 0 ... run_093_lhs.ulg.zst 2026-12-27T20:00:18Z`)
- date: 2026-12-27
- Key 1 (checks/run_093_lhs.key1.txt): item 1 pass, item 2 pass, item 3 pass, item 4 pass, item 5 pass.
- Key 2 (checks/run_093_lhs.key2.json): item 1 pass, item 2 pass, item 3 pass, item 4 pass, item 5 pass.
- Key 2 max_dt_s: 0.00125 s.
- Item 5 position error: 0.1067 m (key 2 `max_pos_err_m`; threshold 0.3 m). Key 1 `b_max_pos_m` is 0.1067 m.
- Item 4 horizontal RMS: 0.3572 m (threshold 0.5 m), identical on both keys.
- The aborted run is kept in build/p16_refly/g3b_abort93/ (run_093_lhs.json, run_093_lhs.ulg, checks/). The re-flight counts because the first was a set-up fault.
