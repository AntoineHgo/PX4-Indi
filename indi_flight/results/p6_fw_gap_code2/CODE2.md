# P6.FW.GAP.CODE2 (per-motor gain wired into allocator and module)

Worktree /tmp/indi_pr_control, branch pr/indi-control, not pushed.
Commits: 9b0755fc9f (allocator + allocator tests), 01d061f94c (cycle/module wiring, param, msg, cycle tests). Base c9dbfd53f2.

## Changed
- IndiAllocator: allocation in state space; limits [0, g_i]; Output.u_state (state the command should deliver),
  u_cmd = u_state / g_i. command() returns the state, inLimits() is a member using g.
- Frozen-onset restore (q57_literature item 3, left over from CODE1): ring of 16 gain samples (g, both LPF states)
  every 0.05 s; when rpm_usable of motor i goes true -> false, g_i and its LPF states return to the sample 12 periods
  (0.6 s) back, and the ring of that motor is overwritten with the restored values (a second onset cannot find the
  discarded drift). Ring is reset by resetGain().
- IndiControlCycle: RateInput.rpm_usable[4]; updateGain() at the start of updateRate (u_sent = previous command,
  saturated = previous allocation, usable = u_meas_valid && rpm usable); resetGain() through enter() (so also reset()
  and a restart); stand-in state for an invalid measurement and torque_allocated_prev use the delivered state of the
  previous command (u_state), not the raw command.
- McIndiControl: gain time constant and actuator model (MC_INDI_ACT_TC, MC_INDI_DELAY) set in updateConfiguration;
  rpm_usable = !stale && !frozen; status.motor_gain[4]. New param MC_INDI_GAIN_TC (default 0.3 s, 0.1-2.0).
- msg/IndiControlStatus.msg: float32[4] motor_gain.
- Stock modules: no diff (only src/modules/mc_indi_control and the IndiControlStatus msg changed).

## Tests (all unit tests of the module pass: Allocator 30, ControlCycle 17, RateLoop 27, PositionLoop 48,
MeasuredRotor 15, SetpointHold 14, EstimatorResets 5, IndiAccelControl 63)
New in IndiAllocatorTest: WeakMotorLeavesNoStandingControlError (0.7 motor, closed loop through allocate, error
< 0.01 on all four axes), OutputLimitsScaleWithTheGain, FrozenOnsetRestoresTheGainFromBeforeTheWindow.
Existing NominalMotorsKeepTheGainAtOne covers g = 1 +- 0.02 for nominal motors.
New in IndiControlCycleTest: WeakMotorGainIsEstimatedAndRestartedAtTheEntry, GainIsHeldWithoutUsableRpm.
One CODE1 test (GainIsHeldWhileTheMeasuredStateIsNotUsable) changed from exact equality to 1e-3: the restore moves the
held gain by the 0.6 s drift (1e-4 here).

## Break-checks (mutation, run, restore from a saved copy, final run green)
| Mutation | Caught by |
| u_cmd = u_state (no division by g) | OutputLimitsScaleWithTheGain, WeakMotorLeavesNoStandingControlError |
| limits left at [0, 1] | OutputLimitsScaleWithTheGain |
| restoreOnUnusable call removed | FrozenOnsetRestoresTheGainFromBeforeTheWindow |
Not break-checked: module-side wiring (param, status field, rpm_usable mapping, entry reset in cycle test only
loosely); cycle-level tests were not mutated.

## Format / build
Tools/astyle/check_code_style.sh on every changed .cpp/.hpp printed nothing (clean). `make format` itself not run.
Unit-test build /tmp/indi_pr_control_build_s293 builds with -Werror.

## Not done / unverified
- SITL px4_sitl_indi build in Docker (indi_project/docker/run.sh) NOT run (no budget). The module, McIndiControl.cpp,
  the yaml param and the msg field are therefore only compiled indirectly (unit-test targets do not compile
  McIndiControl.cpp). Needs that build before trusting the wiring.
- Cycle test WeakMotorGainIsEstimatedAndRestartedAtTheEntry is loose (gain 0.55-0.95) because the plant is open
  loop (fixed measurement); the exact 0.7 closed loop is in the allocator test.
- msg field docs/uORB graph and docs/en parameter text not touched.
- Restore uses a fixed 0.05 s ring period, so it assumes the cycle dt is far below that.
