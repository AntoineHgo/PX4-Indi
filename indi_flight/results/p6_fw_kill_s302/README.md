# P6 firmware change: stop and reset on kill and disarm (D-OWNER-Q45, S302)
Worktree /tmp/indi_pr_kill, branch pr/indi-control-kill (from pr/indi-control 9d52af48d5), commit b4d7e0a981 (not pushed).
Message `feat(mc_indi_control): stop and reset on kill and disarm`, trailer `Assisted-by: Claude Code (sonnet)`, no Co-Authored-By.

## Files (src/modules/mc_indi_control)
| file | lines |
|---|---|
| ModeActivation.hpp (new) | +76 |
| ModeActivationTest.cpp (new) | +131 |
| McIndiControl.cpp | +24 -11 |
| McIndiControl.hpp | +9 -1 (net 10 changed) |
| CMakeLists.txt | +2 |
Total 5 files, +243 -11.

## What changed
- ModeActivation (header-only, no uORB): update({armed, mode_selected, actuators_killed}) -> active = selected && armed && !killed; entered / left edges; left_by_kill_or_disarm = left && (killed || !armed).
- McIndiControl::Run: the vehicle_status block now only stores _armed and _mode_selected; actuator_armed (kill || lockdown) is read into _actuators_killed; ModeActivation decides _mode_active. entered -> configureMode() (as before); left -> _cycle_running = false (as before); left by kill or disarm -> one forced publishStatus with an empty RateOutput (mode_active false, outputs_published false).
- McIndiControl::publishStatus: new `force` argument skips the 10 ms limit; outputs_published = _mode_active && ... (was true only while active anyway, so no change in the active path).
- Stop: runRate/publishMotors only run while _mode_active, so no actuator_motors after the kill or disarm. Restart: _cycle_running false makes the existing enterMode() run again (states from the measured rotor speed, _resets.sync); enterMode/IndiControlCycle::enter not touched, no duplicated initialisation.
- Fields: lockdown and kill (this branch has no manual_lockdown); termination not included (flag not in the spec).

## Tests (ModeActivationTest, 6)
EntersWhenSelectedAndArmed, KillStopsTheCycleAndReportsItOnce, DisarmStopsTheCycleAndReportsItOnce, KillReleasedWhileSelectedAndArmedEntersAgain, KillReleasedAfterModeChangeStaysInactive, OtherModeSelectedIsAnOrdinaryExit.
Break-check (restored after each, 6/6 pass again):
1. `active` without `&& !actuators_killed` (kill does not stop): FAIL KillStopsTheCycleAndReportsItOnce, KillReleasedWhileSelectedAndArmedEntersAgain (2 of 6).
2. `left_by_kill_or_disarm` forced false (no reset sample): FAIL KillStopsTheCycleAndReportsItOnce, DisarmStopsTheCycleAndReportsItOnce (2 of 6).
Counts (all pass): ModeActivation 6, EstimatorResets 5, IndiAccelControl 63, IndiAllocator 19, IndiControlCycle 14, IndiPositionLoop 37, IndiRateLoop 27, MeasuredRotor 15, SetpointHold 14, functional IndiAllocatorEffectiveness 3.
ctest (unit-*) also pass 1/1 each.

## Build
- Unit tests: px4_sitl_test config, ninja, /tmp/indi_pr_kill_build, via a copy of run_wt_control.sh that mounts /tmp/indi_pr_kill (copy kept in the session scratchpad, indi_project/ untouched); modules__mc_indi_control compiles McIndiControl.cpp.
- `make px4_sitl_indi` in /tmp/indi_pr_kill: 1912/1912, build/px4_sitl_indi/bin/px4 linked. /tmp/indi_pr_control not touched.
- Format: Tools/astyle/check_code_style.sh clean on the 4 changed C++ files (checked per file; `make format` itself not run).

## Normal entry/exit lines
Changed, behaviour equal: the `_mode_active = _armed && nav_state == _mode_id` computation and the was_active edge handling moved from the vehicle_status block into ModeActivation (same entered -> configureMode, left -> _cycle_running = false). enterMode, configureMode, runRate, publishMotors unchanged. Mode-change exit (kill off, armed) gives no status sample (test OtherModeSelectedIsAnOrdinaryExit).

## Unverified
- No flight/SITL run of the kill or disarm (9K/9R re-fly and the kill-release run are for the campaign).
- The Run() wiring (actuator_armed read, forced status) has no unit test; the break-check covers the decision class only.
- Reset sample carries the last acceleration_setpoint and current rotor fields, motor_command zeros.
- Timing: the kill is seen on the next Run() after actuator_armed updates (callback-driven by gyro, ~ms).

## Fix pass (KEY2 M1, m1, m2)
New commit e544a526e2 on pr/indi-control-kill (b4d7e0a981 not amended), message `fix(mc_indi_control): clear the motor output and the loop states at kill`, Assisted-by trailer only.
- Mixer check: FunctionMotors::updateValues keeps NAN for a non-finite control (NAN*2-1 is NAN), MixingOutput::output_limit_calc_single (mixer_module.cpp:543) returns _disarmed_value[i] for a non-finite value. So an all-NAN actuator_motors sample gives the disarmed output and replaces the latched sample.
- McIndiControl::stopAndReset (new, called only for left_by_kill_or_disarm): publishes one actuator_motors sample, every control NAN; calls _cycle.reset(); clears _rotor to the default Result (updateRotorState overwrites it later in the same Run); then the forced publishStatus. The sample therefore carries motor_command 0, motor_measured 0, masks 0, acceleration_setpoint NaN, setpoint_hold true (the entry state), mode_active false, outputs_published false.
- IndiControlCycle::reset (new, 1 line): enter(EntryState()), i.e. the existing entry initialisation with zero motor state and identity attitude, no duplicated logic. Normal re-entry still goes through enterMode as before.
- Normal exit (other mode selected, armed, no kill) takes the same branch as before: _cycle_running = false only, no NAN sample, no reset, no status sample (OtherModeSelectedIsAnOrdinaryExit still covers the decision).
- Test: IndiControlCycleTest.ResetClearsTheCommandAndTheAccelerationSetpoint (command 0, acceleration setpoint NaN, holding). Break-check: reset() made empty -> that test FAILED (1 of 15), restored 15/15.
- Counts (all pass): ModeActivation 6, IndiControlCycle 15 (was 14), EstimatorResets 5, IndiAccelControl 63, IndiAllocator 19, IndiPositionLoop 37, IndiRateLoop 27, MeasuredRotor 15, SetpointHold 14, functional IndiAllocatorEffectiveness 3. astyle check clean on the 4 changed files. make px4_sitl_indi in /tmp/indi_pr_kill: links bin/px4.
- KEY2 minors: m1 addressed (states reset at the edge), m2 addressed (sample consistent). m3 (wiring untested: NAN publish, forced status, _actuator_armed_sub) left, flight check only; the NAN sample is not unit tested. m4 (docs/en indi.md) left. m5 (evaluateReadiness bridge while killed) left, check in flight. M1 fixed by the NAN sample.
- Unverified: first publish after release is still at the entry cycle after enterMode; if enterMode keeps failing the motors stay NAN (disarmed output), which is the intended safe state. No flight run.
