# P12 C6 commit 2 implementation: latch config, valid allocation, refuse stop, position-loss bound, rate gains (items 11, 12, 18, 20)

Commit: 287b5c81cf on pr/indi-control (parent e98c5dc171), `fix(mc_indi_control): latch config at entry, never publish invalid allocation, refuse stop armed`. Not pushed.

## Found
- 11, C2 check: 559856b9ab (allocator desaturation priority) did not gate publishMotors on allocation validity. publishMotors copied `allocation.u_cmd` unconditionally. allocate() returns Output{} (zero u_cmd) when the geometry is invalid.
- 11, nuance: `allocation.valid` is also false when no rpm is usable (u_meas_valid false) with finite inputs; the command is then built from the actuator model and is meant to be sent (existing "all motors modelled" behaviour). Gating on `valid` would freeze the outputs during an rpm loss. A new flag `command_usable` (geometry valid and all inputs finite) is the gate.
- 11, latch: updateParams() also refreshes the child ActuatorEffectivenessMultirotor, but the allocator B only changes in configure(), so latching configure() latches the geometry.
- 12: ModuleBase::main handles "stop" itself (stop_command -> virtual request_stop(), then waits up to 5 s and force-deletes the object on timeout). custom_command is never reached for stop, and a request_stop() override that refuses would end in the forced delete. The refusal therefore has to sit in mc_indi_control_main before ModuleBase::main.
- 18: PositionControl::update() fails when a finite setpoint meets a NaN state, so invalid flags -> NaN -> `held` output. A stale local_position topic never calls updatePosition at all, so "held" alone does not cover it; the bound is time since the last accepted (not held) position cycle, started at entry.
- 20: setRateConfig was void, the loop setters only sanitise per value; `_rate_config_valid` was set true and never false.

## Changes
- IndiAllocator.hpp/.cpp: Output::command_usable.
- IndiControlCycle.hpp/.cpp:
  - isValidRateConfig() (free function like isValidPositionConfig); setRateConfig() returns bool, refuses an invalid set. Valid: finite; rate bandwidth and G1 > 0; attitude P gains, rate limits, G2 yaw >= 0 (MC_INDI_G2_Y min is 0); yaw weight and lead in [0, 1]; actuator time constant, max increment, reference model frequency > 0; blend time constant, cutoffs >= 0; delays >= 0.
  - updateRate(): after allocate(), if !command_usable the allocation's u_cmd and u_state are replaced by the previous cycle's (_u_prev, _u_state_prev), which are also what was last sent (set at entry to the measured-state command), so the thrust setpoint and the next cycle stay consistent.
  - positionLost(now_us), kPositionLossMax_us = 1 s, _position_accepted_us (set in enter() and on a non-held updatePosition), RateInput::now_us (0 = never lost). While lost, updateRate() uses q_d = level at the current yaw, no yaw rate and no rate feedforward, and the thrust increment targets the hover thrust of the latched position config (MC_INDI_THR_HOV, kept in setPositionConfig).
- ModeActivation.hpp: class ConfigLatch (changed(), apply(cycle_running)), stopAllowed(armed, mode_active).
- McIndiControl.cpp/.hpp:
  - parameter_update -> updateParams() + `_config_latch.changed()`; updateConfiguration() runs from `_config_latch.apply(_cycle_running)` (after the activation update, before enterMode in the same Run), so while the cycle runs nothing is applied. init() still applies once.
  - updateConfiguration(): rate config validated like the position config (event mc_indi_control_rate_config_invalid on a refused set after a valid one, flag stays true once valid); `_parameters_valid` (MC_INDI_W_MAX > 0, THR_MDL_FAC in (0, 1]) latched there, evaluateReadiness no longer reads the live params. `_rate_config_valid` is kept.
  - evaluateReadiness(): while active and running, positionLost() -> reason 7. Nothing else is done by the module: the commander does the mode switch on the arming check reply, and the module's activation ends when nav_state changes. runRate passes now to the cycle.
  - px4::atomic_bool _stop_refused, written in Run() from stopAllowed(_armed, _mode_active); static stopRefused(); mc_indi_control_main returns PX4_ERROR with a message for "stop" while it is set, before ModuleBase::main.
- docs/en/flight_modes_mc/indi.md: reason 1 and 7 rows, new sections Position Loss, Parameter Changes, Stopping the Module.

## Tests (/tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482, binaries run directly)
Before (C6A head): IndiControlCycle 52, IndiAllocator 39, ModeActivation 10, others unchanged.
After: IndiControlCycle 59 (+7), IndiAllocator 39 (two tests extended), ModeActivation 14 (+4); IndiPositionLoop 65, IndiRateLoop 28, MeasuredRotor 15, EstimatorResets 5, SetpointHold 14, IndiAccelControl 71, indi_rate_control_test 83 unchanged. All pass. Totals: the C5 set 353 -> 360 (+7); ModeActivation 10 -> 14 (+4); EstimatorResets 5, SetpointHold 14 unchanged.
New tests:
- RateConfigTest.DefaultsAreValidAndNonFiniteOrNonPositiveGainsAreNot (NaN/inf/zero/negative G1, K, G2, P gain, time constant, max increment; G2 = 0 valid).
- IndiControlCycleTest.InvalidRateConfigIsRefusedAndThePreviousOneKept (second cycle with the good config is the reference; outputs equal over 50 cycles with a rate error).
- IndiControlCycleTest.AnAllocationThatCannotBeUsedRepeatsTheLastCommand (geometry made invalid after 100 cycles: command and state equal the last ones, not zero, thrust setpoint unchanged, then a valid geometry follows again).
- PositionLossTest x4: held for 0.9 s with the tilted setpoint and above-hover thrust, level and hover thrust after the bound; an accepted cycle ends the loss; no cycle at all is lost 1 s after entry (boundary exact), a new entry restarts it; level keeps the heading (yawed vehicle, no rate setpoint).
- IndiAllocatorTest: NonFiniteInputGivesNoNonFiniteOutput and NotConfiguredGivesNoCommand expect command_usable false; InvalidMeasuredStateIsReported expects command_usable true with valid false.
- ModeActivationTest: ConfigLatch x3 (update while running applied once after stop; update while not running applied at once; several updates), stopAllowed truth table.

## Break-checks (each alone, rebuilt, run, restored; final run all passing)
- setRateConfig without the validity check -> InvalidRateConfigIsRefusedAndThePreviousOneKept fails.
- isValidRateConfig returns true -> that test and RateConfigTest fail.
- hold removed (`if (false)` around the command_usable branch) -> AnAllocationThatCannotBeUsedRepeatsTheLastCommand fails.
- positionLost always false -> 4 PositionLossTests fail.
- level attitude not used while lost -> TheLastSetpointIsHeld... fails. Hover thrust not used -> same test fails. Yaw not kept (identity) -> LevelKeepsTheHeadingOfTheVehicle fails.
- _position_accepted_us not updated on an accepted cycle -> 2 PositionLossTests fail. Not set at entry -> NoPositionCycleAtAll... fails.
- ConfigLatch applying while the cycle runs -> 2 ConfigLatchTests fail.
- stopAllowed returns true -> StopAllowedTest fails.
- command_usable always true -> IndiAllocatorTest.NonFiniteInputGivesNoNonFiniteOutput fails; command_usable = valid -> IndiAllocatorTest.InvalidMeasuredStateIsReported fails. (A first cycle-level non-finite-input test was conditional on the flag and did not catch the "always true" break, so it was removed in favour of the allocator-level checks.)

## Build, format
- check_code_style.sh clean on all changed C/C++ (fix_code_style.sh reflowed one comment). Diff grepped for project ids/paths: none.
- SITL: ninja -C build/px4_sitl_indi px4 (PYTHONPATH for kconfiglib), links, no errors. No simulation run.

## Compile-only (McIndiControl shell has no harness)
- Run() wiring: ConfigLatch call site (param update -> pending, apply after the activation update and before enterMode), `_stop_refused` store, readiness reason 7 while active (positionLost), `input.now_us`, the rate config event.
- mc_indi_control_main interception of "stop" (strcmp, get_instance, atomic read from the shell thread). Not run in SITL: no armed-stop or armed-position-loss sequence, no commander failsafe interplay observed.

## Open
- Position-loss recovery: when valid estimates return before the commander has switched, the position loop output (own state, not updated during the loss) replaces the level setpoint at once; no ramp. Not tested in SITL.
- "Hover thrust estimate" is MC_INDI_THR_HOV (the config value), not an online estimate; the module has no estimator.
- A race remains between the stop check and arming in the same instant (stop passes while disarmed, arm just after); the owner accepted the crash window.
- reason 7 while active is reported with the same code as the entry one; the docs row says so. A separate code would change the event enum.
- Item 11 does not hold the last valid allocation across a reset (reset() restarts from zero command and the shell publishes NAN on stopAndReset): intended, the hold is reset with the cycle.

## Disagreements with the spec
- Gate is command_usable, not allocation.valid (see Found), otherwise an rpm loss would freeze the motors.
- Stop interception is in mc_indi_control_main, not custom_command (custom_command is not reached for stop); no ModuleBase change.
- Latch applies whenever the cycle is not running (also mode selected but not yet entered), not only while inactive: no output depends on it yet, and entry then always sees the new config.
