# C8B implementation notes (tests only, worktree /tmp/indi_pr_control, branch pr/indi-control)

Commits (on top of 15e226b631, not pushed):
- 98c8dd0cef test(indi_rate_control): motor state path test (C1 6d), IndiRateControlTest.cpp only
- a967fe5a05 test(mc_indi_control): F2, F5, M3, IndiAllocatorTest.cpp and IndiPositionLoopTest.cpp only
No firmware file is changed (each mutation was reverted with git checkout).

## Tests and break-checks
1. C1 6d IndiRateControlMotorStateTest.StaysInStepWithTheFilteredTorqueThroughLandedRedesignResetAndCutoffChange
   Sweeping motor state, event at cycle 80, compares torqueOfMotors(filtered motor state) with
   getFilteredMeasuredTorque() (not zeroed on ground) to 1e-5 while measurementInUse(); more than 200 cycles each.
   - skip motor delay write when landed: fails, case "landed", mismatch 0.33
   - motor lpf cutoff set only when reset_states (sample rate redesign skipped): fails, "sample rate step", 0.013
   - motor lpf cutoff skipped on a cutoff change: fails, "cutoff change", 0.021
   - skip the motor reseed after reset (`_motor_reset_pending` block): NOT caught (see below)
2. C2 F2 MeasuredStateAboveTheGainDoesNotLatchTheIncrements (extended): scale_thrust == 1 - max_increment/0.8, thrust_unachieved.
   - base clamp removed (base = u_meas): fails, scale_thrust 0.768 vs 0.9125 (expected from physics).
   Spec correction: the spec said the collective of u_state changes by about 0.15 without the clamp. It does not:
   the highest motor ends at the gain either way and u_state is identical. Only scale_thrust (the demand
   reference) differs, so the assertion is on scale_thrust.
3. C2 F5(1) NegativeCollectiveIsClippedAtZeroAndTheTorquesGetNoRoom (base 0.05, thrust_z_increment +0.3):
   saturated, scale_roll_pitch 0, scale_yaw 0, u_state/u_cmd finite and in [0, gain].
   - clip at 0 removed in u_state: fails, u_state -0.25 vs >= 0
   - scale_roll_pitch fallback 0 -> 1: fails, scale_roll_pitch 1 vs 0
4. C2 F5(2) (thrust_z_requested about 0 with a roll increment that needs reduction): DROPPED. Not reachable:
   with a zero collective all motors are near 0, so a roll increment needs room below 0 which a lower collective
   cannot give; scale_roll_pitch falls and the reduction stays 0 (tried roll 1.5: scale_roll_pitch 0, reduction 0,
   thrust_unachieved false). The `fabsf(requested) > tol` else branch (scale_thrust 0) is therefore not testable
   through allocate() with a non-tolerance-level input. Left untested, no tautology written.
5. C35 M3 RedesigningTheFiltersOnAMovingMeasurementOnlyBendsTheOutput: 2 Hz, 2 m/s2 tone, redesign 50 -> 80 Hz
   near the peak; one-cycle output step must stay within A*omega*dt = 0.314 (steepest slope of the input).
   - `_force_lowpass.reset(zero)` in IndiAccelControl::setFilter: fails, step 0.814 > 0.314 (the older steady-state
     test fails too).

## Finding (firmware, not changed)
After IndiRateControl::reset() or a cutoff change the filtered motor state and the filtered measured torque are NOT
equal for a while: measured path is seeded from the model torque (cutoff change) or zero (reset), motor path from the
motor state. Mismatch 0.0037 (reset) and 0.29 (cutoff change) at the event; they re-converge within 100 cycles
(2.5 ms). The test therefore compares those two cases only after a 100 cycle settling window; the reseed itself
(no-reseed mutation) is not guarded by this test. This goes beyond the spec, which expected equality at all cycles.
Impact: base used for saturation shaping is briefly out of step after a cutoff change or reset (rare events).

## Suite counts (11 INDI unit binaries, all pass, 420 tests)
MeasuredRotor 15, ModeActivation 19, ArmingCheckEvents 4, IndiAllocator 41 (+2), IndiPositionLoop 66 (+1),
IndiRateLoop 28, EstimatorResets 5, SetpointHold 14, IndiControlCycle 77, IndiRateControl 83 (+1), IndiAccelControl 68.
astyle (fix_code_style.sh) unchanged on the 3 files. make check_format not run.
