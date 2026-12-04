# Independent review: INDI tilt source in the G5.11 scorers (key 2)
Keyed commit: 126fe64f67 (bench/g511_check.py `indi_cmd_zb`, g511_fix_s161/key2_g511.py `indi_zb`). Reviewed against code, not the README.

## Spec facts
- indi_control_status.msg: acceleration_setpoint is [m/s^2], NED, NaN until the loop ran. Publisher McIndiControl.cpp:495 copies `_cycle.accelerationSetpoint()` (IndiControlCycle.cpp:147, NaN if position not accepted) = IndiPositionLoop.cpp:157 `a_c`.
- `a_c` is the kinematic acceleration command, gravity NOT included (indi_accel_control.cpp:363, comment l.384 "t_c = a_c - g", g = +z down).
- So thrust-force direction T = a - g_vec and commanded body z (down) = -T/|T| = (g_vec - a)/|g_vec - a|, g_vec = (0,0,+9.80665). Key 1 (key1: g511_check.py indi_cmd_zb) and key 2 (key2_g511.py indi_zb) are the same vector, sign and frame. Hover -> (0,0,1); north accel -> zb x < 0 (checked by both self-tests).
- Time: status.timestamp = publish time (us), scorers use it /1e6 against t_a in s; timestamp_sample (gyro sample) not needed at this precision. Logged at 50 ms (logged_topics.cpp:347) = 20 Hz max; published at <= 100 Hz (kStatusInterval 10 ms).

## Runs (re-executed)
- `g511_check.py --selftest`: ok. key2 self-test on indi1: ok (3 deg -> 3.000000).
- Yaw rows reproduce: key 1 / key 2 tilt jump indi1 0.59 / 0.588, indi2 0.19 / 0.194, indi3 0.35 / 0.348 deg; excess +0.13, -0.28, -0.15; excursion 0.060, 0.069, 0.073 m. All PASS, equal to README rows. indi1 xy FAIL 6.35 deg / 1.05 m also reproduced.

## Findings
- BLOCKER: none.
- MAJOR: none for the yaw verdict. Residual blind spot (g511_check.py:190-196, key2_g511.py:86-88): a_c is the position-loop output, so the "tilt jump" cannot see an INDI attitude-loop fault (q_d not corrected for the quat reset). Yaw rows still stand because truth excursion (<= 0.073 m) and truth yaw change (<= 0.08 deg) are independent of the source.
- MINOR: source switch guard only needs >= 1 sample on each side of t_a (g511_check.py:193, key2_g511.py:87). Pre-window mean can rest on 1 sample (20 Hz log gives ~20 normally) and NaN rows are dropped silently. Suggest min count (e.g. >= 10 pre, >= 10 post).
- MINOR: 20 Hz log can undersample the post-window peak versus the PID attitude setpoint path; PID vs INDI jump numbers are not strictly like for like (README already notes the quantity differs). Impact small: yaw margin is 0.4-0.8 deg to 1 deg, not zero-distance.
- MINOR: nan handling in key 2 `-T/norm` has no zero-norm guard (|a - g| = 0 only at free fall; unrealistic). Key 1 same.
- Per-event source switch is correct: PID runs have no indi_control_status rows -> stock vehicle_attitude_setpoint path (tsp0/zb0 restored per event, g511_check.py:189-190, key2_g511.py:84-85). tilt_jump_deg / tilt_jump unchanged (windows [ta-1,ta), [ta,ta+1]). key2 no-event reference loop now skips windows without samples (key2_g511.py:97).

## Verdict
Yaw rows count: indi1..3 yaw-reset PASS is supported by independent source reading and reproduced numbers (xy rows are FAIL either way).
