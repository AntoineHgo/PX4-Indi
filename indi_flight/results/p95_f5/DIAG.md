# P9.5 F5d diagnosis: why the xy integral did not pass the fault event (draws 18, 100, 113)

Logs: build/g3p6/f5probe/run_{018,100,113}_lhs.ulg (+ .json), F5 binary 51552f0957. Script: bench/f5_diag.py, self-test bench/tests/test_f5_diag.py.
Times are seconds after the fault onset t0 (run.json g3_timeline.event_t0_us; wind onset is the same instant). Truth = sim_ground_truth xy vs trajectory_setpoint xy (as g3_checks).
The integral state is NOT logged. I_est = a_c - a_P (a_c = indi_control_status.acceleration_setpoint, a_P = 2.4*(0.6*(p_sp-p_est) - v_est), feed-forward NaN = 0); I_rec = the design law rebuilt from the same velocity error (0.48 gain, 1 m/s^2 clamp, never frozen).
vehicle_local_position_setpoint is the stock mc_pos_control topic (about 0 in INDI hover), not the INDI loop's setpoint: not used.

## Headline
1. The integral is not frozen and not too slow. It runs as designed (I_est = I_rec within 0.07 m/s^2 over 0-12 s, so no freeze episode) and it hits the 1.0 m/s^2 clamp at 5.5 s (draw 100) and 7.6 s (113); draw 18 reaches 0.99 at 13 s.
2. The held demand that cancels the weak-motor bias is |a_c| = 1.04 / 1.42 / 1.23 m/s^2 (18 / 100 / 113). The clamp (1.0) plus the P term has to cover it: the error floor is (|a_c| - 1.0)/(Kp*Kv = 1.44) = 0.02 / 0.30 / 0.16 m, observed late error 0.09 / 0.28 / 0.12 m. So on 100 and 113 the clamp, not the gain, sets the residual.
3. The "never re-enters the 0.3 m band" in PROBE.md is a scorer reading: the item 5 json has t_recover_s = 0.001 for the fault event, old and new (the vehicle is in band at the event instant, error 0.05-0.09 m). Part A then needs error <= 0.3 m over the first 5 s, i.e. the PEAK (0.51 / 0.69 / 0.55 m at 2.4-2.8 s) must be below 0.3. The integral cannot move that peak (I is 0.4-0.7 m/s^2 at the peak time). The error does decay back: out of the 0.3 band last at 6.8 s (18), 6.1 s (113), and 100 hovers at 0.27-0.33 (floor 0.30).

## Q1/Q2 integral state and freeze (fault event, ulog window 0-12 s after t0)
| quantity | 18 | 100 | 113 |
|---|---|---|---|
| peak truth err m (scorer 3-D value) at s | 0.51 (0.513) 2.8 | 0.69 (0.687) 2.8 | 0.55 (0.545) 2.4 |
| last time err > 0.3 m (s) | 6.8 | 12.0 (floor 0.30) | 6.1 |
| time \|I_est\| reaches 0.99 x clamp (s) | 13.2 | 5.5 | 7.6 |
| max \|I_est - I_rec\| m/s^2 (unfrozen rebuild) | 0.05 | 0.07 | 0.06 |
| allocator `saturated` flag (indi_control_status), torque/thrust not achieved (control_allocator_status) | 0 / 0 | 0 / 0 | 0 / 0 |
| max demand tilt (deg) vs MC_INDI_TILT_MAX 45 | 7.8 | 10.7 | 9.4 |
| motor commands: weak motor / others | 0.137 / 0.128 | 0.120 / 0.103 | 0.147 / 0.135 |
Freeze conditions: allocator flag never set in the whole log; tilt demand 7-11 deg vs 45; thrust far from both limits (cmd <= 0.15 of 1.0); so none of the four freeze terms fires. The weak motor command is raised by exactly 1/thrust_scale (1.072 / 1.165 / 1.089) and nothing saturates. Not frozen: shown. Clamped: shown on 100 and 113.
Late (steady) demand direction by draw: 135 / 35 / 49 deg for motors 1 / 3 / 3 (wind direction 43 / 205 / 300 deg, speed 2.7 / 2.5 / 2.0 m/s); |a_c| is 1.04 / 1.42 / 1.23 for thrust loss 6.7 / 14.2 / 8.2 %, and does not change when the gust arrives (a_c at +9..11.5 s vs +17..22 s: 1.044/1.047, 1.408/1.424, 1.229/1.236). This points to the weak motor, not the wind (inference, 3 draws, onset simultaneous).
The truth tilt in the same steady window is 0.00-0.03 m/s^2 equivalent while a_c asks 1.0-1.4 m/s^2: the demanded horizontal acceleration is not realised; persistent torque_increment 0.003-0.006 on roll/pitch. Why the accel loop does not realise it is NOT shown (a_f, t_f, attitude setpoint not logged).

## Q3 too slow?
Observed decay rate of the error after the peak 0.14-0.21 1/s (18: 0.17, 100: 0.14, 113: 0.21) against the designed slow pole 0.2 1/s (tau 5 s): as designed. Offset removal after the peak therefore needs about 5 s per e-fold; 0.5 -> 0.3 m takes about 4 s after the peak, so the in-band time (6-9 s) misses the 5 s limit by the peak time plus 2-4 s. Where the clamp binds (100, 113) it stops at the floor above, no matter how long.
Check of the model (1-D: P-loop + 1st order accel lag 0.2 s + integral, step b = observed |a_c|): peak 0.49 / 0.66 / 0.57 m (obs 0.51 / 0.69 / 0.55), last out of 0.3 band 5.8 / 8.9 / 6.6 s (obs 6.8 / 12 / 6.1). Model only, no delay, no coupling.
Model sweep (peak m / last out of 0.3 s / max err in 5-10 s) for b = 1.05, 1.22, 1.42:
| gain x, clamp | b 1.05 | b 1.22 | b 1.42 |
|---|---|---|---|
| 1, 1.0 (F5 now) | 0.49/5.7/0.34 | 0.57/6.5/0.40 | 0.66/8.9/0.46 |
| 1, 1.5 | 0.49/5.7/0.34 | 0.57/6.5/0.40 | 0.66/7.3/0.46 |
| 2, 1.5 | 0.41/3.2/0.16 | 0.48/3.6/0.19 | 0.56/4.1/0.22 |
| 4, 1.5 | 0.34/1.9/0.06 | 0.39/2.1/0.06 | 0.46/2.3/0.08 |
| 8, 1.5 | 0.26/0.0/0.02 | 0.30/1.3/0.02 | 0.35/1.6/0.03 |
Part B (error <= 0.3 m in 5-10 s) needs gain x2 and clamp 1.5-2.0 in this model; part A (peak <= 0.3 m in the first 5 s) needs about x8 or more, i.e. an integral zero near 1.6 rad/s, at the velocity crossover (2.4 rad/s): not compatible with the PM budget of D-P95-F5-DESIGN.

## Q4 estimate vs truth
Estimate-frame error equals truth error within 0.03-0.05 m max (|err_est - err_truth| 0.041 / 0.032 / 0.046 m over 0-12 s; at the peak 0.47 vs 0.50 on draw 18). Not a GNSS-delay or estimator offset.

## Q5 item 2 new fails (key 1; 2 Hz is the bottom bin of the 2-40 Hz detector band)
| draw | axis | line | windows w0 (ulog s) | RMS dps | phase | old log (same draw) |
|---|---|---|---|---|---|---|
| 100 | p and q | 2.0 Hz | 74.1-76.1 (3-4 windows to 80.1) | p 10.6-14.9, q 12.2-12.3 | lemniscate, 6.9-12.9 s after traj start (67.2), I unwinding 1.0 -> 0.4 | 2 flagged windows, 9.2/9.9 dps, below the 3-window rule |
| 113 | q | 2.0 Hz | 69.7-71.7 | 5.4-7.4 | hover end / traj start (69.9), I 1.0 -> 0.8 | no flagged window |
Same mode appears where I is about 0: draw 100 p at 42.1, 43.1 (6-7 dps, before the fault, I = 0) and 120.1 (I about 0.06); draw 113 q at 44.7 (5.2 dps, before the fault) and 122.7-123.7 (11.9 / 8.1 dps, hold). Frequency 2.0-2.25 Hz, roll/pitch, the F3 INDI mode (D-P95-F3). The integral changes at under 0.1 Hz and was stable (clamped) when the lines started. Old b150 base rate: 13 of 96 runs sustained, 36 of 96 any flagged window. Result: known F3 mode, no line correlated with the integral shown. Whether F5 raised its occurrence (2 of 3 draws vs 13.5 % base) cannot be told from one flight per draw (about 5 % chance of 2 of 3 by base rate alone).

## Q6 conclusion per draw
- 18: cause shown. Integral unfrozen, unclamped until 13 s, working as designed; the fault-event fail is part A of item 5 (peak 0.51 m at 2.8 s from the P-loop step response; in band again at 6.8 s). Also part B (0.41 m at 5 s).
- 100: cause shown. Integral unfrozen, clamped at 1.0 from 5.5 s; the held demand 1.42 m/s^2 leaves a 0.30 m floor (observed 0.28), so the quiet window and part B never clear 0.3 m; gust event also fails (0.52 m) at the same floor plus gust. Item 2 line: F3 mode (above).
- 113: cause shown. Clamped at 1.0 from 7.6 s, floor 0.16 m, in band at 6.1 s; fail is peak 0.55 m at 2.4 s (part A) and part B 0.38 m at 5 s. Item 2 line: F3 mode.
Not shown: why the accel loop leaves a 1.0-1.4 m/s^2 steady residual under one weak motor (needs a_f, t_f, attitude setpoint logged); this residual is what the integral is asked to carry.

## Smallest changes the logs point to (not implemented)
(a) Clamp 1.0 -> 2.0 m/s^2 (about 11.5 deg tilt equivalent) removes the floor on 100/113 and passes part B in the model together with gain x2 (zero 0.4 rad/s, phase cost 9.5 deg vs 4.8 deg: needs the PM re-check). Reaches part A only if the owner decides the event-instant "in band" reading stands; then part A needs the source bias removed instead, not a faster integral.
(b) Source: the weak-motor residual accel (needs a logging probe on a_f/t_f/q_d for one draw). 
(c) Scorer note for the owner: t_recover_s = 0.001 on every fault event (old and new) means part A is a pure peak test.

Unverified: I_est accuracy (P-loop LPF/delay and feed-forward handling ignored, tolerance about 0.07 m/s^2); model is 1-D with a first-order accel lag; weak-motor vs wind attribution inferred from direction and magnitude over 3 draws; old comparisons use scorer jsons only (old ulg not on disk); one flight per draw.
