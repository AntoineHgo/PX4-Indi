# P6.G5.11 estimator reset in hold, INDI mode (S308, pre-test + 3 seeds, PID reference)
Binary /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control), quad5in, speed 4, Docker via bench/run_wt_control.sh, one flight at a time.
Row (MODE_GATE_AMENDMENTS line 76): xy 1 m, yaw 5 deg reset in INDI hold, limits unchanged. Limits as GATES "G5.11 exact test (S160)" + S175 / Q12 B+D:
yaw: tilt jump excess (event minus p95 of no-event instants, key 2: raw) <= 1 deg, truth excursion (3-D) <= 0.5 m, no sustained oscillation;
xy: truth horizontal excursion <= 0.5 m, no sustained oscillation (tilt jump reported only in key 1; key 2 still applies the raw 1 deg tilt and 0.5 m 3-D rule to xy, as in S161). Validity: counter increments once, nav_state constant over [t_a-1, t_a+8].

## Flown (`drive.py`, from p6_g5_8_s303/drive.py; `drive_pid.py` = same without INDI entry)
Stock take-off 3 m, POSCTL hover 15 s, DO_SET_MODE INDI (nav 23), then relative to the entry ack: yaw reset (MAV_CMD 620, heading +5 deg) at +3 s,
xy reset (MAV_CMD_INT 43003, 1 m = n 0.6 e 0.8) at +12 s (g5_events.py TIMES yaw=3 xy=12, f_yaw/f_xy copied), hold 12 s more, land. Failsafe params as G5.8 (set after GCS link up).
PID reference: same, no INDI entry, resets hit POSCTL (nav 2). Seed = Gazebo noise only. Hover case only.
    indi_flight/bench/run_wt_control.sh -n g511indiN -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_11_s308/drive.py 4 indiN N     (PID: drive_pid.py 4 pidN N)
    python3 indi_flight/bench/g511_check.py RUN        python3 indi_flight/results/g511_fix_s161/key2_g511.py RUN      (self-tests: g511_check.py --selftest; key2 self-test runs on every call)
Raw flight.ulg, rootfs, px4.log, gz.log, sends.csv are git-ignored; per-run g511_check.json, key2_g511.txt, run.json are kept.

## Pre-test (indi1 = seed 1, reused as seed 1 of the 3-seed set: identical command)
Both counters move once (quat_reset_counter 62.150 s, xy_reset_counter 71.157 s), nav_state stays 23 from entry (58.55 s) to the land command (85.19 s), both scorers run. All 6 flights completed ("OK", disarmed).

## Scorer adaptation (needed: the INDI mode publishes no vehicle_attitude_setpoint, the stock scorers got an empty window and crashed)
Commanded tilt in the INDI mode = body z (down) implied by indi_control_status.acceleration_setpoint (NED, position loop): zb = (g_vec - a)/|g_vec - a|, g_vec = (0,0,9.80665), NaN rows dropped;
used per event when the status topic has samples on both sides of t_a, else vehicle_attitude_setpoint (PID runs, stock path unchanged). The setpoint yaw step has no INDI source: reported nan.
Mirrored in both keys (bench/g511_check.py `indi_cmd_zb`; g511_fix_s161/key2_g511.py `indi_zb`, written independently as T = a - g_vec, zb = -T/|T|). key2 also takes RUN dirs on the command line now; without args it behaves as before.
Self-tests: key 1 `--selftest` (1 deg north acceleration -> 1 deg jump, zb x < 0, zb z = 1 at hover, NaN rows dropped), key 2 built-in self-test (same case, plus zb z > 0.999). Break-check done once: g_vec sign flipped (key 1: `-` to `+`, key 2: +g to -g) -> both self-tests fail (AssertionError); the first version of the key 2 test did NOT catch the flip (only x sign checked), so the z assertion was added.
Limitation: the INDI tilt command is the position-loop output, not the stock attitude setpoint, so the tilt jump numbers of INDI and PID are the same quantity (commanded thrust direction) from different sources.

## Results (key 1 = g511_check.py, key 2 = key2_g511.py)
yaw reset (limit: key 1 excess <= 1 deg, key 2 raw jump <= 1 deg; excursion 3-D <= 0.5 m; no osc):
| run | t_a (s) | nav | tilt jump | key 1 excess | excursion 3-D (m) | osc | key 1 | key 2 |
|---|---|---|---|---|---|---|---|---|
| indi1 | 62.150 | 23 | 0.59 | +0.13 | 0.060 | no | PASS | PASS |
| indi2 | 62.095 | 23 | 0.19 | -0.28 | 0.069 | no | PASS | PASS |
| indi3 | 62.085 | 23 | 0.35 | -0.15 | 0.073 | no | PASS | PASS |
| pid1 (ref) | 61.634 | 2 | 0.19 | -0.27 | 0.056 | no | PASS | PASS |
| pid2 (ref) | 61.734 | 2 | 0.54 | +0.15 | 0.058 | no | PASS | PASS |
| pid3 (ref) | 61.624 | 2 | 0.20 | -0.24 | 0.074 | no | PASS | PASS |
xy reset (limit: key 1 horizontal excursion <= 0.5 m and no osc; key 2 truth excursion 3-D <= 0.5 m and tilt jump <= 1 deg):
| run | t_a (s) | nav | tilt jump (deg) | horizontal excursion (m) | osc | key 1 | key 2 (excursion, tilt jump) |
|---|---|---|---|---|---|---|---|
| indi1 | 71.157 | 23 | 6.35 | 1.051 | no | FAIL | FAIL (1.052 m, 6.351) |
| indi2 | 71.104 | 23 | 6.56 | 1.076 | no | FAIL | FAIL (1.076 m, 6.558) |
| indi3 | 71.081 | 23 | 6.42 | 1.124 | no | FAIL | FAIL (1.124 m, 6.416) |
| pid1 (ref) | 70.649 | 2 | 4.15 | 0.926 | no | FAIL | FAIL (0.927 m, 4.145) |
| pid2 (ref) | 70.734 | 2 | 3.72 | 0.837 | no | FAIL | FAIL (0.838 m, 3.717) |
| pid3 (ref) | 70.631 | 2 | 4.25 | 0.930 | no | FAIL | FAIL (0.930 m, 4.248) |
No-event tilt p95 (key 1): INDI 0.46-0.50 deg (14 instants), PID 0.39-0.46 deg (74-76). Truth yaw change after the yaw reset <= 0.08 deg everywhere. No INVALID / NOT-COMPUTED values; sp yaw step is nan for INDI by construction (above), PID 4.97-5.02 deg (yaw) / 0.00 (xy).

## Row verdict: NOT PASSED (INDI xy 0/3 on both keys; INDI yaw 3/3 on both keys)
The xy reset moves the truth position about 1.05-1.12 m horizontally in INDI hold (limit 0.5 m): the truth ends at the reset offset (indi1 truth (0.60, 0.80) m at +10 s, estimate (0.60, 0.80)), i.e. the hold follows the estimate frame. PID in POSCTL does the same (0.84-0.93 m), so this is not INDI-specific, but the PID values are reference only.
Earlier S161 stock-PID flights in g5_events (hold after take-off, nav 4) showed 0.16-0.21 m for the same reset, so the sim reset path itself does not always produce a ~1 m move; the difference to this POSCTL reference and to INDI hold is not investigated here.

## Unverified
- Why truth follows the reset (setpoint/reference handling around xy_reset_counter in mc_indi_control not read; stock POSCTL behaviour not read).
- The INDI acceleration-setpoint tilt is a proxy for the stock attitude-setpoint tilt; no cross-check between the two sources on one flight (PID flights have no status topic).
- Hover only, 3 seeds = noise seeds, z reset not tested (Q8 b).

## S310 cause check (is the xy failure INDI-specific?)
1. PID reference in stock Hold (AUTO_LOITER, nav_state 4), `drive_pid_hold.py` = drive_pid.py with `DO_SET_MODE 176 (1, 4, 3)` at the point where INDI entry would be (same +3 s yaw / +12 s xy timing), seeds 1-3 (folders pidhold1..3), same binary, scored with g511_check.py and key2_g511.py. All flights OK, nav 4 constant, counter once.
| run | t_a xy (s) | tilt jump (deg) | horizontal excursion (m) | 3-D excursion (m) | osc | key 1 | key 2 |
|---|---|---|---|---|---|---|---|
| pidhold1 | 72.095 | 7.33 | 0.231 | 0.231 | no | excursion PASS (legacy tilt FAIL) | FAIL (tilt jump only) |
| pidhold2 | 71.136 | 7.20 | 0.146 | 0.148 | no | excursion PASS (legacy tilt FAIL) | FAIL (tilt jump only) |
| pidhold3 | 71.185 | 7.28 | 0.165 | 0.166 | no | excursion PASS (legacy tilt FAIL) | FAIL (tilt jump only) |
Yaw reset in Hold: tilt jump 0.19-0.23 deg, excursion 0.035-0.082 m, key 1 and key 2 PASS 3/3.
Result: in stock Hold the xy truth excursion is 0.15-0.23 m (<= 0.5 m), as in the old S161 flights (0.16-0.21 m); the 0.84-0.93 m POSCTL reference and the 1.05-1.12 m INDI numbers are NOT what Hold does. So the ~1 m move is INDI-specific against Hold (POSCTL is a poor reference). The stock Hold tilt jump is 7.2-7.3 deg (larger than INDI 6.4, POSCTL 4), so a raw 1 deg tilt limit on xy fails for stock Hold too (key 2 rule); only the excursion criterion separates INDI.
2. INDI mode reset handling (/tmp/indi_pr_control, read only): McIndiControl.cpp:331 sync, :342 applyLocalPositionReset (:389-405), reads counters/deltas at :379-384; SetpointHold.cpp:59-71 rebase of held position (xy :60-63, z :65-67, yaw :69-71 with delta_heading) and :74-91 rebase of a followed trajectory setpoint older than the estimate; IndiControlCycle.cpp onLocalPositionReset (called McIndiControl.cpp:397); attitude reset IndiControlCycle.cpp:196. Position-loop class (IndiPositionLoop.cpp) has no reset-counter handling and no loop-state shift (only reset() at entry, :74). So hold position and yaw are shifted by delta; loop state (accel/rate filters) is not.
   Stock: FlightTask.cpp:63-66 calls _ekfResetHandlerPositionXY(delta_xy); for Hold (FlightTaskAuto.cpp:697-704) it does `_position_smoothing.forceSetPosition(current estimated position)` (+ liftoff position shift), i.e. the setpoint is re-pinned to the new estimate, not shifted by delta.
## Unverified (S310)
- Why the INDI hold ends at the reset offset although rebase adds delta_xy (sign/frame of delta_xy, order of rebase vs. position-loop update, or a later re-capture of the hold point): not traced, no INDI flight or log analysis done in this check.
- Stock Hold tilt-jump cause not analysed; PID Hold is hover only, 3 noise seeds.
