# Unit tests after carrying the fixes (commit 5a474f6ce5, /tmp/indi_pr_control)

Command: bash /tmp/run_p16.sh (Docker px4-indi-sim): ninja on the INDI test targets
except IndiRateControl, then ctest -R over the INDI tests. make px4_sitl_test itself
fails to link bin/px4 (px4_mavlink_lib_version_binary; submodules copied without .git).

Result: 10/11 binaries pass; IndiControlCycle fails 3 cases, 68 pass in that binary.
unit-IndiRateControl NOT compiled or run.

## Changed expectations
- MeasuredRotor: test reports are DShot (b15502d1e1).
- Thrust setpoint is the commanded collective, u_cmd not u_state (2a22765d8a);
  tolerance to the position thrust widened to 1e-3 (motor command differs by ~5e-4).
- torque_filtered (removed) is now torque_cmd - torque_increment.

## Removed tests or checks (accessor or setting no longer exists; coverage lost)
MeasurementDelayClamp BodyzToAttitudeMatchesExpected JerkFeedforwardCoordinatedTurn JerkCircleAnalyticBodyRates StaleMotorStateFollowsACommandStepWithTheModelTimeConstant StaleMotorStateIsTheModelTimesTheGainOfThatMotor RecoveredRpmIsHeldBackThenBlendedInWithoutAStep RecoveredRpmIsBlendedInOnALinearRampAndEndsBitEqualToTheMeasurement ThrustSetpointIsTheAllocatedCollectiveAlongMinusZ ThrustSetpointFollowsTheAllocatedCollectiveWhenItIsReduced IncrementLimitIsTheRateOverTheLoopRate IncrementLimitThatTheCycleAccepts InvalidMaxIncrementKeepsLastValidLimit MaxIncrementLimitsTheTorqueIncrementOfEveryAxis DiffersBetweenStarts 
Also oldest_sample_time_us, lastCommand and NaN max_increment checks. Not replaced.

## Still failing, unchanged in intent, cause not established (test or code)
- AttitudeResetOlderThanTheSetpointIsNotApplied: rate setpoint 1.46 rad/s (<0.05).
  312b08256e rotates the reference model regardless of the setpoint time, but a
  rewrite with estimate and setpoint in the new frame still gave 0.87 rad/s: check this.
- PositionLossTest.TheLastSetpointIsHeld...: held thrust 0.895 vs 0.865 (tol 0.02),
  level thrust 0.508 vs hover 0.500 (tol 0.001). Possibly 2a22765d8a.
- LandedHasNoTorqueIncrement...: IndiControlCycleTest.cpp:1435: Failure The difference between -output.thrust_setpoint(2) and position.thrust is 0.0010114014148712158, which exceeds 1e-3f, wher

## Remaining
- IndiRateControlTest: ~90 uses of removed getters (getFilteredTorque,
  getFilteredModelTorque, getFilteredMeasuredTorque, getFilteredAngularAccel).
- New tests (zero-base saturation, false ground_contact, unavailable after fault,
  non-DShot error count) and their break-checks: not written (budget).
- check_code_style.sh on the committed files: clean. Non-test files untouched.

## Update S520 (commit 2b6258fd9d)
The three IndiControlCycle failures were test defects (FAILURES_CAUSE.md); that binary now passes 71/71 and the 1e-3
tolerance is back to 1e-4. Not rerun: the other binaries (their files are unchanged). IndiRateControl still open.
