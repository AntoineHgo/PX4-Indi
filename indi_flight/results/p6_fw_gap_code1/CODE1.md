# P6.FW.GAP.CODE1 (per-motor gain estimate, pure logic)

Worktree /tmp/indi_pr_control, branch pr/indi-control, not pushed. Build /tmp/indi_pr_control_build_s293.

## Changed (src/modules/mc_indi_control)
- IndiAllocator.hpp/.cpp: setGainTimeConstant, setActuatorModel(tc, delay), resetGain(u_meas), updateGain(GainInput), gain().
  Model: sent command -> delay (ring, <=15 cycles) -> first-order lag. g_i = clamp(LPF(u_meas)/LPF(u_model), 0.5, 1.2).
  Hold: rpm not usable (per motor), saturated flag + 0.2 s after, model state <= 0.15 (per motor). Reset to 1 on resetGain.
  allocate()/command() untouched (no u/g, no limits, no param, no status field: CODE2).
- IndiAllocatorTest.cpp: fixture IndiAllocatorGainTest (plant with per-motor gain, 2-cycle delay, 50 ms lag, allocator in loop).

## Tests (unit-IndiAllocator, 27 pass, 8 new)
NominalMotorsKeepTheGainAtOne, MotorLagAndDelayAreNotReadAsGainLoss, WeakMotorGainConvergesToItsDeliveredFraction (0.7),
GainIsLimitedToTheRange, GainIsHeldWhileSaturated, GainIsHeldWhileTheMeasuredStateIsNotUsable,
GainIsHeldWhileTheModelStateIsSmall, ResetReturnsTheGainToOne.

## Break-checks
Each mutation applied, test run, source restored with git checkout (all 9 caught by the named test):
- model lag removed -> MotorLagAndDelayAreNotReadAsGainLoss fails; model delay removed (fixture delay 6 cycles) -> same test fails
- gain forced to 1 (the gap returns) -> WeakMotor..., Range, Saturated, NotUsable, ModelStateIsSmall, Reset fail
- clamp removed -> GainIsLimitedToTheRange fails
- saturation hold removed -> GainIsHeldWhileSaturated fails; hold time after release removed -> same test fails
- rpm_usable ignored -> GainIsHeldWhileTheMeasuredStateIsNotUsable fails
- model-state floor: the two floor guards back each other up; each alone passes, both removed -> GainIsHeldWhileTheModelStateIsSmall fails
- resetGain without gain=1 -> Reset and ModelStateIsSmall fail
First test run caught two weak tests (delay, hold after release); tests tightened, then re-run.

## Not done / unverified
- "Restore g_i from 0.6 s before a frozen/stale onset" (q57_literature item 3) is not in D-Q57-GAP and not implemented.
- Not wired into McIndiControl (no cycle call, no tau_g param): CODE2.

Commit: c9dbfd53f2 on pr/indi-control (not pushed).
