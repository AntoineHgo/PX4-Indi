# C1 implementation notes (S482), worktree /tmp/indi_pr_control, branch pr/indi-control, parent c797ef03d4

## What changed (file:line, after the change)
- src/lib/indi_rate_control/indi_rate_control.hpp: MotorVector/kNumMotors (l.~67), setMotorState()/getFilteredMotorState()
  (l.~203-215), members _motor_* (l.~388-393), header comment.
- src/lib/indi_rate_control/indi_rate_control.cpp: designSyncFilters() motor filters, same design/reset rule as the
  measured path (l.~114-132); resetStates() clears the motor path and arms _motor_reset_pending (l.~180-188);
  update() motor path (l.~358-380): same ring-buffer head, same slewed _meas_delay_samples (own buffer, same index),
  LowPassFilter2p then AlphaFilter with the gyro / dgyro cutoffs of the measured path; after a reset the delay buffer
  and both filters start at the motor state; faultOutput() zeroes _torque_increment (l.~212).
- src/modules/mc_indi_control/IndiRateLoop.{hpp,cpp}: Input::motor_state, Output::motor_state_filtered, fed in update()
  and in the settle loop.
- src/modules/mc_indi_control/IndiControlCycle.cpp: enter() passes u_meas as motor_state (l.160); updateRate() passes
  u_state (l.285), base u_f = rate.motor_state_filtered, allocator u_meas = u_f, torque request = torque_cmd - M u_f,
  thrust request = -thrust_sp - thrust_z(u_f) (l.~292-312). allocation.torque_meas / thrust_z_meas are overwritten with
  the raw blended state so the status log keeps its "measured" meaning.
- src/modules/mc_indi_control/IndiAllocator.cpp:307: a_model = 1 - expf(-dt/tc). (Gain filter a = dt/(tc+dt) left as is.)

## Filter settings
Motor chain uses the measured roll/pitch path settings (gyro cutoff LPF2p, dgyro AlphaFilter, MC_INDI measurement delay
samples). Axes differ only in yaw: t_f yaw also has the yaw LPF, the blend and the landed ramp; u_f has none of them.
For the unsaturated command this does not matter (torque = t_cmd for a square M whatever u_f is); it only shapes the
saturated path (C2). Landed: t_fb = 0 so t_cmd = increment only, the request is still t_cmd - M u_f.
Not-valid measurement: u_f is still built from u_state (measured/blend/allocator state), the torque path then runs on
its own model (t_f_model); not identical to u_f's source, same remark as above.
A rejected cycle (fault) leaves the motor path untouched, like the measured path; the held absolute t_cmd is used.

## Tests (all in existing files)
- indi_rate_control_test.cpp: IndiRateControlMotorStateTest.FilteredMotorStateLagsLikeTheFilteredMeasuredTorque
  (linear map of u vs getFilteredTorque, step + delay change 1 -> 3, 1e-5), ...ResetStartsTheFilteredMotorStateAtTheMotorState
  (also non-finite ignored), IndiRateControlTest.TorqueIncrementIsZeroWhileTheLastOutputIsHeld.
- IndiControlCycleTest.cpp (new fixture IndiControlCycleBaseTest): AllocatorBaseLagsLikeTheFilteredTorque,
  UnsaturatedCommandDeliversTheTorqueOfTheRateLawWhateverTheBase (torque and thrust), HeldRateOutputHasNoIncrementAndIsDeliveredAsHeld.
- IndiAllocatorTest.cpp: IndiAllocatorGainTest.ActuatorModelFollowsTheExactLagAtALongCycleTime (dt 20 ms, tc 30 ms).
- Existing tests changed: none needed. (EntryInHoverDoesNotStepTheMotorCommand failed once during development: it caught
  the missing motor_state in enter(), fixed in the code, test untouched.)
- Result: indi_rate_control_test 80, IndiAllocator 33, IndiRateLoop 28, IndiControlCycle 41, IndiPositionLoop 60,
  IndiAccelControl 69, MeasuredRotor 15: all passed, 0 failed. Build dir /tmp/indi_pr_control_build_s482
  (px4_sitl_test, Ninja), PYTHONPATH=/tmp/indi_pr_pydeps_s482 (the old /tmp/indi_pr_pydeps is root owned and empty).

## Break-checks (revert behaviour, rebuild, confirm failure, restore)
1. motor path without delay -> FilteredMotorStateLags... and AllocatorBaseLagsLikeTheFilteredTorque FAIL.
2. no reset-to-motor-state after reset() -> ResetStartsTheFilteredMotorState... FAIL (first version of that test did not
   fail: it had no earlier state; test strengthened with a warm-up before reset(), then FAILED as expected).
3. increment not zeroed in faultOutput -> TorqueIncrementIsZeroWhileTheLastOutputIsHeld and HeldRateOutput... FAIL.
4. cycle back to raw base + rate increment + raw thrust -> UnsaturatedCommandDelivers... and HeldRateOutput... FAIL.
5. allocator Euler again -> ActuatorModelFollowsTheExactLag... FAIL.
All restored; final run above is on the restored code.

## Unverified
- McIndiControl.cpp not compiled here (px4_sitl_test cannot build the IDL targets for the shell object); it only reads
  existing RateOutput fields, no interface it uses changed. status.torque_increment is still the rate-law increment;
  status.thrust_increment is now relative to the filtered base.
- No SITL run. Docs (docs/en/flight_modes_mc/indi.md) not edited.
- INC_MAX bounds the rate-law increment, not the allocator request (t_cmd - M u_f can exceed it while the base lags).
