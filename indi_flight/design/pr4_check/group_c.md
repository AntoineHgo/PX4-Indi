# Group c: feedforward and reset limits (findings 5, 18, 19, 20)

Tree /tmp/indi_upstream_c on 9a852bf8b7. Programs: `bench/pr4_review/law/*`, `PR_TREE=/tmp/indi_upstream_c`.

## Commits (in order)
- 28b6611cae fix(mc_indi_control): adapt the attitude reference after a heading reset in any order (20)
- 534d2ec22c fix(mc_indi_control): rotate and limit the rate feedforward, drop it when held (18+19)
- 67b6c31ecf fix(indi_accel_control): drop the jerk feedforward while a limit cuts the thrust vector (5)

## Diff summary
- 20 `IndiControlCycle::onAttitudeReset`: `adaptAttitudeSetpoint(delta_q)` always; only `_position_output.q_d` keeps the timestamp test.
- 18 `IndiPositionLoop::holdOutput`: `rate_feedforward_rad_s` zero, `yawspeed_rad_s` 0.
- 19 `IndiRateLoop::update`: `omega_ff` rotated by `(q.inversed()*q_d).rotateVector`, sum constrained to the rate limit on all
  three axes after the non-finite replacement. New member `_rate_limit_rad_s` (copy of the config, the attitude control keeps its own private).
- 5 `IndiAccelControl::update`: flag `t_c_cut` (tilt cut, vertical minimum raise) plus the existing `clamped` (thrust max/min
  branches); `omega_ff` is zero when either is set. Header comment line updated.

## Numbers (before -> after)
- 5 `inc_max_and_jerk_ff`, max tilt, jerk ff on: 5 m/s 45 deg 55.4 -> 49.8; 10 m/s 59.8 -> 49.7; 12 m/s 59.9 -> 49.7;
  10 m/s 30 deg 52.4 -> 33.8. These equal the reviewer's `ACCEL=ff_zeroed` variant. Ff off: 47.3 / 47.3 / 47.3 / 32.0.
- 18 `held_ff_and_frame`, position lost (valid=false) at 8 m/s: tilt reached 57.0 -> 42.4 (ff off 39.6). Alone (without 19): 42.4; 19 alone: 57.0.
- 19 same program, 90 deg yaw step: max |y| 0.232 -> 0.040 m (ff off 0.036), |ex| 0.395 -> 0.236 (ff off 0.889), tilt error 11.8 -> 6.6 deg.
  172 deg: |y| 0.264 -> 0.066, |ex| 0.588 -> 0.256. Rate limit 60 deg/s: setpoint 232 -> 60 deg/s, rate 217 -> 60.
  19 alone gives these; 18 alone leaves 0.232 / 232 deg/s. Direction checked only through this result (cross-track back to the ff-off level); the opposite rotation was not run.
- 20 `heading_reset`, module order (position first): 90 deg hover rate setpoint 3.49 -> 0.00 rad/s, real rate 0.23 -> 0.00;
  at 19.6 deg tilt 4.66 -> 0.00 rad/s, real rate 0.92 -> 0.00, tilt change 1.5 -> 0.0 deg. 30 deg: 1.46/1.78 -> 0. Attitude-first rows unchanged (0).
- Without each fix the program shows the "before" value above (each fix was applied on top of the previous commit).

## Must not change
- `wind_steady_state`, `random_upsets` (0/200 in all six rows, same worst height loss): identical output.
- `unsaturated_sync`: error 6.7e-8 -> 7.5e-8 (still 1e-7 class); unsaturated cycle count 3942 -> 3941 (one cycle now counted saturated, jerk-ff path changes the trajectory slightly).
- `sanity` (position step at yaw 0.5 rad): changed. Lateral y was -0.109 at 1 s, 0.019 at 2 s; now 0.011, -0.003 and about -0.001 after;
  x, z, tilt within 0.4 deg / 0.02 m. Cause: 19 (the ff frame at nonzero yaw), the cross-track kick is gone.

## Check of 20 (double rotation)
`_q_ref` of the attitude control is state of the reference model: `setAttitudeSetpoint` propagates it towards `q_d`, never overwrites it
after the first call. So it must follow a frame change in every order. `_position_output.q_d` is recomputed from the new-frame state
whenever the position run is newer than the reset, so the timestamp test stays for it only. Each quantity is rotated at most once
(heading_reset: both orders give 0). Decision confirmed, no deviation.

## Deviations / unverified
- 5: the `kMinUpThrust` raise of `t_c(2)` also sets the flag (it cuts t_c by a thrust floor, same reasoning); not in the decision text, no program covers it.
- 19 uses `q_d` (rate loop input), not the reference model `_q_ref`; the ff is defined against q_d. Difference not measured.
- `held_ff_and_frame` "topic stops 1" row (position module silent, output not marked held) stays 57.0: not a holdOutput path, handled by the position-lost timeout; not changed.
- No SITL build, no unit tests; programs only (rigid body, no noise).
