# D24 IndiRateLoop (pr/indi-control, commit 745fe2368a, not pushed)

Files (src/modules/mc_indi_control/): IndiRateLoop.{hpp,cpp}, IndiRateLoopTest.cpp, CMakeLists.txt (+IndiRateLoop in IndiControlLogic, links
AttitudeControl and IndiRateControl, +unit gtest). Stock files zero diff (`git diff main -- src/modules/mc_att_control` empty).

## Reproduced from the old module (McIndiRateControl.cpp on feat/indi-flight)
- Same law, filters, derivative, blend: it is the unchanged `IndiRateControl` library, setters as in `parameters_updated()` (:93-125).
- dt clamp [0.000125, 0.02] (:366); non finite rate setpoint component replaced by the measured rate (:407-409); rate feedforward added to
  the setpoint at use (`_rates_setpoint + _omega_ff_applied`, :534); `resetSetpointLead()` at entry (:497); landed/maybe_landed passed on.
- Attitude P: the old chain used stock `mc_att_control` in a separate module; here the stock `AttitudeControl` library (main API: gains +
  yaw weight, rate limit, reference model freq, ff gain, ff limit) is called inside the loop with the cycle dt on every gyro cycle.
- Dropped: setpoint watchdog, torque stamp tracker, feedforward gate/topic, setpoint source mask, `*_INJ_*`, `MC_INDI_ID_OK`, autotune,
  `MC_INDI_LND_SLEW` (library default 5 1/s kept), allocator unallocated-torque feedback (replaced by `torque_allocated_prev`, below).

## Open point 7 (omega_dot source)
Answered: the old module passed `vehicle_angular_velocity.xyz_derivative` (sensors module, filtered with IMU_DGYRO_CUTOFF) as `angular_accel`.
No `vehicle_angular_acceleration` input needed. The shell passes `xyz_derivative` as `omega_dot_rad_s2`.
CORRECTION to MODE_DESIGN section E ("IMU_GYRO_CUTOFF/IMU_DGYRO_CUTOFF not read, UNVERIFIED"): the old module DID read both
(McIndiRateControl.cpp:117-130, `setFilterCutoffs`) so that the torque filter H matches the sensors chain. The loop keeps this:
`Config::gyro_cutoff_hz`, `gyro_derivative_cutoff_hz`; the shell must read the two stock params (defaults 40 and 20 Hz).

## Interface decisions the shell must follow
- Input `torque_allocated_prev` = torque of the previous motor command, normalised, rows roll/pitch/yaw of B * u_cmd_prev (allocator
  `effectiveness()` times the last published motor command). Actuator model input (old: previous torque setpoint minus unallocated).
- Input `torque_meas` / `torque_meas_valid` = allocator `Output::torque_meas` / `Output::valid`. Library needs 20 valid cycles before use.
- Output `torque_increment` (bounded by `max_increment`) goes to `IndiAllocator::Input::torque_increment`; `torque_cmd` is for status.
- `reset(input)` at the entry edge (needs q, omega, torque_meas, torque_meas_valid, dt): it runs ~5 tc/dt + 26 library cycles once
  (about 280 at 1 kHz); the one-off cost on target is UNVERIFIED. `update()` before any `reset()` works (reference snaps at first call).
- Position loop: `q_d`, `yawspeed_setpoint_rad_s` (world z, as stock), `rate_feedforward_rad_s` (body, added after the attitude P).
- The loop is called every gyro cycle, so the reference model integrates with the cycle dt (stock integrates at setpoint rate).

## Params the shell must supply (Config field <- param)
K_R/P/Y -> rate_bandwidth_rad_s; G1_R/P/Y -> g1; G2_Y -> g2_yaw_rad_s; ACT_TC -> actuator_time_constant_s; ACT_BLD ->
actuator_blend_time_constant_s; LEAD -> lead_scale; DELAY -> delay_samples; ERPM_DLY -> measurement_delay_samples; INC_MAX -> max_increment;
YAW_CUT -> yaw_cutoff_hz; IMU_GYRO_CUTOFF / IMU_DGYRO_CUTOFF (stock, read only) -> gyro_cutoff_hz / gyro_derivative_cutoff_hz.
Attitude gains: attitude_p_gain (3), yaw_weight, rate_limit_rad_s (3), ref_model_frequency_rad_s, ref_feedforward_gain,
ref_feedforward_limit_rad_s. NAMES OF THE MC_INDI_* ATTITUDE PARAMS ARE UNDECIDED (MODE_DESIGN E lists none besides MC_INDI_XY_P). Config
defaults are stock main values (MC_ROLL_P 4, MC_YAW_P 2.8, MC_YAW_WEIGHT 0.4, rate max 220/220/200 deg/s, MC_REF_W_N 50, MC_REF_FF 0,
MC_REF_FF_MAX 100 deg/s).

## Tests (10, IndiRateLoopTest.cpp; all module and library tests pass)
Run needs `CONFIG_MODULES_MC_INDI_CONTROL=y` appended to boards/px4/sitl/test.px4board (local, reverted before the commit) and
`cmake -DCMAKE_TESTING=ON build/px4_sitl_test`. Counts: IndiRateLoop 10, IndiAllocator 15, MeasuredRotor 15, functional IndiAllocatorEffectiveness 3,
indi_rate_control_test 77, IndiAccelControl 63, AttitudeControl 21, AttitudeControlMath 3. Format: fix_code_style.sh "Unchanged" on all three files.
Break-checks (one mutation at a time, restored; failing tests):
- AttitudeErrorGivesRateSetpointAboutTheSameAxis: attitude output negated -> fails; roll/pitch setpoint swapped -> fails.
- RateFeedforwardAddsToTheAttitudeLoopOutput: ff dropped -> fails.
- TorqueIncrementHasTheSignOfTheRateErrorAndScalesWithG1: G1 x2 -> fails; omega_dot negated -> fails; G1 x0.1 -> fails.
- FallsBackToTheActuatorModelWhenTheMeasuredTorqueIsNotValid: valid forced true -> fails; actuator tc fixed 0.05 -> fails.
- ResetStartsFromTheMeasuredState: settle call removed -> fails; also fails with ff dropped, reference snap removed, valid forced true.
- ResetSnapsTheAttitudeReference: snap removed -> fails.
- CycleTimeOutsideTheRangeIsLimitedAndNeverGivesNaN: limit removed -> fails.
- NonFiniteInputsGiveFiniteOutput: sanitising removed -> fails.
- LandedHoldsTheFeedbackTorqueOut: landed flag not passed -> fails.
- ClosedLoopSettlesAStepWithoutOscillation (roll plant, tc 0.05 s, 2 samples delay, G1 x0.5/1/2, measured and model feedback): fails with
  attitude sign flipped, G1 x2 in the loop, omega_dot negated. G1 x0.1 in the loop is NOT caught by it (only by the increment test).

## Unverified
- First closed-loop run of the model (valid=false) path at G1 x0.5 rings (peak 3 % after the first crossing, decays below 0.5 % in 1 s);
  the test bounds it (5 % peak, 0.5 % final), it is not an oscillation-free response there.
- reset() cost on target; behaviour with yaw_cutoff_hz > 0 and with ref_feedforward_gain > 0 is not covered by a test.
- The closed loop uses pass-through sensor filters and an analytic omega_dot, not the 40/20 Hz chain.
