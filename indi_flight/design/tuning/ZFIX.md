# ZFIX: collective sized from the measured thrust axis (D-OWNER-Q58 item 2)

Firmware commit 46dc60edf1 on pr/indi-control (worktree /tmp/indi_pr_control, not pushed).
Files: src/lib/indi_accel_control/indi_accel_control.cpp (+6/-1), IndiAccelControlTest.cpp.

## Diff in words
The thrust was `constrain(|t_c| / (gain * k), thr_min, thr_max)`. It is now
`constrain(-t_c . z_b / (gain * k), thr_min, thr_max)`, with z_b = R.col(2) of in.q, the measured attitude
(`R(q)` built at the top of update(), also used for t_f and a_f). The attitude setpoint still comes from t_c:
`body_z_d = -t_c / |t_c|`, so the direction is unchanged. `c = |t_c|` is kept as the norm for the clamps,
body_z_d and the rate feedforward.

## Consumers of c and clamps
- Tilt limit (h_max from t_c,z), kMinUpThrust floor on t_c,z, z_only direction replacement: before c, unchanged.
- c_max / c_min branches act on |t_c| as before (they bound the desired force and keep the direction). The
  projection is <= |t_c| <= c_max, so the upper bound still holds. With a level attitude the thrust no longer
  reaches thr_max when only |t_c| exceeds c_max (it is the vertical part), by design.
- Projection <= 0 or tiny (measured attitude far from the demand, e.g. roll > 90 deg): the existing
  `constrain(..., thr_min, thr_max)` gives thr_min; no new clamp. With thr_min 0 the thrust can reach 0 there.
- coll_clamped = clamped || thrust <= thr_min || thrust >= thr_max: unchanged, so a projection at the minimum
  sets it and freezes the blend (anti-windup) as before.
- Model path: _thrust_prev = thrust (the applied collective) feeds u_model, so it follows the change.
- Gap remover / allocator: thrust_z_increment = -thrust - thrust_z_meas, both along the body z axis; the
  projection is the consistent quantity. Reported thrust (output.thrust) is the projected one.
- Rate feedforward (j / c, kMinThrustForFf) uses |t_c|, the magnitude of the direction vector: unchanged.
- Steady state (measured tilt = desired tilt): projection = |t_c|, identical to before.
- Residual: with a persistent tilt error the vertical balance is not exact (c cos(measured) vs g), the INDI
  increment (a_c - a_f) corrects it as before.

## Tests (src/lib/indi_accel_control/IndiAccelControlTest.cpp)
New: CollectiveFollowsMeasuredThrustAxisOnTiltStep (level, 30 deg demand: thrust = g/g_t, not g/cos30),
CollectiveProjectsOnTiltedMeasuredAttitude (15 deg measured pitch: thrust = g - a_c . z_b, = -t_c . z_b),
CollectiveBelowMinimumWhenMeasuredAttitudeFarFromDemand (roll 100 deg: projection < c_min, thrust = thr_min).
Updated (they encoded thrust = |t_c| with a level measured attitude and a tilted/clamped t_c; the thrust is now the
vertical part): ThrustSaturationKeepsVertical (first case thrust = z / g_t), IndiAccelZOnlyTest.
CollectiveLimitsApplyNoTiltLimit (max case thrust = -t_c,z / g_t), VerticalFloorAndMinCollective
(thrust = c_min / g_t). Norm and direction assertions of those tests are unchanged.

## Break-check
Line set back to the norm (`thrust_along_z_b = c`): 6 FAILED, 60 passed: the 3 new tests and the 3 updated ones.
Restored: 66 passed, 0 failed.

## Counts (unit binaries, Docker px4-indi-sim, build/px4_sitl_test in the worktree; /tmp/indi_pr_control_build_s293
no longer existed, /tmp/indi_pr_pydeps also gone)
IndiAccelControl 66 (63 + 3 new), MeasuredRotor 15, ModeActivation 6, IndiAllocator 30, IndiPositionLoop 48,
IndiRateLoop 27, EstimatorResets 5, SetpointHold 14, IndiControlCycle 17: 228 passed, 0 failed.
Tools/astyle/check_code_style.sh on both changed files: clean.

## SITL
`make px4_sitl_indi` in the worktree (run_wt_control.sh), IndiAccelControl rebuilt, bin/px4 relinked.
build/px4_sitl_indi/bin/px4 sha256 c7a23bd98cd7c4eeab770a8a2913fe698ff3011af6f28eae1ec802829f374548.
The binary also contains the uncommitted S402 diagnostic diff of the worktree (extra IndiControlStatus fields).
Not flown: the climb reduction on tilt steps is unverified in flight.
