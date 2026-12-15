# P12 C6 commit 1 implementation: enter mode before taking over setpoint (items 9, 10, 17, 16, 8)

Commit: e98c5dc171 on pr/indi-control (parent 90afa574f0), `fix(mc_indi_control): enter mode before taking over setpoint`. Not pushed.

## Found
- 9: configureMode() ran on the activation edge (M:621), before enterMode(); also after a kill release. Commander default setpoint type is Trajectory (ModeManagement kDefaultSetpointType), reset only on a nav_state change, so a kill-release stays on Direct.
- 10: enterMode() checked entryEstimatesUsable only. entryAllowedAtAttitudeAndRate(_mode_active, ...) is always true once active, so evaluateReadiness never applied the bound on the entry path.
- 17: _last_gyro_sample_us written only after the inactive return.
- 16: `now` read before the topic copies. Shell age checks `now - stamp` would wrap for a newer sample. entryEstimatesUsable treated a newer stamp as stale (no wrap, but stale).
- 8: settleRateControl = model_cycles (<= 500) + 26 update() calls. State after it is not the fixed point: the model has reached only 1 - e^-5 of the torque (0.7 % residual).

## Changes
- McIndiControl.cpp: configureMode() -> configureSetpoint(type) (~l.185). enterMode() (~l.337) returns false through entryPermitted(estimates, landed || ground_contact); after _cycle.enter() it publishes DIRECT_ACTUATORS if _setpoint_ownership.entered(). Run(): activation.left branch (~l.624) publishes TRAJECTORY (stock) if _setpoint_ownership.left(), before stopAndReset on kill/disarm; no request on the activation edge any more. `now` read after _angular_velocity_sub.update (~l.676), retainLearned uses its own hrt_absolute_time(). dt from _gyro_period.update() on every gyro sample before the `!_mode_active` return (~l.688).
- McIndiControl.hpp: configureSetpoint decl, `SamplePeriod _gyro_period` replaces _last_gyro_sample_us, `SetpointOwnership _setpoint_ownership`.
- ModeActivation.hpp: class SetpointOwnership (entered(), left()).
- IndiControlCycle.hpp/.cpp: entryPermitted() (not landed, estimates usable, bound with mode_active=false); class SamplePeriod; entryEstimatesUsable `recent` clamps a newer stamp to age 0 (rotor sample time check in MeasuredRotor unchanged, it has its own test that a future ESC stamp is stale).
- indi_rate_control.hpp/.cpp: new resetToSteadyState(torque, rate, motor_state, measurement_usable, dt); designFilters() extracted from update() unchanged (design/redesign decision), used by both. Sets model state, delay buffers, LPF2p/alpha filters of model, measurement and motor paths, yaw filters (accel 0, torque t, error 0, setpoint = rate), meas_valid_cycles/in_use, blend 0, rate_sp_prev, t_fb_prev, t_cmd_last, output state. Setters existed for every filter (LowPassFilter2p::reset, AlphaFilter::reset) so no filter needed the bounded-calls fallback.
- IndiRateLoop.cpp/.hpp: settleRateControl now selects the torque (same rule as before) and calls resetToSteadyState; loop constants and _actuator_time_constant_s removed (unused).

## Tests (/tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482, binaries run directly)
Before (C5 head): IndiPositionLoop 65, IndiControlCycle 48, IndiAccelControl 71, IndiAllocator 39, IndiRateLoop 28, indi_rate_control_test 80, MeasuredRotor 15 = 346; ModeActivation 6.
After: IndiControlCycle 52 (+4), indi_rate_control_test 83 (+3), ModeActivation 10 (+4); others unchanged = 353 on the C5 set, ModeActivation 10, EstimatorResets 5, SetpointHold 14. All pass. Existing tests needed no adaptation.
New tests:
- ModeActivationTest: SetpointOwnership x4 (direct only after entry and once; kill gives stock back and re-entry takes direct again, refused re-entry sends nothing; stock only if direct was requested; class contract). The first three drive ModeActivation + SetpointOwnership in the order the shell uses.
- IndiControlCycleTest: SampleNewerThanNowIsAsFreshAsOneTakenNow; EntryPermitted refuses landed, 90 deg tilt, 2 rad/s, 300 ms old attitude; EntryPermitted accepts a tilted-in-bound vehicle repeatedly (re-entry after kill); SamplePeriod keeps the period across samples nobody used.
- indi_rate_control_test: SteadyStateResetEqualsTheFullySettledRun (8 configs x fresh/used controller: measurement usable or not, yaw cutoff, delays, blend, torque beyond bound; reference is a copy of the old loop run for 16 time constants; 80 following cycles with a setpoint step compared on output, feedback torque, accel, blend, motor state, tolerance 2e-4); ...IsWithinTheResidualOfTheFiveTimeConstantRun (copy of the old loop as it was, 5 time constants, tolerance 1 % of the torque + 1e-4); ...GivesTheTorqueAtOnceAndNoFault.

## Break-checks (each alone, rebuilt, run, restored; final run 353/10 passing)
- entered() always true -> SetpointOwnership class-contract test fails (the harness tests alone did not catch it, class-contract test added for that).
- left() never true -> 2 SetpointOwnership tests fail.
- entryPermitted without landed -> EntryPermitted refuses test fails. Without bound -> same test fails. Bound called with mode_active=true -> same test fails.
- SamplePeriod not storing the last sample -> SamplePeriod test fails.
- clamp of newer stamp removed (stale) -> SampleNewerThanNow test fails.
- resetToSteadyState: LPF2p states not set (3 lib tests + IndiRateLoop ResetStartsFromTheMeasuredState fail); model delay buffer not filled (2 fail); yaw filter states not set (2 fail); model state not set (3 + 1 loop); meas_valid_cycles 0 (3 + 5 loop); motor delay buffer not filled (2); blend not zeroed (2 + 4 loop). Two mutations were equivalent and not detected, as expected: `_meas_in_use` flag (recomputed in update()), `_motor_reset_pending=true` (first update fills the same values).

## Build, format
- check_code_style.sh clean on the changed files (fix_code_style.sh made no change); diff grepped for project ids/paths: only false hits ("ownership").
- SITL: ninja -C build/px4_sitl_indi px4 (with PYTHONPATH for kconfiglib), links, no errors. No simulation run.

## Deviations
- Item 8: the new state is the exact fixed point; the old loop stops at 1 - e^-5 of the torque, so against the literal old behaviour the difference is up to 0.7 % of the torque (test compares within 1 %). Against the old loop run to full settling it matches to 2e-4. No bounded-calls fallback needed.
- Item 8 cost is O(1) by construction (no loop); no test counts calls (no hook), the equality tests fail if the state setters are removed.
- Item 16: done both ways in the lib (age clamp in entryEstimatesUsable) and in the shell (now after copies). Shell checks `now - stamp` are not clamped.
- Item 17 test covers SamplePeriod, not the shell call site.

## Compile-only (McIndiControl shell has no harness)
- Run() wiring: no request on the activation edge, DIRECT after enterMode success, TRAJECTORY on leave/kill, `now` placement, SamplePeriod update before the inactive return, enterMode's landed argument (_land_detected.landed || ground_contact).
- Not exercised in SITL: kill/release and re-entry-refused sequences.
