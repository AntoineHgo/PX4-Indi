# Cause of the three IndiControlCycle failures (/tmp/indi_pr_control, head 5a474f6ce5)

Result: all three are TEST OUTDATED / wrong fixture. No firmware change proposed.
With the edited test file (uncommitted), IndiControlCycle passes 71/71 and check_code_style.sh reports nothing.
Runs: Docker, /tmp/run_p16_fc.sh (copy of run_p16.sh, IndiControlCycle only). Temporary firmware edits undone.

## 1. AttitudeResetOlderThanTheSetpointIsNotApplied: TEST OUTDATED
- The test says the setpoint is already in the new frame, but passes the OLD q to updatePosition and updateRate,
  and no heading reset. The reference model, snapped to q at entry, is correctly rotated by 30 deg
  (IndiControlCycle.cpp onAttitudeReset, 312b08256e): 30 deg x yaw P = the 1.46 rad/s.
- Run, guard of 312b08256e restored: old test passes; rewritten test fails with 1.457 rad/s.
- No double rotation in the module: the reference model is only propagated in updateRate, which runs after
  onAttitudeReset in the same runRate (McIndiControl.cpp:497-520); runPosition does not touch it.
  The held q_d is still protected by the timestamp test (position output time = module time of the position run).
- Stock mc_att_control_main.cpp:358 also skips its reference model when the setpoint is newer, after having
  propagated it once toward that setpoint. The INDI module differs on purpose (312b08256e).
- Test now: q_reset = delta_q * q, onLocalPositionReset (heading), position cycle, then attitude reset.
  Break-check, q_d rotated unconditionally: fails with 0.865 rad/s.

## 2. PositionLoss held / level thrust: TEST OUTDATED (fixture)
- thrust_setpoint = mean(u_cmd) = mean(u_state_i / g_i) (2a22765d8a). The position thrust and the allocation target
  are in u_state units. The fixture feeds u_meas = hover_u whatever is commanded, so the learned motor gain g drifts.
- Run with prints: position thrust constant 0.510609 through following and hold (the right quantity is held);
  g 0.573/0.610 then 0.527/0.616, command 0.865 then 0.895, saturated at the end of the hold.
  Level: target 0.431 = 0.5 x mean(g 0.765/0.958), command 0.508 because g and the motor commands are unequal.
- Test now: gain frozen at 1 (setGainTimeConstant(1e9f)); tolerances unchanged. Following and held = 0.9077.
- Break-check, thrust 0.5 on an invalid position: fails (difference 0.408).

## 3. LandedHasNoTorqueIncrement: TEST OUTDATED (fixture)
- Same cause: at cycle 149 g = 1.02/1.11/0.95/0.94, position thrust 0.4997, command 0.5032. The 1e-3 tolerance
  was absorbing this drift; it was not motor-command noise.
- Test now: gain frozen at 1, tolerance back to the original 1e-4.
- Break-check, landed thrust target x1.01: fails (difference 0.005).

## Not verified
- Attitude reset and local position heading reset arriving in different module cycles (hold yaw briefly old):
  hypothesis that it is harmless, no run.
- Thrust setpoint with learned gains other than 1 is no longer exercised by cases 2 and 3.
- Other test binaries not rerun (only IndiControlCycleTest.cpp changed); IndiRateControlTest still not compiled.
