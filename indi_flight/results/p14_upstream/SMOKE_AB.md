# P14 SITL smoke A/B (INDI, gz_x500)

A = /tmp/indi_pr_control 03b1f01046, B = /tmp/indi_upstream f3ca58fc02 (no rebuild). Driver /tmp/p14fly/fly.py (pymavlink, in px4-indi-sim), check /tmp/p14fly/check.py. Raw logs /tmp/p14fly/{A,B}_indi_N, B_pid_1 (untracked).
Config both trees: gz_x500, params via PX4_PARAM_ env exactly as the docs "Simulation Example" (MC_INDI_EN 1, W_MAX 1000, THR_MDL_FAC 1, SIM_GZ_EC_MIN1-4 0, MPC_THR_HOVER 0.592), everything else default, no 4040, no scenario player.
Flight: AUTO takeoff (2.5 m), 10 s hover, DO_SET_MODE to INDI (nav_state 23), 10 s hold, +2 m x step (SET_POSITION_TARGET_LOCAL_NED, 15 s), AUTO land, disarm. Seeds are not controllable (no gz seed passed), so 3 repeats. No RC in SITL.

## Per flight
All 7 flights (A 1-3, B 1-3, B pid 1) plus the B pre-test (B_indi_0): armed, took off, entered INDI (nav_state 23), landed by stock LAND, disarmed. LOC no (max tilt 29-33 deg, during the step). nav_state sequence in INDI runs: 4 (loiter), 17 (takeoff), 4, 23 (INDI), 18 (land), 4. No switch away from INDI other than my own land command. "took over"/stick messages: 0 in ulog and console in every run. No failsafe messages.
B pid 1: takeoff, 10 s hover (hold std xy 0.011/0.021 m, z 0.007 m), land, disarm, no LOC (max tilt 0.5 deg).

## Table (3 runs each)
| metric | A mean (min-max) | B mean (min-max) | B in A range |
|---|---|---|---|
| max tilt deg | 29.278 (29.000-29.548) | 33.024 (32.732-33.334) | NO |
| hold std x m | 0.012 (0.010-0.013) | 0.021 (0.012-0.038) | NO |
| hold std y m | 0.011 (0.007-0.017) | 0.023 (0.010-0.047) | NO |
| hold std z m | 0.007 (0.005-0.008) | 0.068 (0.056-0.088) | NO |
| overshoot % | 5.357 (4.372-7.121) | 2.969 (2.525-3.331) | NO |
| settle 5% s | 2.493 (2.420-2.564) | 1.571 (1.536-1.616) | NO |
| rise 90% s | 1.043 (1.036-1.052) | 1.427 (1.400-1.456) | NO |
| final x m | 2.004 (2.003-2.006) | 1.979 (1.970-1.986) | NO |
| alt dev m | 0.072 (0.066-0.079) | 0.094 (0.064-0.130) | NO |

## Result
No LOC, no takeover on any flight. B is NOT within the A seed spread on any step/hold metric: B tilts more (33 vs 29 deg), rises slower (1.43 vs 1.04 s), overshoots less (3.0 vs 5.4 %), settles faster, ends 2 cm short, holds z with 0.068 m std (A 0.007 m).
Same-cell re-fly not done: the difference is consistent over 3 of 3 B runs, so a re-fly cannot change it. Not debugged (instructed).
Confound seen in the ulog initial params, A vs B: sim/estimator defaults differ because the bases differ. A has SENS_GNSS0/1_DELAY 110 (B 0), GNSS_CHECK 2047 (B 6143), IMU_GYRO_FFT_SNR 10 (B 7), SIM_GZ_* delay/vibration/ESC_FB params present only on A (A fork sim), EKF2_OF* renames, FD_* renames only on B. All MC_INDI_*, THR_MDL_FAC, MPC_* values are equal on both. So A/B differ in the simulator and estimator setup, not only in the INDI code; the A/B difference cannot be attributed to the rebase from this smoke.

## Cause check (logs only, no new flight; /tmp/p14fly/cmp.py)
Window: 1-10 s after INDI entry. indi_control_status is not logged on either tree (not checked).
- Same on A and B: esc_status 10 Hz logged (dtmax 104 ms, ~1 % repeated samples), vehicle_local_position 125 Hz, thrust setpoint 50 Hz; before INDI entry both trees hover alike (thrust 0.5915 std 0.0005-0.0009, z std 0.008-0.009 m).
- First difference is esc_status.esc_rpm. A_indi_1: mean 7341 (std 20) = 769 rad/s = sqrt(MPC_THR_HOVER)*1000, so rpm. B_indi_1: mean 709 (std 190), swings 424-987 within 1 s. A's bridge (GZMixingInterfaceESC.cpp:269) writes velocity*60/(2 pi); B's stock bridge (line 132) writes `esc_rpm = actuators.velocity(i)` with no conversion, i.e. rad/s. mc_indi_control converts rpm to rad/s (MeasuredRotor.cpp:99), so on B it sees ~9.55x too small a rotor speed.
- Downstream, B_indi_1: actuator_motors 0.18-0.98 (A 0.585-0.596), vehicle_thrust_setpoint z std 0.132 (A 0.0011) and swinging to the -0.12 floor, sensor accel z std 3.1 m/s2 (A 0.018), vz std 0.109 (A 0.0074), z std 0.088 (A 0.008), z spectrum peak 0.44 Hz (A 0.33 Hz), slope -20 mm/s (A 1.5). The vehicle is in a collective-thrust limit cycle of about 2 Hz, which explains the 0.007 vs 0.068 m z std (z only moves 7 cm because the thrust swing is fast).
- Not the cause: GNSS delay, vibration, SIM_GZ_ESC_FB (all A-only params; A runs ESC_FB=0, vibration 0). Step 3 flight not flown: B has no equivalent knob, A cannot be set to emit rad/s without a firmware edit.
- Conclusion: sim setup / upstream-bridge unit difference (stock gz_bridge esc_rpm is rad/s), not an INDI code regression. Note the docs page claims the stock x500 "reports rpm"; that is wrong for this base, and the "Simulation Example" does not fly well on B as written. UNVERIFIED by flight: a B run with rpm-scaled esc_status was not done.
