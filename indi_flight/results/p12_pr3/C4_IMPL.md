# P12 C4 implementation (S485)

Commit: f90b26eabe on pr/indi-control (parent ae07ae5f55), `fix(mc_indi_control): bridge a stale rpm with the allocator's actuator model`.

## Found
- Convention command -> state: state = gain(i) * command (allocate: u_state = constrain(u_unclipped, 0, gain), u_cmd = u_state / gain; base clamp [0, gain]). Model state is in command units, so stale u_state(i) = gain(i) * model_state(i).
- Ordering: updateRate advances the model inside allocator.updateGain (driven by _u_prev, the command sent last cycle) AFTER the old stale branch ran, so reading the model there would be one cycle late (and the gain used for the conversion pre-restoreOnUnusable). The weights/blend_complete do not depend on u_state, so updateRate is split: weights loop, updateGain, then the u_state loop. The model read is therefore the current cycle's one, the same timing the gain estimator pairs with u_meas.
- Deviation/addition vs spec: the recovery blend start (_blend_start_state) is now the model value of the cycle the blend begins (it was _u_state_prev), otherwise the blend would start from a value that is not the one held during the stale window.

## Changes
- IndiAllocator.hpp ~l.145: `const Vector4f &actuatorModelState() const` (command units).
- IndiControlCycle.cpp updateRate ~l.213-272: split loops; stale value and blend start use gain * actuatorModelState after updateGain.
- IndiControlCycle.hpp updateRate doc and McIndiControl.cpp ~l.210 comment: now say allocator actuator model.
- IndiControlCycleTest.cpp: Rotor fixture tracks an independent first order model (model_state, command_prev, tau 0.05 set explicitly) updated in step(). Rewritten to assert the model value: MotorWithoutUsableRpmTakesTheModelledState..., StaleMotorStaysModelledForTheWholeLoss, EveryMotorWithoutUsableRpmIsModelled..., RecoveredRpmIsHeldBack..., ABreakInTheRecoveryRestartsTheHold, RecoveredRpmIsBlendedInOnALinearRamp... (these 6 failed with the code change before the rewrite). New: StaleMotorStateFollowsACommandStepWithTheModelTimeConstant (position step while motor 2 stale: first cycle old command, 1 cycle later < 10 % of step, matches model each cycle, 40-80 % of step after one tau), StaleMotorStateIsTheModelTimesTheGainOfThatMotor (learned gain != 1).

## Tests (/tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482)
Before: IndiControlCycle 46. After 48. IndiAllocator 39, IndiRateLoop 28, indi_rate_control_test 80, IndiAccelControl 71, IndiPositionLoop 62, MeasuredRotor 15 unchanged. All pass (343).

## Break-checks (each alone, rebuilt, run, restored)
1. stale branch back to _u_state_prev -> 7 fail (the 6 rewritten + new step test).
2. no gain factor -> only the units test fails.
3. model read before updateGain (one cycle late) -> step test and linear-ramp test fail.
Restored: 48/48.
Not break-checked: the blend-start choice beyond the ramp test above (late-model break covers it).

## Build, format
- fix_code_style / check_code_style clean on mc_indi_control. Diff grepped for project ids/paths: none.
- SITL: run_wt_control.sh -n c4build ... ninja -C build/px4_sitl_indi rc 0 (px4 relinked, no warnings).
- Not simulated: no SITL flight; G3/G5 overturn check not done.
