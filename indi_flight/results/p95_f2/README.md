# P9.5 F2: re-entry keeps motor gains and rate offset, entry bound on tilt and rate (as built)

Worktree /tmp/indi_pr_control, branch pr/indi-control, on top of 6a129c5d4b. Not pushed.

Design as built (5 lines):
1. IndiControlCycle::retainLearned(now_us) stores the allocator gains and the rate-loop blend state (the slow model-vs-measured torque offset, the
   rate loop's "trim") with the time; McIndiControl calls it on `activation.left` when the cycle was running and the leave was not kill/disarm.
2. IndiControlCycle::enter() uses them only if state.now_us - exit time < kReentryKeepWindow_us (10 s); the stored set is consumed by that entry.
   McIndiControl calls discardLearned() whenever vehicle_status says not armed; reset() (disarm/kill path, now_us 0) never keeps them.
3. Kept gains: IndiAllocator::resetGain(u_meas, gain) (gain clamped to [kGainMin, kGainMax], NaN -> 1) starts the filters consistently
   (model state = u_meas / gain, measured filter = u_meas), so the first update does not pull the gain back to 1 and u_cmd = u_state / gain at once.
   Kept offset: IndiRateControl::setActuatorBlend() (new setter, bounded, NaN -> 0) via IndiRateLoop::setActuatorBlend(), applied right after the rate-loop reset.
4. Entry bound: entryEstimatesUsable() refuses tilt > kMaxEntryTilt_rad (20 deg, from the quaternion) or |omega| > kMaxEntryRate_rad_s (1 rad/s, norm);
   EntryEstimates gained omega_rad_s (from the gyro the module already uses). Constants, no parameter.
5. Ramp (second commit): measured share ramps linearly (dt / kRecoveryBlend_s) from the modelled state captured at the start of the blend (not recursive);
   at share 1 the state is u_meas itself. MeasuredRotor::Result gained `usable[]`, McIndiControl uses it for rpm_usable (one definition, tested).

Commits (pr/indi-control):
- 8f56fd4240 fix(mc_indi_control): keep motor gains and rate offset over a short stock exit, refuse entry when tilted or rotating
- 5aa6f56fb0 fix(mc_indi_control): blend in recovered rotor speed on a linear ramp, pin recovery behaviour in tests
Files touched: McIndiControl.cpp, IndiControlCycle.{hpp,cpp}, IndiAllocator.{hpp,cpp}, IndiRateLoop.hpp, MeasuredRotor.{hpp,cpp}, lib/indi_rate_control/indi_rate_control.{hpp,cpp}, tests.
No stock module touched.

Tests (Docker px4-indi-sim via /tmp/f1_docker.sh, build/px4_sitl_test, ninja + ctest; astyle applied to all changed files):
IndiControlCycle 31 (was 23), IndiAccelControl 69, IndiAllocator 32 (was 30), IndiPositionLoop 48, IndiRateLoop 28 (was 27), MeasuredRotor 15 (assertions added),
indi_rate_control_test 77 (lib, touched, run too), functional-IndiAllocatorEffectiveness passes; ctest 8 of 8.

Break-checks (break, build, run, restore; failing tests):
| break | failed |
| gains not restored | ReentryWithinTheKeepWindowKeepsGainsAndOffset, ReentryJustInsideTheKeepWindowKeepsTheGains |
| offset not restored | ReentryWithinTheKeepWindowKeepsGainsAndOffset |
| no time bound | ReentryAfterTheKeepWindowStartsFromUnitGainsAndZeroOffset |
| window 5 s | ReentryJustInsideTheKeepWindowKeepsTheGains (9.9 s) |
| discardLearned no-op | DiscardedGainsAreNotKeptAtTheReentry |
| stored set not consumed | ReentryWithinTheKeepWindowKeepsGainsAndOffset (second entry) |
| tilt bound removed | EntryEstimatesTest.TiltAndRateAboveTheEntryBoundAreRefused |
| rate bound removed / per-axis instead of norm | same test |
| allocator ignores the gain / state not divided by gain | IndiAllocatorGainTest.ResetWithAGainStartsTheEstimateThere (+ BoundsAndSanitises, + the cycle re-entry test) |
| setActuatorBlend no-op | IndiRateLoopTest.ActuatorBlendStartedAfterTheResetIsKept, cycle re-entry test |
| recursive ramp | RecoveredRpmIsBlendedInOnALinearRamp... |
| ramp twice as fast | RecoveredRpmIsBlendedInOnALinearRamp... |
| blend reference moves every cycle | RecoveredRpmIsBlendedInOnALinearRamp... |
| gain learned during hold/blend (two variants) | GainIsNotLearnedWhileTheRecoveredRpmIsHeldAndBlended... |
| learning off when any motor is unusable | MotorsWithUsableRpmKeepLearningWhileAnotherOneIsStale |
| usable ignores implausible / frozen / stale | MeasuredRotorTest.ImplausibleRotorSpeedIsRejected / FrozenRpm..., WindowBelowTheMinimum... / SampleOlderThan20ms..., OfflineMotorIsStale |

SITL: ninja build/px4_sitl_indi (Docker) rc 0, bin/px4 sha256 6bc45e637a0951782c9a05594497b137096e4bbffc565486b39319c0cfb47589 (HEAD 5aa6f56fb0).

Not verified / deviations:
- Nothing flown: whether draws 58 and 140 survive the re-entry is for the fix probe.
- The glue in McIndiControl (retainLearned on leave, discardLearned when not armed, omega into the entry gate) is not covered by a unit test (module is not in the
  unit build); breaking the retainLearned call passes the suite. It compiles in the SITL build.
- Deviation from the design text, superseded by 2ca437a08a: the first build put the tilt/rate bound in entryEstimatesUsable, so a commander switch while tilted made
  enterMode fail every gyro cycle with no output (BLOCKER). Now the bound lives in evaluateReadiness (NotReady::TiltOrRateTooHigh, event reason 6) through the pure
  helper entryAllowedAtAttitudeAndRate(mode_active, q, omega): it applies only while the mode is not active, an active mode is never reported not-ready for tilt
  or rate, and entryEstimatesUsable has no tilt/rate term. Tests: EntryBoundTest (inactive: below/above bound, norm, NaN, upside down; active: always allowed).
  Break-checks: active refused -> ActiveModeIsNeverRefused...; tilt bound removed, rate bound removed, wrong angle -> InactiveModeIsOffered...; the evaluateReadiness call
  itself (module glue, not in the unit build) is not covered, compiles in SITL.
  Commits now: 8f56fd4240, 5aa6f56fb0, 2ca437a08a. Suites: IndiControlCycle 32, IndiAccelControl 69, IndiAllocator 32, IndiPositionLoop 48, IndiRateLoop 28, MeasuredRotor 15.
  SITL px4_sitl_indi bin/px4 sha256 2383b4c60819bfd31c414cea81f3c53d5501343cfeaf9ca7868d4edb96677453 (replaces the earlier hash).
- "Bit-equal at share 1" is implemented (explicit u_meas branch) but cannot be pinned by a value test: start + 1 * (meas - start) rounds to meas for all tried values.
  The test checks EXPECT_EQ over five differences; the branch itself is not break-detectable.
- The kept offset (blend state) decays with its own 1 s time constant towards the actual model-vs-measured gap after the entry; it is a start value, not a hold.
- Gains of a motor are kept as they were at the exit (the allocator already rolls a motor back 0.6 s when its rpm turned unusable, so an rpm-loss exit does not keep a corrupted estimate).
