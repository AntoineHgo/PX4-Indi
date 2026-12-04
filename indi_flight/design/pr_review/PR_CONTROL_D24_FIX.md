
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

## Fix 2 (K2-1, K2-5, K2-6, K2-7)

Fixup commit 874e5f7598 (fixup! 745fe2368a) on top of f0afd3715a in /tmp/indi_pr_control, not autosquashed, not pushed. Message trailer `Assisted-by: Claude`. Files: IndiRateLoop.hpp, IndiRateLoop.cpp, IndiRateLoopTest.cpp. No stock module or library touched.

Changes:
- K2-1: `IndiRateLoop::adaptAttitudeSetpoint(const Quatf &delta_q)` (hpp, before `update`; cpp after `setConfig`) forwards to the unchanged `AttitudeControl::adaptAttitudeSetpoint`. The caller keeps the stock condition (only when the reset counter changed and the setpoint is older than the estimate); the class has no uORB.
- K2-5: `settleRateControl` (cpp): the state starts from `torque_meas` only when `torque_meas_valid` and finite; otherwise from `torque_allocated_prev` (0 if not finite). Measurement take-over also needs a usable measurement. Header comment of `reset` updated.
- K2-6: `setConfig` (cpp): a non-finite actuator time constant is stored as 0.02 s (same as the rate control library), so the cycle-count cast never sees NaN.
- K2-7: `update` (cpp): when the attitude loop output is not finite, the fallback is omega if finite, else 0.

New tests (6, all in IndiRateLoopTest.cpp): AdaptAttitudeSetpointKeepsTheAttitudeErrorAtZeroAfterAnEstimateReset, ResetWithAnInvalidMeasurementStartsFromTheAllocatedTorque (stale value, NaN, zero), ResetWithANonFiniteAllocatedTorqueStartsFromZero, NonFiniteActuatorTimeConstantSettlesLikeTheDefault, NonFiniteAngularRateGivesNoNaNInTheOutputStruct, NonFiniteTorqueInputsGiveFiniteOutputAndRecover (valid and invalid flag, update and reset).

Run: Docker via run_wt_control.sh, `CONFIG_MODULES_MC_INDI_CONTROL=y` appended to boards/px4/sitl/test.px4board for the run only (reverted before the commit). unit-IndiRateLoop 27 of 27 (21 + 6 new), unit-MeasuredRotor 15 of 15, unit-IndiAllocator 15 of 15 (IndiAllocatorEffectivenessTest has no target of its own). fix_code_style.sh on the 3 files: Unchanged.

Break-check (one mutation of IndiRateLoop.cpp at a time, restored; helper copy of k22_break.sh with the new mutations):

| Mutation | Result |
|---|---|
| adaptAttitudeSetpoint body removed | killed by AdaptAttitudeSetpointKeeps... |
| invalid measurement used as the state (old behaviour) | killed by ResetWithAnInvalidMeasurement... |
| tc finite check dropped (`true ?`) | killed by NonFiniteActuatorTimeConstant... |
| omega NaN copied into the rate setpoint | killed by NonFiniteAngularRateGivesNoNaN... |
| `torque_allocated_prev.isAllFinite()` check dropped in settle | NOT killed, equivalent: the library rejects a non-finite cycle and leaves the (zero) state untouched |
| `torque_meas.isAllFinite()` dropped from measurement_usable | NOT killed, equivalent: same library rejection (`_tau_meas.isAllFinite()`, inputs_valid) |

4 of 4 behavioural mutations killed; the 2 survivors are defence in depth that the library already covers (kept so the wrapper does not feed NaN to it). The two NaN-torque tests are regression tests for that library behaviour.
