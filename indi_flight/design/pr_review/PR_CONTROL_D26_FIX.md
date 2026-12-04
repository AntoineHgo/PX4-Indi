# PR_CONTROL_D26 fix: F1, F2, F9 (pr/indi-control, amended tip)

New commit: edb65aa4b3 (was ff3a6ebb3e), amended, not pushed. Message keeps the original text plus one sentence; trailer `Assisted-by: Claude Code` only.
Only F1, F2, F9 touched. F3 to F8, F10 untouched.

## F1 reset re-basing
- `SetpointHold.hpp/.cpp`: new `SetpointHold::Reset` (delta xy, z, heading, three changed flags, local position timestamp); `rebase(Reset)` adds delta xy/z to the held point and `wrap_pi`s the held yaw; static `rebase(Reset, Trajectory&)` does the same to a followed setpoint only if its timestamp is older than the estimate (as stock `apply_reset_deltas`; NaN yaw stays NaN).
- `IndiControlCycle.hpp`: `onLocalPositionReset(const SetpointHold::Reset&)`; `onAttitudeReset` doc says a heading reset needs both calls. Mechanism: the next `updatePosition` rebuilds q_d from the re-based hold yaw, so the rotation done by `onAttitudeReset` stays consistent.
- `McIndiControl.cpp` `applyLocalPositionReset()` (called first in `runPosition`): compares xy/z/heading reset counters with latched ones (latched in `enterMode` next to the quaternion counter), calls the cycle, shifts the stored `_trajectory_setpoint` in place, latches the counters. `McIndiControl.hpp`: three counters, declaration.
- Velocity resets not handled (zero velocity setpoint in hold, no velocity filter here).

## F2 fresh but unusable setpoint
- `SetpointHold::isUsable`: same rule as `PositionControl::_inputValid` on the setpoint side (each axis has a finite position, velocity or acceleration; xy pairs consistent). `select` follows a setpoint only if fresh and usable; otherwise the stale path: capture at the estimate of that cycle, `setpoint_hold` true.
- Estimate unusable: MODE_DESIGN.md (D, setpoint source/hold) says nothing about a non-finite estimate; it only says capture from the estimate of the stale cycle. Choice made: no capture from a non-finite position or yaw (previous hold point stands, `holding()` false) and the capture is taken on the first cycle with a finite estimate; the position loop keeps returning `held` output while its input is invalid, and loss of local position is the commander failsafe (mode requires local position). This also covers the stale-edge case of F4 as a side effect (capture only with a finite estimate); F4 per-component handling not done.

## Tests added
SetpointHoldTest: ResetMovesTheHeldPointAndWrapsTheYaw, ResetMovesOnlyASetpointOlderThanTheEstimate, UsableSetpointNeedsEveryAxisAndXyPairs, FreshSetpointThatCannotBeUsedHoldsAtTheEstimate, CaptureWaitsForAFiniteEstimate.
IndiControlCycleTest: HeadingResetDoesNotMoveTheHoldAtTheNextPositionCycle (attitude + heading reset, position cycles with the new q: rate and acceleration setpoint < 0.05), XyReset..., ZReset..., FreshSetpointWithoutUsableValuesHoldsAtTheEstimate (valid setpoint 30 m away followed, then fresh all-NaN: holding, accel setpoint ~0). New fixture helper `positionCycles`; `positionInput` takes an optional position. Existing attitude-reset test (F9) kept; the heading test is the one that runs the position cycle after the reset.

## Break-checks (fix reverted by sed, rebuilt, test run, restored; all in Docker via run_wt_control.sh)
- hold xy not re-based: SetpointHoldTest.ResetMovesTheHeldPointAndWrapsTheYaw, IndiControlCycleTest.XyReset... FAIL
- hold z not re-based: ...ResetMovesTheHeldPoint..., ...ZReset... FAIL
- hold yaw not re-based: ...ResetMovesTheHeldPoint..., ...HeadingReset... FAIL
- followed setpoint xy not re-based: ResetMovesOnlyASetpointOlderThanTheEstimate FAIL
- followed setpoint timestamp guard removed: ResetMovesOnlyASetpointOlderThanTheEstimate FAIL
- usable check removed from select: FreshSetpointThatCannotBeUsedHoldsAtTheEstimate, CaptureWaitsForAFiniteEstimate, IndiControlCycleTest.FreshSetpointWithoutUsableValuesHoldsAtTheEstimate FAIL
- finite-estimate guard on capture removed: CaptureWaitsForAFiniteEstimate FAIL
All files restored (git diff afterwards identical to the committed tree).

## Runs (px4_sitl_test, Docker)
unit-SetpointHold 10/10, unit-IndiControlCycle 11/11, unit-IndiPositionLoop 34/34, unit-IndiRateLoop 27/27, unit-IndiAllocator 15/15, unit-MeasuredRotor 15/15, unit-IndiAccelControl 63/63, unit-indi_rate_control_test 77/77. `modules__mc_indi_control` (shell) compiles. Format: Tools/astyle/check_code_style.sh on the 7 changed files, clean.

## Not verified
- `applyLocalPositionReset` (shell wiring, counters) compiles but has no unit test or flight/SITL run; the module has no shell test harness.
- Functional test IndiAllocatorEffectivenessTest not rebuilt or run (unrelated to the changes).
- Reset of the attitude and of the local position are handled in two places (gyro cycle and position cycle); a single position cycle between the two could see new q with the old hold yaw. Not tested.

## Re-check fix (per-axis capture)
New commit: 22d74d160c (was edb65aa4b3), amended, not pushed; message and trailer unchanged.
- `SetpointHold::select`: at the stale/unusable edge `_holding` is always set true and the hold point starts as NAN on all axes and yaw. Every cycle in the hold, each NAN position axis (and the yaw) is captured from the estimate if that value is finite; captured axes never move. Replaces the all-finite guard that left `_holding` false and the old point in place. `setpoint_hold` is true whenever the hold is engaged. Re-basing a NAN axis leaves it NAN (NaN + delta). Header comment updated.
- Tests (SetpointHoldTest, 13 total): old CaptureWaitsForAFiniteEstimate replaced by AxesWithoutEstimateAtTheEdgeAreNotCapturedAndTheOthersAre (a), MissingAxisIsCapturedOnceWhenTheEstimateReturns (b), MissingYawIsCapturedOnceWhenTheEstimateReturns (c), ResetKeepsAMissingAxisMissing.
- Runs (Docker, run_wt_control.sh): unit-SetpointHold 13/13, IndiControlCycle 11/11, IndiPositionLoop 34/34, IndiRateLoop 27/27, IndiAllocator 15/15, MeasuredRotor 15/15, IndiAccelControl 63/63, indi_rate_control_test 77/77; modules__mc_indi_control compiles. astyle check clean on the 3 files.
- Break-checks: (1) select reverted to the committed version: all 4 new tests FAIL; (2) later per-axis capture loop removed: (a),(b),(c), reset test and 3 older capture tests FAIL; (3) later yaw capture removed: (a),(b),(c) and 2 older tests FAIL. Fix restored after each.
