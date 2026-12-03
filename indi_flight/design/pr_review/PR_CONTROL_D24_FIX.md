
## K2-2

Fixup commit f0afd3715a (fixup! 745fe2368a) in /tmp/indi_pr_control, not autosquashed, not pushed. Production diff empty; only IndiRateLoopTest.cpp changed (+264 lines).
Run: `unit-IndiRateLoop` via bench/run_wt_control.sh (Docker), with `CONFIG_MODULES_MC_INDI_CONTROL=y` appended to boards/px4/sitl/test.px4board for the run only (reverted). Result: 21 of 21 pass (10 existing + 11 new). fix_code_style.sh: Unchanged.

New tests (11): RateLimitOfEachAxisClampsTheRateSetpoint, YawWeightChangesTheYawRateOfALargeYawErrorWithATiltError, ReferenceModelFrequencyAndFeedforwardShapeTheResponseToAStep, YawSpeedSetpointGivesARateAboutTheWorldZAxis, MaxIncrementLimitsTheTorqueIncrementOfEveryAxis, YawSpinUpTermReducesTheFirstYawIncrementOnly, YawCutoffDelaysTheYawIncrementAfterAStepOfTheYawRate, MeasurementDelayHoldsBackTheMeasuredTorqueByTheConfiguredSamples, ModelDelayHoldsBackTheAllocatedTorqueByTheConfiguredSamples, GyroAndGyroDerivativeCutoffsAreAppliedToTheirOwnFilter, MaybeLandedHoldsTheBlendAndLandedZerosTheFeedbackTorque.

Break-check (one mutation of IndiRateLoop.cpp at a time, restored; scripts bench/k22_break.sh, output bench/k22_break.out). "New" = killed by a new test:

| Mutation | Killed by (new tests first) |
|---|---|
| yaw_weight hardcoded 0.4 | YawWeightChanges... (new) |
| rate_limit hardcoded 6 | RateLimitOfEachAxis... (new) |
| rate_limit axes 0 and 2 swapped | RateLimitOfEachAxis... (new) |
| ref_model_frequency hardcoded 50 | ReferenceModelFrequency... (new) |
| ref_feedforward_gain hardcoded 0 | ReferenceModelFrequency... (new) |
| ref_feedforward_limit hardcoded 100 deg/s | ReferenceModelFrequency... (new) |
| g2_yaw hardcoded 27 | YawSpinUpTerm..., YawCutoff..., MaxIncrement... (new) + TorqueIncrement... |
| actuator blend tc hardcoded 1 | MeasurementDelay... (new) + FallsBack..., LandedHolds... (existing) |
| delay_samples hardcoded 0 | ModelDelay... (new) |
| measurement_delay hardcoded 1 | MeasurementDelay..., GyroAndGyroDerivative... (new) |
| max_increment hardcoded 1 | MaxIncrement... (new) |
| yaw_cutoff hardcoded 0 | YawCutoff... (new) |
| gyro and derivative cutoff swapped | GyroAndGyroDerivative... (new) |
| gyro cutoff hardcoded 40 | GyroAndGyroDerivative..., MeasurementDelay..., ModelDelay... (new) + 2 existing |
| derivative cutoff hardcoded 20 | GyroAndGyroDerivative..., MeasurementDelay..., ModelDelay... (new) + 2 existing |
| yawspeed setpoint hardcoded 0 | YawSpeedSetpoint... (new) |
| yawspeed setpoint negated | YawSpeedSetpoint... (new) |
| landed and maybe_landed swapped | MaybeLanded... (new) + LandedHolds... |
| maybe_landed dropped (false) | MaybeLanded... (new) |
| maybe_landed also passed as landed | MaybeLanded... (new) |
| landed dropped (false) | MaybeLanded... (new) + LandedHolds... |

21 of 21 killed. Not mutated: rate_bandwidth, g1, actuator_time_constant, lead_scale, attitude_p_gain (already covered by the first commit's tests, per its notes).
Note: the derivative-cutoff hardcode was first missed by the gyro test; a third case (both filters in series) was added and the mutation then died.
