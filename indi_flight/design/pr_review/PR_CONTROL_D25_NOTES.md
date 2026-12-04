# D25 IndiPositionLoop (pr/indi-control, commit cb301ca5e2, not pushed)

Files (src/modules/mc_indi_control/): IndiPositionLoop.{hpp,cpp}, IndiPositionLoopTest.cpp, CMakeLists.txt (IndiPositionLoop in IndiControlLogic,
links PositionControl and IndiAccelControl, unit test target), boards/px4/sitl/test.px4board (CONFIG_MODULES_MC_INDI_CONTROL=y so the test board builds it).
Stock libraries (PositionControl, AttitudeControl, control allocation) unchanged.

## What the class does against MODE_DESIGN.md (row IndiPositionLoop, setpoint hold, collective floor)
- Plain structs in and out, no uORB, no parameters. Config / Setpoint / Input / MeasuredState / Output.
- Stock `PositionControl`: P on position, P on velocity, velocity and acceleration feedforward, velocity limits. Integral and derivative gains zero.
- `IndiAccelControl` (accel_only): measured-acceleration increment on the measured thrust vector, jerk feedforward, collective blend, tilt and
  thrust limits. The collective floor (thrust_min) is applied here, as the spec says (`MC_INDI_THR_MIN` upstream of the rate loop).
- reset(MeasuredState): attitude setpoint = q, thrust = measured collective thrust (clamped to >= 0, non-finite -> 0, non-finite q -> level),
  measurement filters and delay line start at the measured values, blend and jerk history cleared. Returned output is what a rejected cycle repeats.
- update(Input): dt outside [kMinDt, kMaxDt] or NaN, stock controller rejecting the setpoint/state (NaN position or velocity for a set field,
  no setpoint), or IndiAccelControl rejecting (non-finite force/attitude/thrust) -> previous output with held = true; next good cycle recovers.
- Setpoint hold at a stale setpoint (spec line ~93) is the caller's business (McIndiControl); the class gives the bounded response to a
  distant setpoint after a hold (test DistantSetpointAfterAHold...).

## Deviations / choices
- Horizontal thrust margin fixed at the stock default 0.3 (not a Config field); only keeps the stock controller's internal state consistent, its thrust vector is not used.
- Velocity derivative state fed as zero (D gain is zero), so a nonzero D gain would have no effect (equivalent mutation below).
- Thrust model: accel_per_thrust = g / max(hover_thrust, 0.05), mean-thrust-per-command 1.
- Removed a redundant `_output.held = false;` in update(): `_output` never holds held = true (holdOutput() copies it), found by the break check.

## Tests (34, all pass; IndiRateLoop 27, IndiAllocator 15, MeasuredRotor 15 also pass)
Reset (measured attitude and thrust, non-finite state, negative collective thrust, reset measured thrust through the delay, first cycle with thrust offset,
first cycle in steady acceleration), position and velocity gains per axis, velocity and acceleration feedforward, no velocity integral, tilt of the thrust
vector, measured-acceleration increment (horizontal and vertical), hover-thrust model, horizontal / vertical velocity limits, tilt limit, thrust limits,
yaw and yaw rate outputs, jerk feedforward (given, derived, off, feedback not differentiated), filter cutoff and rate, measurement delay, blend time
constant, blend freeze on allocator saturation, blend removing a thrust-report offset, reset clearing blend and jerk history, invalid specific force,
invalid collective thrust measurement, 12 rejected-input cases with recovery, distant setpoint after a hold within limits, closed loop on a point mass.

## Break check (indi_flight/bench/d25_break.sh, output d25_break.out; 62 mutations of IndiPositionLoop.cpp)
First run: 58 killed, 4 not killed. Actions:
| mutation | action | result |
|---|---|---|
| velocity derivative gain nonzero | equivalent: the velocity derivative state is fed as zero, so the D gain multiplies zero | not killable, kept as is |
| reset passes no measured thrust | new test ResetMeasuredThrustFeedsTheDelayedMeasurementOfTheFirstCycles (delay 3, mean_u 0.6 vs collective 0.5, hover force) | killed |
| reset negative thrust not clamped | new test ResetWithNegativeCollectiveThrustGivesZeroThrust | killed |
| held flag never cleared | line was dead (held never true in `_output`), removed from the source | mutation no longer applicable |
Re-run of these four and two neighbours ("reset passes the thrust as zero collective", "held flag not set") after the change: both neighbours still killed.
Final: 61 applicable mutations, 60 killed, 1 equivalent (velocity derivative gain). Re-run output: only the six mutations above, via D25_ONLY.

Full first-run table:
| mutation | result |
|---|---|
| position gain hardcoded | PositionErrorGivesAnAccelerationOfTheGainsProduct HorizontalVelocityLimitBoundsTheAccelerationOfALargeError |
| position gain x and y swapped | PositionErrorGivesAnAccelerationOfTheGainsProduct HorizontalVelocityLimitBoundsTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint |
| position gain z and x swapped | PositionErrorGivesAnAccelerationOfTheGainsProduct HorizontalVelocityLimitBoundsTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint BlendRemovesTheSteadyErrorOfAThrustReportOffset |
| velocity gain hardcoded | PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop HorizontalVelocityLimitBoundsTheAccelerationOfALargeError |
| velocity gain x and y swapped | PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop HorizontalVelocityLimitBoundsTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint |
| velocity integral gain nonzero | VelocityIntegralIsNotAccumulated VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint BlendRemovesTheSteadyErrorOfAThrustReportOffset RejectedInputsRepeatThePreviousOutputAndRecover |
| velocity derivative gain nonzero | NOT KILLED |
| horizontal velocity limit hardcoded | HorizontalVelocityLimitBoundsTheAccelerationOfALargeError DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits |
| up velocity limit from the down limit | VerticalVelocityLimitsBoundTheAccelerationOfALargeError |
| tilt limit hardcoded | TiltLimitBoundsTheAttitudeSetpoint DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits |
| tilt limit in degrees | TiltLimitBoundsTheAttitudeSetpoint DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits |
| thrust min and max swapped | TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits |
| thrust min hardcoded | ThrustLimitsBoundTheCollectiveThrust |
| thrust max hardcoded | ThrustLimitsBoundTheCollectiveThrust DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits |
| hover thrust hardcoded in the thrust model | ThrustFollowsTheHoverThrustOfTheThrustModel |
| thrust model gain inverted | FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep FirstCycleAfterResetInSteadyAccelerationHasNoStep MeasuredVerticalAccelerationExcessReducesTheThrust ThrustFollowsTheHoverThrustOfTheThrustModel MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory InvalidSpecificForceRunsOnTheThrustModel ClosedLoopOnAPointMassReachesTheSetpoint |
| filter rate hardcoded | MeasurementFilterFollowsTheConfiguredCutoffAndRate |
| filter cutoff hardcoded | MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasurementFilterFollowsTheConfiguredCutoffAndRate MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples |
| filter rate and cutoff swapped | MeasurementFilterFollowsTheConfiguredCutoffAndRate ClosedLoopOnAPointMassReachesTheSetpoint |
| measurement delay hardcoded | MeasuredVerticalAccelerationExcessReducesTheThrust MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples BlendRemovesTheSteadyErrorOfAThrustReportOffset ClosedLoopOnAPointMassReachesTheSetpoint |
| blend time constant hardcoded | MeasuredVerticalAccelerationExcessReducesTheThrust MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant BlendRemovesTheSteadyErrorOfAThrustReportOffset |
| jerk feedforward forced on | JerkFeedforwardCanBeSwitchedOff |
| jerk feedforward forced off | JerkSetpointGivesABodyRateFeedforward MissingJerkIsDerivedFromTheAccelerationFeedforward |
| reset skips the acceleration loop reset | MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples ResetClearsTheBlendAndTheJerkHistory InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue |
| reset passes no measured thrust | NOT KILLED |
| reset passes the thrust as zero collective | ResetClearsTheBlendAndTheJerkHistory InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue |
| reset keeps the blend | ResetClearsTheBlendAndTheJerkHistory |
| reset output thrust zero | ResetOutputIsTheMeasuredAttitudeAndThrust |
| reset output attitude level | ResetOutputIsTheMeasuredAttitudeAndThrust |
| reset output attitude not checked | ResetWithNonFiniteStateGivesALevelAttitudeAndZeroThrust |
| reset negative thrust not clamped | NOT KILLED |
| cycle time check removed | RejectedInputsRepeatThePreviousOutputAndRecover |
| position and velocity swapped in the state | FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasuredVerticalAccelerationExcessReducesTheThrust HorizontalVelocityLimitBoundsTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint JerkSetpointGivesABodyRateFeedforward MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory InvalidSpecificForceRunsOnTheThrustModel InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue RejectedInputsRepeatThePreviousOutputAndRecover ClosedLoopOnAPointMassReachesTheSetpoint |
| velocity state from position | FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasuredVerticalAccelerationExcessReducesTheThrust HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust JerkSetpointGivesABodyRateFeedforward FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant BlendRemovesTheSteadyErrorOfAThrustReportOffset InvalidSpecificForceRunsOnTheThrustModel InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue RejectedInputsRepeatThePreviousOutputAndRecover DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits ClosedLoopOnAPointMassReachesTheSetpoint |
| setpoint velocity and acceleration swapped | VelocityAndAccelerationFeedforwardAddToTheLoop |
| setpoint acceleration not passed | FirstCycleAfterResetInSteadyAccelerationHasNoStep VelocityAndAccelerationFeedforwardAddToTheLoop AccelerationSetpointTiltsTheThrustVectorTowardsIt ThrustFollowsTheHoverThrustOfTheThrustModel MissingJerkIsDerivedFromTheAccelerationFeedforward |
| setpoint yaw not passed | YawSetpointAndYawRateAreOutputs |
| setpoint yawspeed not passed | YawSetpointAndYawRateAreOutputs |
| stock controller failure not held | PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward BlendRemovesTheSteadyErrorOfAThrustReportOffset RejectedInputsRepeatThePreviousOutputAndRecover ClosedLoopOnAPointMassReachesTheSetpoint |
| acceleration reference negated | FirstCycleAfterResetInSteadyAccelerationHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop AccelerationSetpointTiltsTheThrustVectorTowardsIt ThrustFollowsTheHoverThrustOfTheThrustModel HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward BlendRemovesTheSteadyErrorOfAThrustReportOffset ClosedLoopOnAPointMassReachesTheSetpoint |
| acceleration reference zero | FirstCycleAfterResetInSteadyAccelerationHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop AccelerationSetpointTiltsTheThrustVectorTowardsIt ThrustFollowsTheHoverThrustOfTheThrustModel HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward BlendRemovesTheSteadyErrorOfAThrustReportOffset ClosedLoopOnAPointMassReachesTheSetpoint |
| jerk difference from the feedback acceleration | FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward |
| jerk setpoint not passed | JerkSetpointGivesABodyRateFeedforward |
| yaw reference not passed | YawSetpointAndYawRateAreOutputs |
| yawspeed reference not passed | YawSetpointAndYawRateAreOutputs |
| specific force validity forced | InvalidSpecificForceRunsOnTheThrustModel |
| measured thrust validity forced off | AccelerationSetpointTiltsTheThrustVectorTowardsIt MeasuredVerticalAccelerationExcessReducesTheThrust TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory RejectedInputsRepeatThePreviousOutputAndRecover |
| measured thrust validity forced on | InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue |
| measured thrust not passed | FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep FirstCycleAfterResetInSteadyAccelerationHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop AccelerationSetpointTiltsTheThrustVectorTowardsIt MeasuredAccelerationExcessReducesTheCommandedAcceleration ThrustFollowsTheHoverThrustOfTheThrustModel HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust YawSetpointAndYawRateAreOutputs JerkSetpointGivesABodyRateFeedforward MissingJerkIsDerivedFromTheAccelerationFeedforward FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward MeasurementFilterFollowsTheConfiguredCutoffAndRate MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory InvalidSpecificForceRunsOnTheThrustModel RejectedInputsRepeatThePreviousOutputAndRecover ClosedLoopOnAPointMassReachesTheSetpoint |
| saturation flag not passed | AllocatorSaturationFreezesTheBlend |
| specific force not passed | FirstCycleAfterResetInSteadyAccelerationHasNoStep MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasuredVerticalAccelerationExcessReducesTheThrust MeasurementFilterFollowsTheConfiguredCutoffAndRate CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend ResetClearsTheBlendAndTheJerkHistory RejectedInputsRepeatThePreviousOutputAndRecover ClosedLoopOnAPointMassReachesTheSetpoint |
| acceleration loop failure not held | FirstCycleAfterResetAtAHoverWithAThrustOffsetHasNoStep FirstCycleAfterResetInSteadyAccelerationHasNoStep PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop AccelerationSetpointTiltsTheThrustVectorTowardsIt MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasuredVerticalAccelerationExcessReducesTheThrust ThrustFollowsTheHoverThrustOfTheThrustModel HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError TiltLimitBoundsTheAttitudeSetpoint ThrustLimitsBoundTheCollectiveThrust YawSetpointAndYawRateAreOutputs JerkSetpointGivesABodyRateFeedforward MissingJerkIsDerivedFromTheAccelerationFeedforward FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward MeasurementFilterFollowsTheConfiguredCutoffAndRate MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory InvalidSpecificForceRunsOnTheThrustModel InvalidCollectiveThrustMeasurementIsAcceptedWithoutValue RejectedInputsRepeatThePreviousOutputAndRecover DistantSetpointAfterAHoldStaysInsideTheVelocityTiltAndThrustLimits ClosedLoopOnAPointMassReachesTheSetpoint |
| output attitude not updated | AccelerationSetpointTiltsTheThrustVectorTowardsIt MeasuredAccelerationExcessReducesTheCommandedAcceleration TiltLimitBoundsTheAttitudeSetpoint YawSetpointAndYawRateAreOutputs ClosedLoopOnAPointMassReachesTheSetpoint |
| output thrust not updated | ThrustFollowsTheHoverThrustOfTheThrustModel ThrustLimitsBoundTheCollectiveThrust MeasuredCollectiveThrustIsDelayedByTheConfiguredSamples BlendRemovesTheSteadyErrorOfAThrustReportOffset ClosedLoopOnAPointMassReachesTheSetpoint |
| output yawspeed not updated | YawSetpointAndYawRateAreOutputs |
| output rate feedforward not updated | JerkSetpointGivesABodyRateFeedforward MissingJerkIsDerivedFromTheAccelerationFeedforward |
| output acceleration setpoint not updated | PositionErrorGivesAnAccelerationOfTheGainsProduct VelocityErrorGivesAnAccelerationAgainstTheVelocity VelocityAndAccelerationFeedforwardAddToTheLoop HorizontalVelocityLimitBoundsTheAccelerationOfALargeError VerticalVelocityLimitsBoundTheAccelerationOfALargeError FeedbackAccelerationIsNotDifferentiatedIntoARateFeedforward |
| output measured acceleration not updated | FirstCycleAfterResetInSteadyAccelerationHasNoStep MeasuredAccelerationExcessReducesTheCommandedAcceleration MeasurementFilterFollowsTheConfiguredCutoffAndRate |
| output blend not updated | CollectiveBlendFollowsTheCommandedThrustWithItsTimeConstant AllocatorSaturationFreezesTheBlend BlendRemovesTheSteadyErrorOfAThrustReportOffset ResetClearsTheBlendAndTheJerkHistory |
| output blend frozen not updated | AllocatorSaturationFreezesTheBlend |
| held flag never cleared | NOT KILLED |
| held flag not set | ResetOutputIsTheMeasuredAttitudeAndThrust RejectedInputsRepeatThePreviousOutputAndRecover |

## Unverified
- Only the Docker unit-test build (px4_sitl_test) was run; no board (NuttX) build and no SITL flight of this class.
- The closed loop uses a point mass with analytic acceleration, no sensor chain, no rotor lag.
- astyle check run through Tools/astyle/fix_code_style.sh (output identical to the files); `make check_format` for the whole tree was not run.
- test.px4board change (enabling the module on the test board) is shared with later leaves; not checked against other consumers of that board file.
