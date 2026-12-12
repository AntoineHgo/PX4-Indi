# P9.5 F5: limited xy velocity-error integral (D-P95-F5-DESIGN)

Worktree /tmp/indi_pr_control_f5, branch pr/indi-control-f5 (from bb1063494f). Not pushed.
Commit: 51552f0957 `fix(mc_indi_control): remove a steady horizontal offset with a limited velocity error integral`
(one firmware commit, trailer Assisted-by: Claude). The ~428 uncommitted lines of the cut-off agent were checked against the design and kept;
only tests were changed (see below).

## Change
- IndiPositionLoop: integral of the horizontal velocity error (setpoint vx,vy minus measured) added to the horizontal acceleration setpoint; z untouched.
  Clamp: norm <= kVelocityIntegralLimit_m_s2 = 1 m/s^2 (direction kept). Frozen while still_limited (entry jerk limit), allocator_saturated,
  tilt at limit (horizontal t_c vs tilt_max), collective thrust at thrust_min/max (0.1 % margin). Cleared in reset() and while input.landed.
  Rejected (held) cycles do not integrate. The stock velocity integral gain stays 0 (set F gains unchanged).
- IndiControlCycle: PositionInput.landed passed through; the integral is retained in retainLearned() and restored in enter() only when the keep window
  applies (same path as the F2 motor gains); discardLearned()/disarm clears it (no keep). Config validity: gain finite and >= 0.
- McIndiControl: landed from vehicle_land_detected, gain = MC_INDI_XY_VI_Z * MC_INDI_XY_VP.
- Parameter MC_INDI_XY_VI_Z, rad/s, default 0.2, min 0 (off), max 2. Integral gain = 0.2 * MC_INDI_XY_VP(2.4) = 0.48 1/s^2.
  Why 0.2: the integral zero (Ki/Kp) sits a decade below the xy velocity-loop crossover (about Kp = 2.4 rad/s for the acceleration-loop-ideal plant),
  so the phase cost is atan(0.2/2.4) ~ 4.8 deg (design bound <= ~6 deg); 0.48 is close to the stock 0.4/1.8 ratio.
  Existing gains (XY_P, XY_VP, Z gains, ACT_TC) unchanged. PositionLoop tests that pin P-only behaviour set the gain to 0 in plainConfig().

## Tests (Docker px4-indi-sim via /tmp/f5_docker.sh, build dir /tmp/indi_pr_control_f5_build, ninja -j8)
PositionLoop 59 (was 48, +11), ControlCycle 38 (was 34, +4), AccelControl 69, Allocator 32, RateLoop 28, MeasuredRotor 15, rate_control_test 77: all pass.
astyle (Tools/astyle/check_code_style.sh) rc 0 on the 8 changed C++ files.

## Break-checks (break, build, run, restore; the worktree diff was compared byte-for-byte after each series)
| break | failing test(s) |
| integral not added to demand | AddsToTheHorizontalAccelerationOnly, LimitedInMagnitude, RemovesTheOffset... |
| integration step zero | 10 tests incl. RemovesTheOffset, Landed*, Reset*, Reentry* |
| clamp removed | VelocityIntegralIsLimitedInMagnitude, SetVelocityIntegralIsLimited... |
| clamp 1 -> 2 m/s^2 (after pinning 1.0 literal in tests) | same two |
| tilt limit not a freeze | VelocityIntegralIsHeldWhileTheTiltIsLimited (+ one unrelated hold test) |
| thrust limit not a freeze | VelocityIntegralIsHeldWhileTheCollectiveThrustIsAtALimit |
| allocator saturation not a freeze | VelocityIntegralIsHeldWhileTheAllocatorIsSaturated |
| entry jerk limit not a freeze | VelocityIntegralIsHeldWhileTheEntryJerkLimitIsActive |
| landed does not clear / does not stop integrating | LandedClearsTheVelocityIntegral, VelocityIntegralIsClearedWhileLanded |
| reset keeps the integral | ResetClears..., both Reentry... tests |
| non finite setVelocityIntegral accepted | SetVelocityIntegralIsLimitedAndIgnoresNonFiniteValues |
| integral not retained / not restored | ReentryWithinTheKeepWindowKeepsTheVelocityIntegral |
| restored without keep window | both Reentry... tests |
| landed not passed through the cycle | LandedClearsTheVelocityIntegral (cycle test) |
| negative gain accepted | NegativeVelocityIntegralGainIsNotAUsableConfiguration |
| non finite gain check removed | same (INFINITY case added; NaN alone was covered by the >= 0 check) |
Two first-pass breaks did not fail and were fixed in the tests: clamp limit doubled (tests compared against the constant; now literal 1.0) and
the finite-gain check (INFINITY case added). Two tilt/thrust breaks first failed to compile (unused variable) and were redone as `&& false`.

## SITL
`make px4_sitl_indi` in /tmp/indi_pr_control_f5 (Docker), ninja 48/48, parameters.xml contains MC_INDI_XY_VI_Z.
sha256 build/px4_sitl_indi/bin/px4: f9ac044fd2e82fa3d3aaf4956bbb7ef4b0d7fa55ceec660c21422e00dd711050 (built from 51552f0957).

## Unverified
- No flight/SITL result yet: the 5-2 offset draws (18, 100, 113) are not re-flown; G2 velocity/position PM with the integral not re-measured
  (0.2/2.4 phase cost is arithmetic, not measured).
- McIndiControl shell (landed from vehicle_land_detected, param conversion) is not unit tested (same as before); covered only by SITL.
- Retention at exit relies on retainLearned being called on an in-flight exit (existing path) and is cleared on disarm via discardLearned.
