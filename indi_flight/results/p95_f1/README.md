# P9.5 F1: stale rotor speed -> modelled state per motor (design, written before the code)

Code read (worktree /tmp/indi_pr_control, 8bd32ce9b5): MeasuredRotor.cpp flags a motor stale (no sample, offline, sample older than 20 ms),
frozen or implausible; McIndiControl.cpp:424-428 passes `u_meas_valid = all four usable`; IndiControlCycle.cpp:164-195 then drops the
measurement for ALL four motors (u_state = previous command state, torque_meas_valid = false, allocator valid = false). The 100 ms bridge
(kRotorSpeedLoss_us) only keeps the mode "ready" in the arming-check reply; the module itself has no step at the bridge.

Design (5 lines):
1. "Stale past the bridge" in code: the per-motor flag the module already has (stale / frozen / implausible / offline). The 20 ms sample-age limit is
   the debounce, so the switch happens in the first cycle the motor is flagged, not at 100 ms; the 100 ms bridge stays what it is (commander exit).
2. Per-motor switch (IndiControlCycle::updateRate): a flagged motor takes the state its previous command is expected to deliver (`_u_state_prev(i)`),
   the other motors stay measured; the mixed state feeds torque_meas, mean_u and the allocator, and the measurement stays valid while at least one motor is measured.
3. Recovery: the motor must be usable for 50 ms without a break, then the measured share ramps 0 -> 1 linearly over 100 ms (state = model + w * (measured - model)),
   so there is no step; any unusable cycle sets the share back to 0 at once. Gain learning (rpm_usable of the allocator) resumes only at share 1.
4. Safe with all motors stale: all shares are 0, the state is the modelled one for all four and the measurement is flagged invalid: this is exactly the path of
   the previous code for that case (open-loop on the previous command, allocator valid = false); the commander exit follows as before.
5. Unchanged: set F gains, parameters and defaults, MeasuredRotor detection thresholds, the entry (still requires every rpm usable), stock modules.

## Result

- Commit: pr/indi-control 6a129c5d4b (one commit on 8bd32ce9b5, not pushed).
- Files: src/modules/mc_indi_control/IndiControlCycle.cpp, IndiControlCycle.hpp, McIndiControl.cpp (rpm_usable now also excludes implausible;
  `u_meas_valid` removed from RateInput, per-motor `rpm_usable` is the only flag), IndiControlCycleTest.cpp (+6 tests, 3 helper lines).
  New output field `RateOutput::u_state_feedback` (the state the loops used). Constants kRecoveryHold_s 0.05, kRecoveryBlend_s 0.1 (code constants, no parameter).
- Tests (IndiControlCycleRotorTest, new): MotorWithoutUsableRpmTakesTheModelledStateOthersStayMeasured, StaleMotorStaysModelledForTheWholeLoss,
  EveryMotorWithoutUsableRpmIsModelledAndFlaggedInvalid (all-stale = old behaviour), RecoveredRpmIsHeldBackThenBlendedInWithoutAStep,
  ABreakInTheRecoveryRestartsTheHold, GainOfAMotorWithoutUsableRpmIsNotLearned.
  Results (Docker px4-indi-sim, worktree build/px4_sitl_test, git-ignored dir, reused; ninja + ctest): IndiControlCycle 23 (17 + 6), IndiAccelControl 69,
  IndiAllocator 30, IndiPositionLoop 48, IndiRateLoop 27, MeasuredRotor 15; ctest 6 of 6 pass. astyle (Tools/astyle/fix_code_style.sh) applied to the 4 files.
- Break-checks (each reverted, 23 pass again):
  (a) old behaviour restored (any unusable motor -> all four modelled): MotorWithoutUsableRpm... and StaleMotorStaysModelled... FAIL (2 of 23).
  (b) recovery without hold and blend (weight = 1 on the first usable cycle): RecoveredRpmIsHeldBack... and ABreakInTheRecoveryRestartsTheHold FAIL (2 of 23).
  The all-stale and gain-learning tests pass under both breaks by design (they pin behaviour that must not change).
- SITL: ninja in build/px4_sitl_indi (Docker) links bin/px4, rc 0, McIndiControl.cpp compiled.
- Docker run: indi_project/docker/run.sh mounts only the main repo, so the worktree was run through an equivalent `docker run` (script /tmp/f1_docker.sh,
  mounts the worktree and the main .git); the build dir was the existing in-worktree build/ (ignored by git), not /tmp/indi_pr_control_build_s432.

## Not verified / doubts
- Nothing flown. The code did not use the stale rpm value (stale u_meas is ignored): the old M1 path was "all four motors modelled + allocator valid = false" for
  0.2-0.5 s. The fix keeps the 3 healthy motors as feedback and the allocation valid; whether this removes the M1 divergence (draws 70, 103) is not shown by a unit
  test, only by the re-fly. ITEM1 itself says model-state feedback vs invalid allocation was not separated.
- No separate "past the bridge" timer was added: the switch is at the first cycle a motor is flagged (the 20 ms sample-age limit is the debounce). If the owner wants
  the old all-modelled behaviour for the first 100 ms, that is a one-line change.
- The modelled state is the previous command state (instant, no actuator lag), as in the old all-stale path; the allocator's lag model (gain * model_state) would be
  closer to the real motor during fast commands but was not used.
- Frozen telemetry below the detector (103 motor 2) is not covered; entry still needs all four rpm usable; rpm that is usable but implausible now counts as unusable
  for the gain estimate too (before, only stale/frozen did).
- Hold 50 ms and blend 100 ms are not tuned; the blend interacts with the rate loop's own measured/model blend, not checked in flight.
