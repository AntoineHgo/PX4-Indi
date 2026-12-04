# PR control D26: mc_indi_control module shell (worktree /tmp/indi_pr_control, branch pr/indi-control, base cb301ca5e2)

Status: DONE, committed as one commit `feat(mc_indi_control): add INDI flight mode module` (ff3a6ebb3e).

## Plan
Pure logic, no uORB (unit tested): `SetpointHold` (fresh/stale/hold capture), `IndiControlCycle` (entry from the measured
state, position loop, rate loop, allocator, attitude reset adaptation, `isValidPositionConfig`). Shell: `McIndiControl`
(registration, arming check reply, params, uORB, rotor state, publish). Params: `mc_indi_control_params.yaml`.

## Decisions
- Attitude gain params: `MC_INDI_ROLL_P`, `MC_INDI_PITCH_P` (6.5), `MC_INDI_YAW_P` (2.8), `MC_INDI_YAW_WT` (0.4) (stock defaults of
  MC_ROLL_P etc.; the mode does not read MC_*). Rate limits (220/220/200 deg/s), reference model frequency 50 rad/s and
  feedforward gain 0 stay `IndiRateLoop::Config` defaults, no params.
- `MC_INDI_ERPM_TO` dropped: the stale-sample limit is the `MeasuredRotor::kSampleMaxAge_us` constant (20 ms), so a param would
  be dead. Count is now 34 (17 kept + 3 refactor + 10 new + 4 attitude).
- Torque filter cutoffs read `IMU_GYRO_CUTOFF` / `IMU_DGYRO_CUTOFF` (ModuleParams); the "not read" line of MODE_DESIGN E is corrected.
- omega_dot = `vehicle_angular_velocity.xyz_derivative` (filtered by the sensors module with IMU_DGYRO_CUTOFF).
- Shell supplies `torque_allocated_prev = B u_prev` (IndiControlCycle::torqueOf). With an invalid rpm measurement the previous
  command stands in for u_meas (valid = false), so the command does not drop to 0.
- Thrust increment: thrust z target (-thrust of the position loop) minus measured thrust z, so the collective follows the position loop.
- Position-loop sample rate for the measurement filters: running mean of the `vehicle_local_position` period, applied at entry.
- Readiness (arming check can_arm_and_run): params valid (W_MAX > 0, THR_MDL_FAC in (0, 1], configs), geometry valid, gyro age < 100 ms,
  rpm valid (in the mode a loss up to 100 ms is bridged), not landed/ground_contact. Event rate limited 10 s.
- Publication waits for `vehicle_control_mode.flag_control_allocation_enabled == false`; loops run from the nav_state edge.
- Entry retried every gyro cycle until the rotor state, attitude, position and acceleration are available.

## Progress
- Files written: SetpointHold.{hpp,cpp}, IndiControlCycle.{hpp,cpp}, McIndiControl.{hpp,cpp}, mc_indi_control_params.yaml,
  SetpointHoldTest.cpp, IndiControlCycleTest.cpp, CMakeLists.txt (module target `modules__mc_indi_control`, two new unit tests).
- Parameter names are limited to 16 characters: RPM_FRZ_T -> `MC_INDI_FRZ_T`, Z_VMAX_UP/DN -> `MC_INDI_VMAX_UP/DN`,
  THR_HOVER -> `MC_INDI_THR_HOV`. MODE_DESIGN.md E updated (names, attitude params, IMU cutoffs line, count 34).
- px4_sitl_test (Docker, run_wt_control.sh): module and both new tests build; SetpointHold 5/5 and IndiControlCycle 7/7 pass; the
  earlier module tests still pass (MeasuredRotor 15, IndiAllocator 15, IndiPositionLoop 34, IndiRateLoop 27, effectiveness functional 3).
- px4_sitl build with CONFIG_MODULES_MC_INDI_CONTROL=y (temporary board file copied from indi.px4board, removed afterwards, build dir
  build/px4_sitl_d26tmp): `ninja modules__mc_indi_control` links libmodules__mc_indi_control.a, no warnings as errors.
- Break-checks driven by `indi_flight/bench/d26_brk.sh` (runs in Docker, restores each file).

## Tests
SetpointHoldTest (5): fresh setpoint followed with feedforward; 200 ms limit (age 200000 us fresh, 200001 stale, 0 and future stale);
capture once on fresh->stale with zero feedforward; hold persists until fresh and recaptures on the next edge; entry point held
without a setpoint.
IndiControlCycleTest (7): entry in hover (yawed, tilted) no step on the first cycle and over 0.5 s of hold; attitude reset moves the
held setpoint (rate setpoint < 0.05 rad/s); reset not applied when the setpoint is newer than the estimate; missing rotor
measurement keeps the last command; fresh setpoint followed then stale holds; invalid position config refused and previous kept
(climb limited by the previous thrust_max); config validity cases.

## Break-check table (break, test fails, restore)
| Break | Failing test |
|---|---|
| entry: position loop not reset from the measured state | EntryInHoverDoesNotStepTheMotorCommand, MissingRotorMeasurementKeepsTheLastCommand |
| reset counter: rate loop adaptAttitudeSetpoint removed | AttitudeResetMovesTheHeldSetpointWithTheEstimate |
| reset counter: held q_d not rotated | AttitudeResetMovesTheHeldSetpointWithTheEstimate |
| reset counter: applied regardless of the timestamp | AttitudeResetOlderThanTheSetpointIsNotApplied |
| missing rpm: u_meas taken as given (0) instead of previous command | MissingRotorMeasurementKeepsTheLastCommand |
| position config applied without validation | InvalidPositionConfigurationIsRefusedAndThePreviousOneKept |
| config check: thrust_min < hover removed / hover < thrust_max removed / thrust_max <= 1 removed | DefaultsAreValidAndBadValuesAreNot (each) |
| hold: recapture on every stale cycle | StaleSetpointCapturesTheMeasuredPositionOnce..., HoldPersists..., WithoutASetpointSinceEntry... |
| hold: velocity feedforward kept | StaleSetpointCapturesTheMeasuredPositionOnceAndZeroesTheFeedforward |
| hold: freshness limit doubled | FreshnessLimitIs200Milliseconds, StaleSetpointCapturesTheMeasuredPositionOnce... |
| hold: entry capture ignored | WithoutASetpointSinceEntryTheEntryPointIsHeld |
| hold: setpoint never stale | FreshSetpointIsFollowedAndAStaleOneHolds |
A first version of the missing-rpm test and the thrust_min/max config test passed under their break (test too weak: the collective
target masks a zero state in hover; hover bounds imply min < max); both tests were strengthened and re-checked.

## Unverified (not covered by a test or a flight)
- McIndiControl shell (registration, arming-check reply content, readiness reasons, event texts, publication gate on
  `flag_control_allocation_enabled`, esc_status mapping by `actuator_function`, position period estimate) compiles but has no unit
  test and was never run; `MODE_DESIGN` I.1 (external mode with can_arm_and_run false) stays unflown.
- Heading/position resets of the local position (xy/z/heading reset counters) do not move the hold capture; only the attitude
  reset is handled. A reset during hold shifts the held point with the old frame.
- `MC_INDI_ROLL_P` etc. defaults are stock values, not the values the gate evidence flew; the rate limits are the
  `IndiRateLoop::Config` defaults.
- Attitude, position and rate loops run on measured thrust sample rate estimated from `vehicle_local_position`; the effect of a
  rate change after entry is not tested.
- No NuttX board build; no `make check_format` for the whole tree (astyle run on the new files: unchanged).
