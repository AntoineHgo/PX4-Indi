# C2 implementation notes (S482), worktree /tmp/indi_pr_control, branch pr/indi-control, parent dca7f77a40

## Plan
1. IndiAllocator::allocate(): base clamped per motor into [0, gain_i] (after the non-finite fix). torque_meas /
   thrust_z_meas still B * (finite-fixed, unclamped) u_meas.
2. Order as stock airmode-disabled: roll/pitch + thrust request mixed together (yaw 0); collective only reduced
   (minimal reduction that puts every motor under gain_i, may go below the base collective); if no reduction fits
   (a motor under 0 at the same time) roll/pitch scaled (bisection, feasibility = exists reduction >= 0);
   then yaw mixed with the upper bound extended by 15% of the range (stock MINIMUM_YAW_MARGIN), yaw scaled (bisection),
   then the collective reduced again for the remaining excess.
3. Output: scale_thrust = applied/requested absolute collective thrust (1 when not reduced), thrust_unachieved =
   collective reduced. saturated = clipped || collective reduced || yaw < 1 || rp < 1 (same as before, gain learning
   unchanged). No change in McIndiControl.cpp (status fields keep their names and ranges).
4. Position loop: thrust ceiling MPC_THR_MAX, floor MPC_THR_MIN, horizontal margin MPC_THR_XY_MARG.
5. Tests, break-checks, format, commit.

## Progress S483
- Found at start: plan items 1-4 and most of 5 already in the uncommitted diff (14 files). Kept, not discarded.
  Done by S482: base clamp, mix/fitCollective/bisection priority, yaw margin 0.15, scale_thrust/thrust_unachieved
  semantics, IndiAccelControl thrust_limited + xy margin, position loop config, McIndiControl reading MPC_THR_MIN/MAX/
  XY_MARG, MC_INDI_THR_MIN removed from the yaml.
- Added S483: remaining references to MC_INDI_THR_MIN removed (airframe 4040_gz_quad5in, docs/en/flight_modes_mc/indi.md,
  with a sentence naming the MPC_THR_* parameters); tests YawMayExceedTheLimitByTheMarginWhichTheCollectiveGivesBack and
  OneMotorMeasuredAboveItsGainKeepsTheCollectiveOfTheLimitedBase; three code lines wrapped to <= 120 columns.
- Tests (build /tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482, ctest unusable, binaries run
  directly): IndiAllocator 39, IndiRateLoop 28, IndiControlCycle 41, IndiAccelControl 71, IndiPositionLoop 62,
  indi_rate_control_test 80 = 321 passed, 0 failed.
- Format: Tools/astyle/fix_code_style.sh on the changed C/C++ files, check_code_style.sh clean. Diff grepped for project ids: none.

### Break-check table (S483; each break applied alone, rebuilt, run, restored)
| Break | Failing tests (main ones) |
| --- | --- |
| base not clamped into [0, gain] | AllocatorTest.OneMotorMeasuredAboveItsGainKeepsTheCollectiveOfTheLimitedBase (the uniform latch test MeasuredStateAboveTheGainDoesNotLatchTheIncrements does NOT fail: the collective reduction hides the missing clamp, which is why the one-motor test was added) |
| yaw margin 0.15 -> 0 | YawMayExceedTheLimitByTheMarginWhichTheCollectiveGivesBack, YawStepAtFullCollective..., OnlyTheCollectiveIsReduced..., MeasuredStateAboveTheGainDoesNotLatch... |
| roll/pitch never scaled | CollectiveGivesWayBelowTheBaseForRollPitch, RollPitchAreScaledBeforeYawWhenTheCollectiveCannotHelp, OnlyTheCollectiveIsReduced..., YawStepAtFullCollective... |
| collective never reduced | CollectiveGivesWayBelowTheBase..., RollPitchKeepTheirIncrementWhileTheCollectiveCanGiveWay, OnlyTheCollectiveIsReduced..., YawStep..., YawMayExceed..., MeasuredStateOutsideTheLimits..., GainTest.OutputLimitsScaleWithTheGain |
| ceiling ignored (_thr_max = 1) | PositionLoop.ThrustLimitsBoundTheCollectiveThrust, ThrustVectorStaysUnderTheCeiling..., AccelControl.ThrustSaturationKeepsVertical, HorizontalMargin..., ControlCycle.InvalidPositionConfiguration... |
| floor ignored (_thr_min = 0) | PositionLoop.ThrustLimitsBoundTheCollectiveThrust, AccelControl.ThrustPointsUpAndMinimumThrust, CollectiveBelowMinimum..., ZOnly.VerticalFloorAndMinCollective |
| xy margin ignored (lib) | AccelControl.HorizontalMarginIsKeptWhenTheVerticalThrustSaturates, PositionLoop.ThrustVectorStaysUnderTheCeilingAndKeepsTheHorizontalMargin, HorizontalDemandBelowTheMarginIsNotLimitedByIt |
| position loop passes margin 0 | the two PositionLoop margin tests |
| position loop passes ceiling 1 | ThrustLimitsBoundTheCollectiveThrust, ThrustVectorStaysUnderTheCeiling..., DistantSetpointAfterAHold..., ControlCycle.InvalidPositionConfiguration... |
| position loop passes floor 0 | PositionLoop.ThrustLimitsBoundTheCollectiveThrust |

### Unverified / deviations
- McIndiControl.cpp/.hpp not compiled here (as in C1); the MPC_THR_MIN/MAX/XY_MARG reads are therefore untested. The
  module must have the three parameters available (they belong to mc_pos_control, always built with the same board).
- UNVERIFIED reading: priority "roll/pitch > thrust > yaw" is implemented as stock mixAirmodeDisabled()+mixYaw():
  the collective is reduced (never raised), roll/pitch are scaled only if no reduction fits. Yaw margin 15% of the
  range as stock MINIMUM_YAW_MARGIN, applied to the motor state of gain g_i (upper limit g_i * 1.15).
- UNVERIFIED reading: scale_thrust is applied/requested absolute collective thrust (not the increment); gain learning
  still uses `saturated`, unchanged.
- Deviation: MC_INDI_THR_MIN removed outright (no deprecation shim), airframe 4040 already set MPC_THR_MIN 0.05.
  McIndiControl validation still requires MPC_THR_MIN < MC_INDI_THR_HOV < MPC_THR_MAX.
- No SITL flight.
