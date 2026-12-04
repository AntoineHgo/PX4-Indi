# P6.G5.10 SAT part (Q21) in the INDI mode, PID reference (S311, pre-test only, seed 1)
Binary /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control), quad5in, speed 4, Docker via bench/run_wt_control.sh, one flight at a time. No firmware edit, no rebuild.
Row (MODE_GATE_AMENDMENTS line 74): scale 0.30, 3 m climb + 3 m step, no LOC, alt <= 2.0 m; AMEND: entry at hover first, then the same step under INDI; validity and limits unchanged; if invalid, covered by G3 C3.
Validity and limits (GATES "Owner amendments S187", Q21 + Q9 a): valid only if all 4 motors >= 0.99 for >= 1 s in BOTH stacks. Limits: no LOC, alt loss <= 2.0 m, tilt <= MPC_TILTMAX_AIR + 5 (= 50 deg in the log), back within 0.3 m in <= 5 s after the saturation window.

## Flown (`drive.py`, from p6_g5_shaped_ff_s309/drive_shaped.py + p6_g5_11_s308/drive.py; args: speed name seed indi|pid)
Stock take-off 3 m, POSCTL hover (INDI: 15 s then DO_SET_MODE nav 23; PID: the schedule player's offboard entry, nav 14, as v1 and s309), then relative to the entry anchor:
+4 s SIM_GZ_THR_SC 0.30 (sim plant param via sim.set_param, kind motor_fault, as v1 `sat_q21` segment hov), +8 s position step (3, 0, -3) NED from the sp_hold point (schedule `pva` rows, 0.1 s cadence),
event `sat` = 6 s from the step (as v1), +14 s scale back to 1 (`rec`), hold to +24 s, back to POSCTL, land. run.json is written by the driver (scenario sat_q21, events hov/sat/rec,
hold_pos_ned = truth median 1 s before the step + (3,0,-3), the recovery reference the scorers read).
    indi_flight/bench/run_wt_control.sh -n g510indi1 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_10_s311/drive.py 4 indi1 1 indi     (PID: ... drive.py 4 pid1 1 pid)
    python3 indi_flight/bench/g510_score_motors.py RUN --json RUN/g510_score_motors.json   (key 1)       python3 indi_flight/bench/g510_motors_key2.py RUN   (key 2, output in RUN/g510_motors_key2.txt)
    python3 indi_flight/results/p6_g5_10_s311/aux_check.py RUN   (nav_state, max motor, recovery inside the scored span; output RUN/aux_recovery_span.txt)
Raw flight.ulg, rootfs, px4.log, gz.log, sends.csv are git-ignored (indi_flight/.gitignore, checked); per-run score json/txt, aux, run.json, driver.log are kept.
No scorer needed an attitude-setpoint adaptation: the SAT metrics read only actuator_motors and truth (attitude/local position groundtruth), not vehicle_attitude_setpoint.

## Set-up check (seed 1)
- Scale acts on the plant: mean motor command in the scaled hover before the step 0.451 (INDI) / 0.436 (PID) vs hover cmd 0.137/0.30 = 0.457.
- INDI nav_state stays 23 from entry through the step and the window (vehicle_status; driver log main 4 sub 11 to the end of hold); PID nav_state 14.
- Both flights completed ("OK", disarmed). Both scorers run. Set-up is not faulty, so no driver fix was made.
- The step does NOT saturate: INDI max motor 1.000 but all-4 >= 0.99 for 0.054 s (any motor 0.055 s), max of the per-instant minimum 0.997 and only 0.06 s with any motor >= 0.95; PID max motor 0.711, 0 s.

## Results (key 1 = g510_score_motors.py, key 2 = g510_motors_key2.py, window = 6 s from the step)
| run | all-4 >= 0.99 (s) | any >= 0.99 (s) | tilt max (deg, limit 50) | alt loss vs 1 s before step (m) | LOC | recovery (scorer) | validity (>= 1 s all-4) | key 1 | key 2 |
|---|---|---|---|---|---|---|---|---|---|
| indi1 | 0.054 | 0.055 | 44.1 | 0.00 | no | None (see note) | INVALID | INVALID | pass_g510_sat False (recovery None; no validity logic in key 2), sat 0.054 s agrees |
| pid1 (ref) | 0.0 | 0.0 | 29.4 | 0.00 (see note) | no | None (see note) | INVALID | INVALID | pass_g510_sat False (recovery None), sat 0.0 s agrees |
Both keys agree on every number above (saturation times, tilt, alt loss, LOC).
Notes (investigated, not dropped):
- recovery None in both keys: the scorers take the deviation to hold_pos_ned from the window end to the END of the log, and the log contains the landing after +24 s, so "stays within 0.3 m" can never hold at the last sample. This is a scorer span property, not a flight result. Inside the scored span (window end .. +5 s) aux_check gives INDI: dev max 0.48 m, within 0.3 m from 2.35 s after the window end and staying (<= 5 s: ok); PID: dev max 3.12 m, not back (it was 1.4-1.6 m low at the step, see next).
- PID sank before the step: with scale 0.30 applied 4 s before the step the PID hover thrust estimate lags, truth height 2.86 m before the scale, 1.32 m at the step (-1.5 m), min height 1.41 m in the window, then it climbed 6.1 m; so the alt-loss 0.00 of the scorers (measured against the 1 s before the step, already sunk) understates the PID drop; vs the pre-scale hover it is about 1.5 m. Same behaviour as v1 (g510_q21_s187: PID Watchdog trip 3.18 m below hold).
- INDI held height (2.95 -> 2.94 m at the step) and climbed 3.5 m in the window without reaching saturation (position-loop velocity limits shape the step): same as v1 INDI (motors max 0.87 then), now 1.0 for 0.05 s.

## Row verdict: INVALID in both stacks (all-4 >= 0.99 for 0.054 s INDI, 0 s PID, need >= 1 s in both) -> per the row "covered by G3 C3"; no PASS/FAIL claimed
Seeds 2 and 3 not flown (task step 2 only if the pre-test is valid; the saturation shortfall is by factor ~20 in INDI and absolute in PID, not noise-limited).

## Unverified
- Whether a harder step (faster setpoint, or velocity-limit params raised) would saturate: not tried, it would change the Q21 test definition (owner decision).
- PID reference ran in stock OFFBOARD as v1; the PID sink before the step comes from applying the scale during hover (v1 timing), it was not compared with a gentler scale change.
- hold_pos_ned is built from truth + step, not from the estimator sp_hold point (differences of the order of the estimator offset, ~0.05 m).
- The scorers' recovery span includes the landing (above); aux_check is an adjunct, not one of the two keys.
- Single seed per stack; recovery and alt-loss numbers have no seed spread.
