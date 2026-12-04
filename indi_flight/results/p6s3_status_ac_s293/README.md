# Commanded acceleration in indi_control_status (status only)

Worktree /tmp/indi_pr_control, branch pr/indi-control, parent f65b3a6227, commit 9d52af48d5.

- The loop already returned a_c as IndiPositionLoop::Output::acceleration_setpoint_m_s2 (accel_output.a_c, accel_only: a_c = a_ref, NaN -> 0).
  a_c has no tilt or thrust limit; only the velocity-setpoint limits of the stock P-loop shape it. Said so in the msg comment.
- New field: msg/IndiControlStatus.msg  float32[3] acceleration_setpoint (NED, m/s^2).
- Plumbing: IndiControlCycle::accelerationSetpoint() (reads _position_output, NaN until a non-held position cycle since enter())
  -> McIndiControl::publishStatus. NaN chosen over 0 because 0 is a valid command and the other status fields cannot tell it apart.
- Tests added: IndiPositionLoopTest.AccelerationSetpointIsPositionAndVelocityErrorThroughTheGains,
  IndiControlCycleTest.AccelerationSetpointIsNaNUntilThePositionLoopHasRun.
- Build: separate dir /tmp/indi_pr_control_build_s293 (px4_sitl_test config, ninja), the sim container build was not touched.
  Targets unit-IndiPositionLoop/ControlCycle/Allocator/RateLoop/EstimatorResets/SetpointHold/MeasuredRotor/IndiAccelControl + modules__mc_indi_control (compiles McIndiControl.cpp).
- Counts after change: PositionLoop 37 (was 36), ControlCycle 14 (was 13), Allocator 19, RateLoop 27, EstimatorResets 5, SetpointHold 14, MeasuredRotor 15, IndiAccelControl 63; all pass.
- Break check: a_c -> a_f in IndiPositionLoop.cpp and accessor returning zeros in IndiControlCycle.cpp: 7 PositionLoop tests (incl. the new one) and 2 ControlCycle tests (incl. the new one) FAILED; restored, 37/37 and 14/14 pass.
- Format: Tools/astyle/check_code_style.sh clean on the 5 changed C++ files.
- Not verified: px4_sitl_indi / board firmware build, uORB message in a flight, logger output (topic already logged at 50 ms in logged_topics.cpp).
