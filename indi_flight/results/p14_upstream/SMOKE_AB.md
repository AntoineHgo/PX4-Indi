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

## B after esc_rpm fix (a680ce5def)
Rebuilt px4_sitl_indi in /tmp/indi_upstream (1195/1195, rc 0); astyle (Tools/astyle/check_code_style.sh) on GZMixingInterfaceESC.cpp: rc 0. Same fly.py/check.py, 3 repeats (/tmp/p14fly/C_indi_N).
Pre-check: esc_rpm in INDI hover mean 7340-7342, std 15-19 (A 7341, std 17-21); thrust and z std back to A level.
All 3 flights: armed, took off, INDI entered (nav_state 23), landed, disarmed; LOC no; takeover messages 0 (ulog and console); no failsafe or mode switch other than own land command.

| metric | A mean (min-max) | B-fixed mean (min-max) | in A range |
|---|---|---|---|
| max tilt deg | 29.278 (29.000-29.548) | 29.366 (29.234-29.609) | NO |
| hold std x m | 0.012 (0.010-0.013) | 0.014 (0.008-0.022) | NO |
| hold std y m | 0.011 (0.007-0.017) | 0.011 (0.009-0.014) | yes |
| hold std z m | 0.007 (0.005-0.008) | 0.008 (0.006-0.010) | NO |
| overshoot % | 5.357 (4.372-7.121) | 8.493 (8.429-8.541) | NO |
| settle 5% s | 2.493 (2.420-2.564) | 2.235 (2.216-2.252) | NO |
| rise 90% s | 1.043 (1.036-1.052) | 1.179 (1.160-1.212) | NO |
| final x m | 2.004 (2.003-2.006) | 1.992 (1.983-1.996) | NO |
| alt dev m | 0.072 (0.066-0.079) | 0.066 (0.058-0.075) | NO |
Verdict: hover (z std 0.006-0.010 vs A 0.005-0.008 m, tilt 29.2-29.6 vs 29.0-29.5 deg) is back at A level, the 10x gap is gone. Strict in-range rule still fails by small margins; the step shows 8.5 % overshoot vs A 5.4 %, rise 1.18 vs 1.04 s, settle 2.2 vs 2.5 s. Same-cell re-fly not done: values are consistent over 3 of 3 runs. Not investigated (A/B bases and sim params differ, see above).

## A with B-matched setup
Tree A unchanged (03b1f01046, no rebuild), via PX4_PARAM_ env, confirmed in the ulog initial params: SENS_GNSS0_DELAY 0 (was 110), SENS_GNSS1_DELAY 0 (was 110), GNSS_CHECK 6143 (was 2047), IMU_GYRO_FFT_SNR 7 (was 10), SIM_GZ_GPS_DLY 0 (already 0, set explicitly). Other SIM_GZ_* left at their already-off values. 3 repeats (/tmp/p14fly/D_indi_N), mean (min-max).
All 3: armed, takeoff, INDI entered, landed, disarmed, LOC no, takeover messages 0.

| metric | A | A-matched | B-after-fix |
|---|---|---|---|
| max tilt deg | 29.278 (29.000-29.548) | 29.358 (29.131-29.602) | 29.366 (29.234-29.609) |
| hold std x m | 0.012 (0.010-0.013) | 0.010 (0.009-0.010) | 0.014 (0.008-0.022) |
| hold std y m | 0.011 (0.007-0.017) | 0.011 (0.009-0.012) | 0.011 (0.009-0.014) |
| hold std z m | 0.007 (0.005-0.008) | 0.010 (0.008-0.011) | 0.008 (0.006-0.010) |
| overshoot % | 5.357 (4.372-7.121) | 9.398 (8.892-10.007) | 8.493 (8.429-8.541) |
| settle 5% s | 2.493 (2.420-2.564) | 2.317 (2.268-2.400) | 2.235 (2.216-2.252) |
| rise 90% s | 1.043 (1.036-1.052) | 1.163 (1.152-1.172) | 1.179 (1.160-1.212) |
| final x m | 2.004 (2.003-2.006) | 2.002 (1.995-2.008) | 1.992 (1.983-1.996) |
| alt dev m | 0.072 (0.066-0.079) | 0.062 (0.055-0.070) | 0.066 (0.058-0.075) |
Verdict: the matched setup moves A toward B on the step (overshoot 5.4 -> 9.4 % vs B 8.5 %, rise 1.04 -> 1.16 s vs B 1.18 s, settle 2.49 -> 2.32 s vs B 2.24 s; z hold std 0.010 vs B 0.008), so the remaining step difference is mostly the sim/estimator setup (GNSS delay, GNSS_CHECK, FFT SNR), not the upstream base. Unverified: which of the 3 changed parameters matters; residual overshoot 9.4 vs 8.5 % and settle gap were not separated from other base differences (EKF2_OF*, FD_*, VTE_* params, estimator code).
