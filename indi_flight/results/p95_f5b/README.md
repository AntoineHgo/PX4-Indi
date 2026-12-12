# P9.5 F5b: xy velocity-integral clamp 1.0 -> 2.0 m/s^2 (D-P95-F5D item 1)

Worktree /tmp/indi_pr_control_f5, branch pr/indi-control-f5 (the worktree was NOT on pr/indi-control; pr/indi-control is checked out
in /tmp/indi_pr_control at 51552f0957, same commit). Commit ba446c3aa1 on top of 51552f0957,
`fix(mc_indi_control): raise the horizontal velocity integral limit to 2 m/s^2`, trailer Assisted-by: Claude. Not pushed.
To bring pr/indi-control forward: fast-forward it to ba446c3aa1.

## Diff (3 files, +19 -4)
- IndiPositionLoop.hpp: kVelocityIntegralLimit_m_s2 1.f -> 2.f (constant, not a parameter; gain MC_INDI_XY_VI_Z unchanged).
- mc_indi_control_params.yaml: MC_INDI_XY_VI_Z description "limited to 1 m/s^2" -> "2 m/s^2" (text only).
- IndiPositionLoopTest.cpp: VelocityIntegralIsLimitedInMagnitude and SetVelocityIntegralIsLimitedAndIgnoresNonFiniteValues now pin 2.0
  (literal, not the constant); new test VelocityIntegralBetweenOneAndTwoIsKept (1.5 m/s^2 set value is kept, then a sustained error
  saturates at 2.0).
Bound check: 2 m/s^2 = atan(2/9.81) ~ 11.5 deg tilt vs MC_INDI_TILT_MAX default 45 deg (min 1, max 89). The integral is already frozen while the
horizontal tilt is at the limit (tilt_limited), so a user tilt limit below 11.5 deg just freezes it earlier; no other bound touched.
No conflict found.

## Tests (Docker px4-indi-sim, /tmp/f5_docker.sh, build dir /tmp/indi_pr_control_f5_build)
PositionLoop 60 (was 59, +1), ControlCycle 38, AccelControl 69, Allocator 32, RateLoop 28, MeasuredRotor 15, rate_control_test 77: all pass.
astyle (Tools/astyle/check_code_style.sh) on IndiPositionLoop.hpp and IndiPositionLoopTest.cpp: rc 0. (make format not run on the whole tree.)

## Break-check (clamp set back to 1.f, rebuilt, run, restored; final diff shows 2.f)
```
[  FAILED  ] IndiPositionLoopTest.VelocityIntegralIsLimitedInMagnitude
[  FAILED  ] IndiPositionLoopTest.VelocityIntegralBetweenOneAndTwoIsKept
[  FAILED  ] IndiPositionLoopTest.SetVelocityIntegralIsLimitedAndIgnoresNonFiniteValues
[  PASSED  ] 57 tests.   (ControlCycle: 38 pass, no change)
```
After restore: PositionLoop 60 pass.

## SITL
`make px4_sitl_indi` in /tmp/indi_pr_control_f5 (Docker), ninja 710/710 (full rebuild), parameters.xml has MC_INDI_XY_VI_Z with "2 m/s^2".
/tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4
sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (built from ba446c3aa1)

## Unverified
- Not flown or scored: draw 100 floor removal, G2 velocity/position PM with the larger clamp (the gain is unchanged, so the small-signal loop is
  the same; only the saturation level changed).
- The unbuilt statement "no other bound conflicts" is from reading IndiPositionLoop.cpp (tilt/thrust freeze) and the MC_INDI_TILT_MAX range, not a test.
