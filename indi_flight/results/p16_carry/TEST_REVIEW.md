# Review of the removed tests (/tmp/indi_pr_control, head 4d47c8d3b3)

Paths below are in src/modules/mc_indi_control/.

## Removed tests

| Removed test | Verdict | Evidence / replacement | Break-check |
|---|---|---|---|
| MeasurementDelayClamp | uncovered (clamp: IndiAccelControl.hpp:159) | rewritten, same name | fails: upper clamp set to kMaxDelaySamples - 1 |
| BodyzToAttitudeMatchesExpected | covered | function moved to stock ControlMath::bodyzToAttitude (IndiAccelControl.cpp:407); IndiAccelControl q_d tests | - |
| JerkFeedforwardCoordinatedTurn | covered | RateFeedforwardUsesDesiredForceNormNotCollective, JerkFeedforwardSign | - |
| JerkCircleAnalyticBodyRates | covered | same two tests | - |
| StaleMotorStateFollowsACommandStepWithTheModelTimeConstant | uncovered (IndiControlCycle.cpp:347-356) | rewritten, same name | fails: modelled state = gain x previous command (no lag) |
| StaleMotorStateIsTheModelTimesTheGainOfThatMotor | uncovered (IndiControlCycle.cpp:347) | rewritten, same name, closed-loop weak motor | fails: gain removed from the modelled state (rerun on the closed-loop fixture) |
| RecoveredRpmIsHeldBackThenBlendedInWithoutAStep | hold covered (ABreakInTheRecoveryRestartsTheHold), blend uncovered (IndiControlCycle.cpp:318-353) | one rewrite: RecoveredRpmIsBlendedInWithoutAStep | fails: blend weight jumps to 1 |
| RecoveredRpmIsBlendedInOnALinearRampAndEndsBitEqualToTheMeasurement | uncovered | same rewrite | same (end check is now 1e-3 on the weight, not bit equality) |
| ThrustSetpointIsTheAllocatedCollectiveAlongMinusZ | covered | ThrustSetpointIsTheCommandedCollectiveAlongMinusZ | - |
| ThrustSetpointFollowsTheAllocatedCollectiveWhenItIsReduced | covered | ThrustSetpointFollowsTheCommandedCollectiveWhenItIsReduced | - |
| IncrementLimitIsTheRateOverTheLoopRate | not needed | limitPerSample / max_increment: no occurrence left in the module sources | - |
| IncrementLimitThatTheCycleAccepts | not needed | same | - |
| InvalidMaxIncrementKeepsLastValidLimit | not needed | setMaxIncrement removed | - |
| MaxIncrementLimitsTheTorqueIncrementOfEveryAxis | not needed | same | - |
| DiffersBetweenStarts | not needed | modeRequestId removed; McIndiControl.cpp:70 uses the start time | - |

Counts of the 15: 5 not needed, 5 covered, 5 rewritten (as 4 tests; the two blend tests share one).

## New tests

| Test (binary) | Break (restored after) | Result |
|---|---|---|
| MeasuredYawTorqueDoesNotSaturateRollAndPitch (IndiControlCycle) | allocate from the filtered motor state with increments instead of a zero base | fails |
| GroundContactWithoutACommandedDescentKeepsTheThrust (IndiControlCycle) | TouchdownState.hpp: descent evidence condition removed | fails |
| RotorSpeedReadinessTest.ALostRotorSpeedMakesTheActiveModeNotReadyAfterTheBound (IndiControlCycle) | loss bound x10 | fails |
| ErrorCountWithoutDshotDoesNotRejectTheSample (MeasuredRotor) | MeasuredRotor.cpp: `input.dshot &&` removed | fails |
| LevelHoverThrustFollowsTheMotorGain (IndiControlCycle, position loss, gain 0.8) | `* meanGain()` removed from the level hover thrust | fails |

Final run on restored sources: ctest 12/12; IndiControlCycle 78, MeasuredRotor 21, IndiAccelControl 49 passed; astyle clean on the
three changed test files; no non-test file changed; nothing committed.

## Not covered

- McIndiControl has no unit test: the latch of the not-ready reason (McIndiControl.cpp:752-757) and the rule that
  ground_contact does not make the active armed mode unavailable (McIndiControl.cpp:261-266) have no test.
- A false ground_contact during a commanded descent (after 0.5 s) starts a touchdown by design; only the no-descent case is tested.

Update: the pre-existing gain assertion, loosened by accident, is restored. StaleMotorStateIsTheModelTimesTheGainOfThatMotor
now uses a closed-loop motor (70 % of its own command) with gain < 0.9; break-check (gain removed from the modelled state): fails.
Final: ctest 12/12, IndiControlCycle 78/78.
The earlier probe learned 0.95 with a 100 % motor; this fixture without the rate error learns 0.9996. Best reading (not isolated):
probe artefact, the constant rate error drove the commands to the rails and the unlagged feedback led the lagged motor model.
