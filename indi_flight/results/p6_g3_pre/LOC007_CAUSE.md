# G3 pre-test draw 007 (x_weak, motor 0 at thrust 0.7): why INDI flips and PID does not

Diagnosis only, from logs. INDI: build/g3p6/pre/run_007_x_weak.ulg; PID: build/g3p6/pid_ref/run_007_x_weak.ulg.
Times are ulog seconds. Scripts: build/loc007/ (common.py, tl1.py, tl2.py, pid1.py, ov.py; ulog2csv extraction, numpy only).
Firmware read: /tmp/indi_pr_control (56a25bc633), IndiAllocator.cpp, IndiControlCycle.cpp.

## What the weak motor is in the sim
run_scenario.py scales SIM_GZ_EC_MIN/MAX of motor 0 by sqrt(0.7) (design/k110_fixes_s111.md item 3, bench/run_scenario.py:536-543).
So the motor command to rotor speed gain drops: the same command gives 0.7 of the thrust over the whole range. Rotor speed and
thrust stay consistent (thrust ~ omega^2), so the measured rpm is TRUE: u_meas = (omega/W_MAX)^2 shows the real, lower thrust.
Not a wrong measurement, not a frozen/stale rpm, not a thrust-constant change seen only in thrust.

## Timeline (INDI run, 100 Hz indi_control_status)
- 57-59.78 s: hover, motor_measured/motor_command = 1.001 on all four motors, tilt 0.2-0.3 deg.
- 59.81 s: onset. meas0/cmd0 = 0.82 at 59.812, 0.68 at 59.842, then 0.66-0.69 for 0.8 s. Motors 1-3 stay at 1.0 (+-0.05).
- 59.84 s: torque_measured roll/pitch/yaw = +0.011/-0.011/-0.007, roll rate +0.74 rad/s (about 19 rad/s^2, = G1_R 1757 x 0.011).
- 59.96-60.02 s: torque_measured back to ~0 (cmd0 0.20, others 0.13-0.14, same balanced state the PID run reaches), but roll rate
  stays +2.1 rad/s, pitch -2.0, tilt 17 -> 27 deg. torque_increment holds at -0.023 / +0.023 / +0.015 (not clipped, INC_MAX 1.0).
- 60.0 s: cmd0-meas0 = +0.063 and (1 - 0.67) x cmd0 = 0.066. The whole increment is eaten by the 30% loss: net change of motor 0 = 0.
  Roll check: tilt 22 deg, att P 6.5 x 0.39 = 2.5 rad/s setpoint, error about -4.6 rad/s, K 8.5 -> -39 rad/s^2 demanded,
  /1757 = -0.022 = logged increment.
- 60.0-60.68 s: tilt 22 -> 133 deg. Collective thrust_increment +0.02 -> +0.19, cmd0-meas0 grows 0.063 -> 0.32 (loss grows with u).
  Rates reach 5 rad/s. Mode stays 23, no exit.
- 60.86 s: first saturated=1 / thrust_unachieved=1 (tilt already above 150 deg). Before that, max command 0.75, never at limit.
- motor_rpm_stale_mask and motor_rpm_frozen_mask are 0 for all 8133 samples. Yaw is not the cause (yaw rate -0.2 to -0.5 rad/s until the flip).

## Mechanism (named)
Incremental law with unit command gain: IndiAllocator::command() returns u_cmd = u_meas + B^-1 * request (IndiAllocator.cpp:211-218,
called from IndiControlCycle::updateRate, allocator_input.u_meas = u_state). The command is referenced to the MEASURED state and assumes
the motor reaches u_cmd. With a motor of command gain g = 0.7 it reaches g*(u_meas + du). With du = 0 the motor decays 30% per cycle
and the loop must spend du0 = (1-g)/g x u_meas = 0.43 x u_meas just to stand still. INDI feeds back only acceleration error, so this
is a proportional (type 0) loop for this fault: the standing loss is balanced by a standing rate error of about loss/K (2 rad/s here)
plus attitude error (about 20-27 deg). The loss scales with u, and the position loop raises thrust as the tilt grows, which raises
the loss: positive feedback, attitude error grows beyond the 45 deg tilt limit, flip. This was the only path in the logs; no other
signal departed first.
Design elements involved: measured-state incremental allocation with no per-motor effectiveness (gain) estimate; the frozen/stale
detector only checks rpm freshness, so a healthy but weak motor is invisible to it. Allocator saturation priority is NOT involved
(first saturation 0.9 s after onset, after the flip).

## PID comparison (same draw, pid_ref run, event at 58.88 s)
- Peak roll rate 0.53 rad/s, peak tilt 4.5 deg, back to 0 by 59.5 s; motor 0 command settles at 0.200 (= 0.14/0.7), others 0.14.
- Motor use over 58-137 s: motor 0 max 0.241, p99 0.234, mean 0.198; motors 1-3 max 0.168. Headroom above 0.75 of the range.
- INDI steady need is the same (cmd0 0.20, others 0.13-0.14), so authority was available.
## Verdict: INDI-specific, not physical
PID holds the draw with 4.5 deg and 0.24 of the command range. INDI flips with the allocator unsaturated. GNSS delay mismatch (sim 0,
EKF 110) is not involved: the flip starts 0.03 s after onset, position acceleration setpoint is about 0 until 60.1 s.

## Unverified
- Why other weak-motor draws (v1 draw 37, 0.743, flew) pass: not compared; threshold in g and K, mass, wind not derived.
- Closed-form equilibrium (rate error = loss/K) is a hand estimate; matches the -0.023 increment, not simulated.
- vehicle_rates_setpoint is not published in mode 23 after 56.17 s (stale -3.84 in the log), so rate error comes from the attitude-P estimate.
- Event time 59.81 s ulog vs run JSON t_us 59.725: offset not explained (JSON clock vs ulog start).
- Possible fixes (not tested, not part of this task): estimate per-motor gain from measured u_meas vs previous u_cmd and divide du, or
  command relative to the previous command instead of the measurement.
