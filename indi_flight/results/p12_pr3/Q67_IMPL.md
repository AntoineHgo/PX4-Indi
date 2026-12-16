Q67 A' implemented: 3 commits, unit tests pass (suites below), break-checked twice; not pushed.

# Commits
- pr/indi-sim  a3764f9dab  fix(gz_bridge): increment esc_status counter per publish (worktree /tmp/indi_pr_sim)
- pr/indi-control  2504b1d44a  same change, cherry-picked (no rebase; the 78 earlier SHAs are unchanged, parent 95a591312a)
- pr/indi-control  7db450e039  fix(indi): accept newest rotor report when a good frame arrived since last poll
Trailer "Assisted-by: Claude Code" only.

# Diff summary
- GZMixingInterfaceESC.cpp/.hpp: new member _esc_status_counter (uint16), esc_status.counter = ++_esc_status_counter before
  failure_injection::process_esc and the truth copy (+2 lines).
- MeasuredRotor.hpp: Input::esc_counter (one per esc_status), MotorState::esc_counter, doc of update().
- MeasuredRotor.cpp ingest(): error_delta = error_count - last (uint32), counter_delta = counter - last (uint16);
  failed_frame = has_sample && error_delta != 0 && counter_delta <= error_delta. Both deltas are unsigned, so wraparound works;
  an error count that falls (ESC reset) gives a huge error_delta, so it is skipped as before. Counter static: counter_delta 0, skipped as before.
  The per-motor last counter is updated on every new report.
- McIndiControl.cpp updateRotorState(): input.esc_counter = _esc_status.counter (1 line).
- MeasuredRotorTest.cpp (+57): secondLook() helper, 4 tests: GoodFrameAmongFailedOnesIsAccepted (8 frames, 2 failed -> valid, new value and time),
  AllFramesFailedKeepsPreviousSample (8/8 -> previous value and time), StaticCounterWithRisingErrorsKeepsPreviousSample (counter +0, errors +2 -> skipped),
  CounterWrapAroundCountsTheFrames (65532 + 8 wraps, 2 failed -> accepted).
  The existing FailedFrameKeepsPreviousSampleValueAndTime (counter static) is unchanged and passes.

# Break checks (build /tmp/indi_pr_control_build_s482, ./unit-MeasuredRotor)
1. MeasuredRotor.cpp reverted to the old rule (the test header kept): 17 pass, 2 FAIL
   MeasuredRotorTest.GoodFrameAmongFailedOnesIsAccepted  (MeasuredRotorTest.cpp:237-238: oldest_sample_time_us 1000000 vs expected 1010000; u_meas stays old)
   MeasuredRotorTest.CounterWrapAroundCountsTheFrames    (:265-266, same values)
2. Rule forced to always accept (failed_frame && false): 16 pass, 3 FAIL
   AllFramesFailedKeepsPreviousSample (:246-247, got 1010000 expected 1000000)
   StaticCounterWithRisingErrorsKeepsPreviousSample (:255-256, same)
   FailedFrameKeepsPreviousSampleValueAndTime (:194-202, existing test; aged.valid true, expected false)
   (a first attempt of break 2 did not compile, unused variables under -Werror, so it printed break 1 again; redone with "&& false".)
Both restored; 19/19 pass after restore, the commit holds the restored code.

# Full suites (ninja unit-<name>, then run), all pass
ArmingCheckEvents 4, AttitudeControl 21, AttitudeControlMath 3, ControlMath 9, EstimatorResets 5, IndiAccelControl 52,
IndiAllocator 41, IndiControlCycle 77, IndiPositionLoop 66, IndiRateControl 83, IndiRateLoop 28, MeasuredRotor 19 (was 15),
ModeActivation 19, PositionControl 17, SetpointHold 14. make format: "Format checks passed", tree clean after it.
McIndiControl.cpp compiled (object only, ninja target in the same build dir): OK.

# Unverified
- gz_bridge change not compiled (no Gazebo SITL build in this session); 2-line change, same pattern as DShot.cpp:105.
- No SITL run: the G3 draw-3 probe (scope item 4) is not done, and neither are the freeze and the B150.
- esc_status.counter is one value per esc_status, not per motor: counter_delta is the number of publishes since the motor's last new report.
  With the bridge every publish carries all 4 motors, so this equals the frame count; with a real driver that publishes less often than it polls,
  the counter step could be smaller than the frames, which errs to skipping (safe side).

## Wrap-refused test (key minor)
- Branch q67-wraptest (worktree /tmp/indi_q67_test, base 7db450e039), commit 84a820713c: new test WrappedCounterStepWithEveryFrameFailedKeepsPreviousSample (65532 -> 4, 8 frames, 8 failed) plus MINOR-5 header comment reword (comment-only, same commit). make format clean, not pushed.
- unit-MeasuredRotor (fresh build /tmp/indi_q67_test_build): 20/20 pass.
- Break check: counter_delta as int, compared as (uint32_t) against error_delta: 1 FAILED (the new test, lines 275-276), 19 pass. A plain int16_t/int delta still refuses (signed compare), int plain fails -Werror sign-compare. Restored: 20/20 pass.
