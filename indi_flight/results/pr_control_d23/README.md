# pr_control_d23: MeasuredRotor + IndiAllocator (pr/indi-control)

Commit a4db27ebb5 on pr/indi-control (tip was fbb353541c), worktree /tmp/indi_pr_control, not pushed.
Files (src/modules/mc_indi_control/): CMakeLists.txt, Kconfig, MeasuredRotor.{hpp,cpp}, IndiAllocator.{hpp,cpp},
MeasuredRotorTest.cpp, IndiAllocatorTest.cpp. No stock file changed.

## Tests (tests.log)
13/13 MeasuredRotor, 14/14 IndiAllocator, pass. Style check clean (Tools/astyle/check_code_style.sh).
Run: `indi_flight/bench/run_wt_control.sh -- 'cd /tmp/indi_pr_control && cmake -DCMAKE_TESTING=ON build/px4_sitl_test && ninja -C build/px4_sitl_test unit-MeasuredRotor unit-IndiAllocator && ctest --test-dir build/px4_sitl_test -R "MeasuredRotor|IndiAllocator"'`
Needs `CONFIG_MODULES_MC_INDI_CONTROL=y` appended to boards/px4/sitl/test.px4board (local only, reverted before the commit).
Upstream builds module gtests the same way (mc_nn_control: px4_add_unit_gtest in the module CMakeLists, only on a board that enables the module).

## Break-check (one break at a time, restored after each)
| Break | Failed test |
|---|---|
| A: yaw step reduces roll/pitch instead of yaw (priority) | IndiAllocatorTest.YawIsReducedAfterThrustAndRollPitchAreKept |
| B: final clip removed | IndiAllocatorTest.MeasuredStateOutsideTheLimitsIsClippedAndFlagged, OutputIsAlwaysInsideTheLimits |
| C: frozen detection never trips (command variation threshold 10) | MeasuredRotorFrozenTest.FrozenRpmIsInvalidAfterTheWindow |
| D: failed-frame rule removed | MeasuredRotorTest.FailedFrameKeepsPreviousSampleValueAndTime |

## Deviations from section B
- The module has no MAIN yet: library `IndiControlLogic` only (px4_add_library), so no px4_add_module in this commit.
- MeasuredRotor does not clip u to [0, 1] (the old class did): the allocator flags and clips (step 5 needs u_meas > 1).
- Negative rpm is accepted by magnitude (|rpm|, as section B); the old class rejected it.
- Not usable motor: u_meas 0 and flag; the caller must supply its own base state when `valid` is false.
- Geometry check also requires thrust z negative (up) on all 4 motors and roll/pitch/yaw/thrust magnitudes within a factor 2 across motors.
- Allocator input is the base class `ActuatorEffectiveness&` (configure) or a matrix (setEffectiveness), so the unit test needs no params; the module passes `ActuatorEffectivenessMultirotor`.
- Closed-loop test: the actuator blend lives in the INDI libs and is not linked here; stand-in = integrator on the torque error added to the request (gain 2/s), plus a run without it that shows the residual error.

## Packaging commit must add
`CONFIG_MODULES_MC_INDI_CONTROL=y` to the INDI board file(s) and to test.px4board if the tests should run in CI;
the module (px4_add_module, params yaml) linking IndiControlLogic, VehicleActuatorEffectiveness, mathlib;
reading CA_R_REV into `reversible_mask`; calling configure() on parameter change.

## UNVERIFIED
- `configure()` with the real `ActuatorEffectivenessMultirotor` (params) is not run: tests use a fake that fills the same matrix as ActuatorEffectivenessRotors.
- Firmware build of a board with the module enabled (only the px4_sitl_test configuration was built).
- Singular-geometry status (det small) has no dedicated test; pattern checks reject the practical cases first.

## Fix pass (review PR_CONTROL_D23_KEY2.md, MAJOR 1, MAJOR 2, MINOR 4)
New sha 7a319199bb (amended, parent fbb353541c, not pushed). Log: tests_fix.log.
- MAJOR 1: MeasuredRotor clamps u to [0, 1] again (ratio > 1.5 still rejected); allocator handling of u_meas outside [0, 1] and its test kept; indi_rate_control.hpp not touched. New tests MeasuredRotorTest.SlightlyAboveFullThrustIsLimitedToOne and IndiAllocatorTest.MotorMeasuredSlightlyAboveFullThrustStillGetsTheRollIncrement (motor 3 at rpm ratio 1.015, roll increment lowering it: scale_roll_pitch > 0.9, torque change = scale * increment, output in [0, 1]). ImplausibleRotorSpeedIsRejected now expects 1 for the 1.49 ratio.
- MAJOR 2: new functional gtest IndiAllocatorEffectivenessTest.cpp (px4_add_functional_gtest, links VehicleActuatorEffectiveness) runs the real ActuatorEffectivenessMultirotor with CA_ROTOR_COUNT/PX/PY/KM set by param_set for 4001_gz_x500, 4040_gz_quad5in and 4041_beta75x: configure() Ok, inv(B) equals the stock ControlAllocationPseudoInverse mix (1e-4), B*u equals the stock allocated control. Also CA_ROTOR_COUNT 6 (NotFourMotors) and all KM 0 (NotQuadX). Parameters worked in the gtest on the first attempt.
- MINOR 4: the old setter had the same clamp to 0, the old yaml had min 0.1; now setFrozenWindow raises a value below kMinFrozenWindow_s = 0.1 s to 0.1 s (test WindowBelowTheMinimumIsRaisedToTheMinimum). The MC_INDI_RPM_FRZ_T yaml min belongs to the module commit.
- Tests: MeasuredRotor 15/15, IndiAllocator 15/15, IndiAllocatorEffectiveness 3/3, ctest 3/3 passed. Style check clean on all 7 files.
- Command: indi_flight/bench/run_wt_control.sh -- 'cd /tmp/indi_pr_control && cmake -DCMAKE_TESTING=ON build/px4_sitl_test && ninja -C build/px4_sitl_test unit-MeasuredRotor unit-IndiAllocator functional-IndiAllocatorEffectiveness && ctest --test-dir build/px4_sitl_test -R "MeasuredRotor|IndiAllocator" --output-on-failure' (CONFIG_MODULES_MC_INDI_CONTROL=y appended to test.px4board locally, reverted before the amend).
- Break-check (clamp removed, restored): SlightlyAboveFullThrustIsLimitedToOne, ImplausibleRotorSpeedIsRejected and MotorMeasuredSlightlyAboveFullThrustStillGetsTheRollIncrement (scale_roll_pitch 0) failed.
- UNVERIFIED: the MAJOR 2 test was not break-checked (a wrong normalisation in B would fail it, not run). MINORs 3, 5, 6, 7 of the review not addressed. Firmware build of a board with the module still not done.
