# P12 C3 implementation (S484)

Commit: ae07ae5f55 on pr/indi-control (parent 5c4aae6472), `fix(mc_indi_control): hold the rate loop torque increment on ground and publish the thrust setpoint`.

## Found
- Partial change in the worktree (increment zero when landed in indi_rate_control.cpp) matched the spec; kept. Its comment edits were trimmed, header doc of `landed` rewrapped and updated.
- Shell passed only `_land_detected.landed` to the rate loop (McIndiControl.cpp runRate); position loop also uses `.landed` only (unchanged, spec covers the rate loop only).
- No vehicle_thrust_setpoint publisher in the module. Other publishers: mc_rate_control publishes it only inside `if (flag_control_rates_enabled)`; direct actuators enable no control flag (setpoint_types.cpp), so no conflict while the mode is active. Before the commander applies the direct setpoint (flag_control_allocation_enabled still true) the stock chain runs, so the new publish is skipped under the same condition as publishMotors (no double publisher). ControlAllocator publish_actuator_controls is gated on the same flag. Land detector and hover estimator subscribe only.

## Changed
- lib indi_rate_control.cpp ~l.526: `torque_increment(i) = landed ? 0.f : constrain(...)`; comments shortened. .hpp: landed param doc.
- IndiControlCycle.hpp/.cpp (updateRate, end): `RateOutput::thrust_setpoint` = (0, 0, -collective), collective = -(B * allocation.u_state)(3), clamped [0,1], 0 if non finite.
- McIndiControl.cpp/.hpp: `landed = landed || ground_contact`; new publishThrustSetpoint() (timestamp_sample = gyro sample), called after publishMotors; publication + include.
- Tests: indi_rate_control_test.cpp: LandedOutputIsBoundedIncrementOnly replaced by LandedHasNoTorqueIncrement (landed vs flying, all axes, increment and output zero vs non zero); LandedYawOutputUnaffectedByYawCutoff -> LandedYawIncrementIsZeroWithYawCutoff; LandedKeepsActuatorModelRunning, LandedUsesMeasurementLikeModel, YawInv LandedStateIsZero..., FirstLandedCycle... (renamed ...DropsTheFlightIncrement), LandedTest TakeoffRamp/TouchdownRamp adapted (they asserted the kept increment).
  IndiControlCycleTest.cpp: ThrustSetpointIsTheAllocatedCollectiveAlongMinusZ, ThrustSetpointFollowsTheAllocatedCollectiveWhenItIsReduced, LandedHasNoTorqueIncrementAndTheCollectiveStillFollowsTheThrustCommand.
- The shell has no test harness; the thrust message is tested through IndiControlCycle::RateOutput::thrust_setpoint (the value the shell copies); publishThrustSetpoint itself (copy, timestamps, gating) is only compile checked.

## Test counts (build /tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482, binaries run directly)
Before: indi_rate_control_test 80, IndiControlCycle 43. After: 80 (one replaced, none added in lib), 46. IndiRateLoop 28, IndiAllocator 39, IndiAccelControl 71, IndiPositionLoop 62, MeasuredRotor 15 unchanged. All passed, 0 failed (341 total).
After the partial change alone, 8 lib tests failed (asserted the kept increment); all adapted as above.

## Break-checks (each alone, rebuilt, run, restored)
1. increment not zeroed when landed -> 6 lib tests fail (LandedHasNoTorqueIncrement, LandedKeepsActuatorModelRunning, LandedYawIncrementIsZeroWithYawCutoff, LandedUsesMeasurementLikeModel, YawInv x2) + cycle LandedHasNoTorqueIncrementAndTheCollective...
2. increment always zero -> 24 lib tests fail (flying checks, Lead, Blend, MaybeLandedPulse) + 3 cycle tests incl. LandedHas..., ThrustSetpointFollows...WhenItIsReduced.
3. thrust_setpoint sign flipped (+collective) -> all 3 new cycle tests fail.
4. thrust_setpoint from the demanded instead of the allocated collective -> ThrustSetpointFollowsTheAllocatedCollectiveWhenItIsReduced fails (only that one).
Not break-checked: the `|| ground_contact` in the shell and the gating/publish in McIndiControl.cpp (no harness).

## Build, format
- Tools/astyle/fix_code_style.sh on the 8 changed files, check_code_style.sh clean. Diff grepped for project ids/paths: none.
- SITL: `indi_flight/bench/run_wt_control.sh -n c3build -- "cd /tmp/indi_pr_control && ninja -C build/px4_sitl_indi"` rc 0, no warnings (build/px4_sitl_indi/bin/px4 rebuilt, after the final edit too). Native px4_sitl_test full ninja fails at IDL generation (unrelated, python deps); unit targets build.
- Not flown: no SITL flight; G5 take-off/landing log (overturn condition) not done.
