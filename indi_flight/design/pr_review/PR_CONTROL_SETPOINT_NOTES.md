# Setpoint source fix for the INDI mode (pr/indi-control)

Worktree /tmp/indi_pr_control, branch pr/indi-control, parent 746546e2fd, not pushed.
Commit f65b3a6227: `fix(mc_indi_control): request offboard setpoints for the registered mode`.
Trailer `Assisted-by: Claude Sonnet` only. Files: src/modules/mc_indi_control/McIndiControl.cpp (+1 line,
`request.request_offboard_setpoints = true;` in registerMode()).

## NaN handling of a position-only trajectory_setpoint (read, no code added)
- McIndiControl.cpp:357-362 copies position, velocity, acceleration, yaw, yawspeed into the trajectory; jerk is not
  copied, so it keeps the NaN default (IndiPositionLoop.hpp:85).
- SetpointHold.cpp:44-56 isUsable(): per axis, any of position/velocity/acceleration finite is enough, xy pairs must
  agree. Position-only passes; all-NaN is not used and holds at the estimate (SetpointHold.cpp:83-107).
- IndiPositionLoop.cpp:101-107 hands the NaN fields to the stock PositionControl, which treats NaN velocity,
  acceleration and yaw as not set (stock behaviour, unchanged); its output acceleration is finite.
- a_ff NaN becomes 0 (lib/indi_accel_control/indi_accel_control.cpp:329-330), NaN jerk falls back to the
  a_ff difference (:339), yaw NaN keeps the yaw of q (:496), yawspeed NaN becomes 0 (:520).
- Existing tests: IndiPositionLoopTest YawSetpointAndYawRateAreOutputs (yaw, yawspeed NaN),
  SetpointHoldTest UsableSetpointNeedsEveryAxisAndXyPairs. No new test added (nothing was broken).

## Results (Docker, bench/run_wt_control.sh)
- Unit tests: EstimatorResets 5, IndiAccelControl 63, IndiAllocator 19, IndiControlCycle 13, IndiPositionLoop 36,
  IndiRateLoop 27, MeasuredRotor 15, SetpointHold 14 = 192 passed, plus functional-IndiAllocatorEffectiveness
  (ctest 9/9 passed). One stale EstimatorResets binary failed until rebuilt; passes after `ninja`.
- `make px4_sitl_indi`: 24/24 linked bin/px4. `make px4_sitl_test`: all 279 targets built.
- `make format`: "Format checks passed", no file changed.
- `git diff main --stat`: no stock module (mc_pos/att/rate_control, commander, control_allocator, mavlink) touched.

## Unverified
- No SITL flight: that the commander now publishes accepts_offboard_setpoints and a LOCAL_NED setpoint reaches
  the mode at the sender rate is not tested here.
- Position-only setpoint through the whole module (SetpointHold into IndiPositionLoop with NaN velocity and
  acceleration) is judged by reading, no single test covers it.
