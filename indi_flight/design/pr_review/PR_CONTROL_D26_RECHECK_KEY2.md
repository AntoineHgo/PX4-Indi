Key 2 re-check of edb65aa4b3 (pr/indi-control), amends ff3a6ebb3e; scope F1/F2/F9 fix only

Method: read `git diff ff3a6ebb3e edb65aa4b3` (7 files) and main's `apply_reset_deltas` (MulticopterPositionControl.cpp:720-745). Reasoned from code; tests not re-run. Fixer notes not read.

## F1 (local-position resets re-base hold and followed setpoint): CLOSED
- Signs match main: `+= delta_xy[0..1]`, `+= delta_z`, `wrap_pi(yaw + delta_heading)` (SetpointHold.cpp rebase(Reset), rebase(Reset, Trajectory); main 724-742). Shell copies delta_xy/delta_z/delta_heading unchanged (McIndiControl.cpp applyLocalPositionReset).
- Same age guard as main: `timestamp != 0 && timestamp < local_position.timestamp` (SetpointHold.cpp rebase(trajectory)). NaN yaw is left alone.
- Order: applyLocalPositionReset() runs before `_cycle.updatePosition` (McIndiControl.cpp runPosition), so select() sees the re-based hold and trajectory. The in-place edit of `_trajectory_setpoint` is applied once, because the counters are updated in the same call. Counters are seeded at enterMode.
- Attitude-reset adaptation survives: with the hold yaw moved by delta_heading, the next position cycle rebuilds q_d at the new yaw, consistent with the adapted attitude. Hold position is moved only on the matching counter, so xy/z are not double-moved.
- Not applied: vxy/vz deltas. Only position/yaw feed the hold; velocity follows the estimate. Not a defect here (feedforward of a followed setpoint is the planner's).

## F2 (fresh but unusable setpoint must hold): CLOSED, with the new finding N1
- select() now requires `isFresh && isUsable` (SetpointHold.cpp select). isUsable rejects an axis with no position, velocity or acceleration, and xy pairs of unequal finiteness. An unusable setpoint takes the hold branch and captures once.
- Matches what PositionControl needs (all-NaN axis gives no control), so the output no longer freezes.

## F9 (test gap): CLOSED
- IndiControlCycleTest: Heading/Xy/ZResetDoesNotMoveTheHold... (rate sp < 0.05, accel sp < 0.05). Without onLocalPositionReset the hold stays at the old point, so the position loop sees a 30 deg yaw or metre error and the thresholds fail. Valid.
- FreshSetpointWithoutUsableValuesHoldsAtTheEstimate: before the fix, holding stays false and the old setpoint is followed (`EXPECT_TRUE(holdingSetpoint)` fails).
- SetpointHoldTest: reset/wrap, older-only rebase, isUsable table, capture waits for a finite estimate. All fail on the old code (symbols absent or behaviour differs).
- Gap (MINOR, N3): applyLocalPositionReset (counter seeding, field copy) is shell code with no test. The sign and age logic is covered in SetpointHold; the wiring is not.

## New findings
- N1 MAJOR: capture is all-or-nothing (SetpointHold.cpp select, `position_m.isAllFinite()`). With a partly valid estimate (e.g. xy invalid after GPS loss, z valid; select() takes `xy_valid ? x : NAN` per axis, McIndiControl.cpp runPosition) no axis is captured. The loop then pulls the valid axes toward the previous hold point (the entry point or an old hold episode) while `setpoint_hold` reports false. Before the fix a NaN axis was captured as NaN and ignored per axis, so this is a regression and it is a failsafe-type case. Fix: capture per axis (finite components only, keep `_holding` per axis or capture the NaN axes later) so the loop never gets a stale value on a valid axis.
- N2 on the known point (fully non-finite estimate, not yet holding, previous point returned, `_holding` false): MINOR taken alone. With a fully NaN position the loop ignores the position setpoint, so the stale point has no effect, and capture happens at the first finite cycle. Only the status flag is wrong for those cycles (`setpoint_hold` false in publishStatus, McIndiControl.cpp:448). It becomes MAJOR through the partial case N1, so fix both together (per-axis capture and `holding()` true once the hold branch is taken).
- N3 MINOR: no test for the shell wiring (see F9).

## Verdict
F1, F2, F9 CLOSED. One new MAJOR (N1, per-axis capture) introduced by the fix; recommend one more small fix with a test (xy NaN, z finite, unusable trajectory: z held at the estimate, xy not pulled to a stale point). Not clean for the PR until N1 is fixed.

## Orchestrator check of 22d74d160c (amends edb65aa4b3; per-axis capture fix of the new MAJOR above)
- Diff edb65aa4b3..22d74d160c read (SetpointHold.cpp/.hpp, SetpointHoldTest.cpp): at the stale/unusable edge `_holding`
  is set and every axis and the yaw start NAN; each is captured on its first finite cycle and never moves after (reset
  re-basing kept, NAN stays NAN). Matches the requested behaviour. New MAJOR: CLOSED.
- Tests (fixer's run, Docker): SetpointHold 13/13, other 7 suites pass; 3 break-checks fail the new tests as expected
  (PR_CONTROL_D26_FIX.md, "Re-check fix").
- Not a finding here, carried to d2.9: confirm that a NaN yaw reference (offboard trajectory_setpoint with yaw NaN is
  "usable") is handled in the position loop / accel law (no NaN attitude setpoint). Hold yaw NaN needs a non-finite
  heading estimate, unreachable while the mode requires attitude.
- Open MINORs of the key 2 (F3-F8, F10) and the untested McIndiControl reset wiring: d2.9 / P4.f SITL.
Verdict: P4.d2.6 accepted at 22d74d160c.
