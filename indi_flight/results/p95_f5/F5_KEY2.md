# F5 key 2: xy velocity integral (D-P95-F5-DESIGN), independent review

Reviewed: git -C /tmp/indi_pr_control_f5 diff bb1063494f..51552f0957 against DECISIONS.md lines 437-447. Author README not read.

VERDICT: AGREES WITH MINORS

No BLOCKER. No MAJOR. Five MINOR.

## Spec check (1)
- Horizontal velocity error integral added to the xy acceleration demand only (z untouched): IndiPositionLoop.cpp:202-203, :244-247. OK
- Gain = MC_INDI_XY_VI_Z x MC_INDI_XY_VP: McIndiControl.cpp:102. OK (0.2 x 2.4 = 0.48 1/s^2)
- Clamp 1 m/s^2 on the magnitude (direction kept): IndiPositionLoop.hpp kVelocityIntegralLimit_m_s2, setVelocityIntegral(). OK
- Frozen on entry jerk limit, allocator saturated, tilt limited, thrust limited: IndiPositionLoop.cpp:239-242. OK
- Cleared when landed (:197-199, and not integrated while landed :246) and on reset() (:128). OK. Disarm/kill goes through enter() without retention, so it starts at zero. OK
- Kept over a short stock exit like the motor gains: IndiControlCycle.cpp retainLearned() / enter(), same 10 s window, restored after reset(), still subject to the entry jerk limit. OK

## Control law (2)
- Error = local_setpoint.vx/vy (velocity setpoint after the position P loop, feed-forward and the xy limit, NED) minus measured NED velocity: correct sign and frame. Integral is applied in the next cycle (state updated after the demand is formed): fine.
- Anti-windup tests are consistent with the accel loop: tilt test mirrors indi_accel_control.cpp:447 (h > -t_c.z * tan(tilt_max), t_c.z negative up, clamp leaves h = h_max, 1e-3 margin catches it). Thrust test uses the output thrust that is already constrained to [thr_min, thr_max]. Neither never releases nor always triggers at hover (sim airframe thr_min 0.05, hover 0.137; default thr_min 0.12 vs hover 0.5).
- Gain: slow zero 0.2 rad/s vs velocity crossover ~VP = 2.4 rad/s, ratio 12, phase cost atan(0.2/2.4) = 4.8 deg, matches the <= ~6 deg claim. Inner closed loop (Kv s + Ki)/(s^2 + Kv s + Ki) has poles -0.22 and -2.18, zero -0.2: near cancellation, so the position loop phase at its crossover (XY_P 0.6 or 1.2) changes by < 2 deg versus P only. Slow tail time constant ~ Ki/Kv^-1 = 5 s (not a stability issue).
- Hold/mission/offboard: with velocity feed-forward the error is small when the accel loop tracks a_ff; a sustained lag winds the integral up to the 1 m/s^2 clamp exactly as the stock integral does, and unwinds on the opposite error. Acceptable. Position hold: integral drives the position error to zero (v_sp = P e_p, steady state needs I = -d), no steady offset.

## Findings
1. MINOR IndiPositionLoop.cpp:242 (limited): the freeze is not directional. While tilt/thrust is limited the integral is held even when the error would reduce it, so a clamped 1 m/s^2 value after a limited maneuver stays until the limit releases. Spec says "frozen", so conforming; stock uses back-calculation. Allowing |I| to shrink while limited would be the usual form. Not covered by a test either way.
2. MINOR IndiPositionLoop.cpp:202-203 / :244-246: when the xy velocity setpoint is NaN (offboard acceleration-only setpoint), the error is non-finite so integration pauses, but the stale integral is still added to the acceleration demand. Harmless in size (<= 1 m/s^2), but a value accumulated earlier in another sub-mode keeps acting. Consider zeroing or documenting.
3. MINOR McIndiControl.cpp:102 and IndiPositionLoop.hpp:72: gain composition (VI_Z x VP) has no unit test (the module class is not unit-tested), and Config default 0.48 duplicates param default 0.2 x 2.4, so changing either default silently desynchronises the comment "0.48 1/s^2". Also no test covers a lagging feed-forward trajectory winding the integral.
4. MINOR IndiPositionLoop.cpp:239: the position loop uses tilt_max_rad as configured, the accel loop clamps it to kMaxTiltLimit (1.5 rad); isValidPositionConfig accepts up to pi/2 (1.5708), so for tilt in (1.5, 1.5708) the tilt test never fires. Practically irrelevant (86+ deg).
5. MINOR style (F-10): no project ids or paths found in the diff; comments short. The parameter name MC_INDI_XY_VI_Z reads as a vertical-axis parameter (neighbours MC_INDI_Z_P, MC_INDI_Z_VP use Z as axis); the name is fixed by the spec so only a note, a name like MC_INDI_XY_VI_FREQ would be clearer. Config field velocity_xy_integral_gain has no unit in the name (like its neighbours, unit is in the doc comment).

## Tests (3)
Built in Docker px4-indi-sim, copy of the worktree at /tmp/f5k2_src (git metadata replaced, original worktree untouched), build dir /tmp/f5k2_build, -j8, config px4_sitl_test. Baseline: unit-IndiPositionLoop 59 passed, unit-IndiControlCycle 38 passed.
Breaks (each reverted from the original files before the next), result:
- B1 tilt_limited removed from `limited`: FAILED VelocityIntegralIsHeldWhileTheTiltIsLimited (plus one unrelated cycle test)
- B2 velocity error sign flipped: 4 position-loop tests + ReentryWithinTheKeepWindow fail
- B4 thrust_limited removed: FAILED ...HeldWhileTheCollectiveThrustIsAtALimit
- B5 allocator_saturated removed: FAILED ...HeldWhileTheAllocatorIsSaturated
- B6 landed no longer blocks integration: FAILED ...IsClearedWhileLanded and LandedClearsTheVelocityIntegral
- B7 landed no longer clears: same two fail
- B8 clamp 1 -> 100 m/s^2: FAILED IsLimitedInMagnitude, SetVelocityIntegralIsLimited...
- B9 retained integral not restored on re-entry: FAILED ReentryWithinTheKeepWindowKeepsTheVelocityIntegral
- B10 dt dropped from the integration: 2 tests fail
- B11 integral also added to z: FAILED ...AddsToTheHorizontalAccelerationOnly
- B12 tilt margin loosened to +20 %: FAILED ...HeldWhileTheTiltIsLimited
All 11 effective breaks were caught (a first B1 attempt did not compile, -Werror unused variable, and was redone). Worktree: git status clean, no commits made.
