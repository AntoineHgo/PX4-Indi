# Collective thrust fix, second key (commit 46dc60edf1 on pr/indi-control)

Verdict: AGREES. No BLOCKER, no MAJOR. Four MINOR points, none needs to be fixed before the flight.

Reviewed against the owner specification only (c = -t_c . z_b on the measured attitude, direction of the setpoint unchanged, no new clamp). The author's notes were not read before this verdict.

## 1. Source of z_b, frames, signs

- indi_accel_control.cpp:315-316: `q = in.q.normalized()`, `z_b = R.col(2)`, computed at the top of update() from this cycle's input. The same R feeds a_f (R * f_bf) and t_f, so the projection and the INDI increment use one attitude.
- The caller passes the measured vehicle attitude: McIndiControl.cpp:355 and :421 `Quatf(_attitude.q)`, then IndiPositionLoop.cpp (`accel_input.q = q`, normalised input.q). The attitude setpoint (q_d) is only an output of update(); it is never read back into z_b.
- Sign: NED, level vehicle, z_b = (0,0,1), t_c = (0,0,-g): `-t_c.dot(z_b)` = +g, positive upward. This matches the header convention t = -c z_b (hpp:39). Confirmed numerically by the tests below.
- Line 495 evaluates after the tilt limit and the c_max / c_min scaling, on the final t_c, so the projection is of the limited vector. Since projection <= |t_c| <= c_max after the clamp, `thrust >= _thr_max` can only be reached when the vehicle is aligned; the constrain upper bound is redundant but harmless.

## 2. Consumers

- u_model = _thrust_prev * _mean_thrust_per_command (cpp:369), _thrust_prev = thrust (cpp:521). Both sides of the blend (u_model_f, u_meas_f) are now body-z thrust magnitudes: consistent, and more consistent than before (mean_u measures thrust along the body axis, not the norm of the desired vector). Anti-windup, delay line and gap remover need no change.
- IndiControlCycle.cpp:202 `thrust_z_increment = -thrust - thrust_z_meas`: thrust_z_meas is the allocator thrust along body z, so the increment now compares like with like (before: a norm against a body-z quantity on a tilt step). Correct.
- reset() (cpp:180) and IndiPositionLoop::reset (`_output.thrust = collective_thrust`) set the thrust directly and are not touched. After reset q_d = q measured, so the first cycles have projection = norm to second order. setAppliedThrust (cpp:279) converts a magnitude to the same units: unused by the module, still consistent.
- Rate feed-forward (cpp:512-513) keeps c = |t_c| and body_z_d = -t_c / c (cpp:501): correct, the jerk rotates the direction of t_c, which is a norm quantity. No change wanted.
- c_max / c_min scaling stays on |t_c| (cpp:441-480): correct, these limit the desired vector; the projection is then bounded by the same limits.
- coll_clamped (cpp:498) = `clamped` (norm clamps) OR `thrust <= _thr_min` OR `thrust >= _thr_max`. Behaviour change: (a) with a large attitude error, projection <= 0 makes thrust = _thr_min, so the blend is frozen (right: the collective is not tracking the demand); (b) a norm clamp can flag while the projected thrust is still below the maximum: the blend freezes slightly more often than needed, conservative. Both acceptable.
- Ground, take-off ramp, landed: this module has none; McIndiControl.cpp:215 refuses the mode when landed/ground_contact, and entry goes through reset(), unchanged. No behaviour change found there. z_only is a library-only path (no consumer in src/ outside the library and its test); its projection onto a level body z gives the vertical part, as the modified test expects.
- Reported thrust: out.thrust is the projected value; out.t_c.norm() is unchanged. Status fields in McIndiControl come from the allocator, not from out.thrust, no inconsistency.

## 3. Tests, break check

Counts (Docker, build/px4_sitl_test, up to date with the commit): unit-IndiAccelControl 66 pass (includes the 3 new tests), IndiAllocator 30, IndiControlCycle 17, IndiPositionLoop 48, IndiRateLoop 27, MeasuredRotor 15. Total 203, 0 failures; ctest 6 of 6 suites.

Break check: line 495 changed to `t_c.norm()` (sed), rebuilt, run. 6 tests fail: the 3 new ones (CollectiveFollowsMeasuredThrustAxisOnTiltStep, CollectiveProjectsOnTiltedMeasuredAttitude, CollectiveBelowMinimumWhenMeasuredAttitudeFarFromDemand) and the 3 modified ones (ThrustSaturationKeepsVertical, IndiAccelZOnlyTest.CollectiveLimitsApplyNoTiltLimit, VerticalFloorAndMinCollective). IndiPositionLoop (48) and IndiControlCycle (17) still pass with the norm, so those suites do not guard this behaviour (see MINOR 3). Restored with `git checkout -- src/lib/indi_accel_control/indi_accel_control.cpp`; `git diff` of the worktree is byte-identical to the diagnostic diff taken before (4 files: IndiControlStatus.msg, IndiControlCycle.hpp, McIndiControl.cpp, McIndiControl.hpp); rebuilt, 66/48/17 pass again.

Assertion quality: the new tests assert values, not just run. Tilt step: thrust = g / g_t at 30 deg demanded, and below the norm-based value by more than 0.05. Tilted attitude: independent expected value g - a_ref . z_b, plus the projection identity. Far from demand: thrust equals the minimum 0.1 while the projection is below it. The modified tests are legitimate: the expected values changed from the norm (thr_max, c_min / cos(tilt)) to the vertical part, which is what the specification gives at a level attitude; the thr_max case is still asserted in the second half of ThrustSaturationKeepsVertical.

## 4. F-10 style

Comment at cpp:491-494 explains why (lag, g / cos(tilt), low projection), is short, has no project ids. Name `thrust_along_z_b` explicit. Test comments short and factual. astyle with Tools/astyle/astylerc (3.1) on both files: unchanged. Line length within 120.

## Findings

MINOR 1 (indi_accel_control.hpp:39-46): the header block still describes only `t = -c z_b` and `z_b,d = -t_c/|t_c|`; the new rule (collective = -t_c . z_b, measured z_b) is documented only in the cpp comment, and `c` in the rate feed-forward line is |t_c|. One table line would remove the ambiguity.

MINOR 2 (cpp:495-497, MC_INDI_THR_MIN min 0 in mc_indi_control_params.yaml): with the parameter at 0 and a measured thrust axis more than 90 deg from the demand, the collective goes to 0. The allocator gives torque priority (it scales the thrust increment first, IndiAllocator.cpp:361-370), but at idle the roll/pitch authority is one sided. With the default 0.12 there is headroom. Not a defect of the change (owner decision, no new clamp), but worth stating in the flight notes: no thrust assistance for recovery from tilts above 90 deg, and keep MC_INDI_THR_MIN above 0 for flights.

MINOR 3 (tests): no test covers (a) the projection in z_only with a tilted measured attitude, (b) coll_clamped / blend freeze when the projection is at or below _thr_min, (c) rate feed-forward still using |t_c|. Also the third new test builds its demand through the vertical floor (a_f = 0 at 100 deg roll is not a physical state with thrust g along z_b); it is valid as a unit case for projection <= 0, not as a flight scenario. CollectiveLimitsApplyNoTiltLimit lost its "thrust reaches the maximum" check in the z_only path (aligned maximum is still covered in ThrustSaturationKeepsVertical).

MINOR 4 (cpp:498): coll_clamped freezes the blend also when only the norm clamp is active and the projected thrust is below the maximum (see section 2). Conservative, no action.
