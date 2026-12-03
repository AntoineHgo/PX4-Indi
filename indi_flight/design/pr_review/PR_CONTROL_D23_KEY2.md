Key 2 of a4db27ebb5 (pr/indi-control)

Checked OK (file:line): `git diff main -- src/lib/control_allocation` is empty. B = diag(scale)*E equals the stock normalised
effectiveness: roll/pitch shared scale `fmaxf(roll, pitch)` with `sqrt(|col|^2/(n/2))` and the 1e-3 non-zero test
(IndiAllocator.cpp:176-191 vs ControlAllocationPseudoInverse.cpp:95-120), yaw `col(2).max()` (:193), thrust `sum|col3|/n` (:195-203 vs
:128-150). Thrust-z row stays negative up (E = -ct, scale > 0), B_thrust*u = -mean(u), required by isQuadXPattern (:138). Stock drops no axis on a
quad, so inv(E 4x4) equals geninv(6x4). u_cmd = u_meas + B^-1 [dtau;dT] (:248), torque = B*u_meas (:307) is the normalised space of
`indi_rate_control.hpp:178`. Bisection is valid (affine path, box limits: interval containing 0, `low` always feasible; :251-272). Priority order,
final clip, NaN/negative guard and flags follow section B. MeasuredRotor keeps stale 20 ms, failed frame keeps sample and time, bit-identical
window with >2 % command range, ratio 1.5, |rpm|, w_max <= 0 or NaN disabled. 4001 (KM -0.05 on rotors 2,3) and 4041 (KM -0.05 on 0,1) are
accepted by isQuadXPattern (traced by hand, not run). F-10: no project ids, paths, gate/owner/freeze in IndiAllocator.*, MeasuredRotor.*, CMake.

| # | severity BLOCKER/MAJOR/MINOR | file:line | finding | suggested fix |
|---|---|---|---|---|
| 1 | MAJOR | IndiAllocator.cpp:319-331, MeasuredRotor.cpp:97 | One motor measured above 1 (u > 1+1e-6) makes every candidate infeasible, so all three scales go to 0 and u_cmd = clip(u_meas): the whole increment, roll/pitch included, is dropped, even when it would pull that motor back below 1. This happens at full thrust, when INDI authority is needed most (rpm noise or overshoot at w_max, sag). The pre-refactor code clamped u to [0,1] (`MeasuredRotorControl.cpp` setMotorSample, `constrain(ratio*ratio,0,1)`); the port dropped the clamp (u up to 2.25 for ratio 1.5), and `indi_rate_control.hpp:191` still documents a clamp. Spec step 5 allows this but nothing needs the all-or-nothing result. | Clamp u to [0,1] in MeasuredRotor (as before), and/or in `allocate()` take the feasibility base as clip(u_meas). Add test: motor 3 at 1.03, others 0.5, roll increment that lowers motor 3: expect scale_roll_pitch > 0. Current test `MeasuredStateOutsideTheLimits...` (Test.cpp:347) only asserts clipping and the flag. |
| 2 | MAJOR | IndiAllocatorTest.cpp:55-72, CMakeLists.txt:40-47 | `configure()` with the real `ActuatorEffectivenessMultirotor` (CA_ROTOR* params, `addActuators`, `num_actuators_matrix`, `propeller_torque_disabled`) is not run anywhere. The tests use `FakeEffectiveness`, a copy of the `computeEffectivenessMatrix` formula, so the "same as stock" proof shares its own assumption. The library links only `ActuatorEffectiveness`, not the Multirotor class. | Add a gtest (as ActuatorEffectivenessRotorsTest.cpp) with real Multirotor + params of 4001_quad_x and 4041_beta75x, expect Ok and compare with stock mix. Also CA_ROTOR_COUNT 6 and `CA_ROTOR*_KM` 0. |
| 3 | MINOR | CMakeLists.txt:34-47, Kconfig:1-5 | No board enables MODULES_MC_INDI_CONTROL (grep of boards/ is empty), so neither unit test runs in CI at this commit; the test header says "on a config that enables the module". Kconfig depends on MC_POS/MC_ATT_CONTROL, odd for a module that replaces them. | Say so in the commit body, enable in `px4_sitl_test`/sitl default in the commit that adds the module; drop or justify the depends. |
| 4 | MINOR | MeasuredRotor.hpp:80, MeasuredRotor.cpp:60-66 | `setFrozenWindow(0)` is accepted: with window 0 a motor is flagged frozen on the first repeated rpm after a command change > 2 %. Pre-refactor param had a lower bound. | Clamp to >= 0.1 s here and set `min` in the MC_INDI_RPM_FRZ_T yaml. |
| 5 | MINOR | IndiAllocator.cpp:52-77,219 | Own determinant4/determinant3 (24 lines) beside `matrix::inv`; spec says geninv. Singular status never tested. | Use the bool of `matrix::inv` plus a finite and conditioning check; test Singular. |
| 6 | MINOR | IndiAllocator.cpp:50,103-138, Test.cpp:431-490 | Geometry thresholds (ratio 2, det 1e-4) untested: no case for magnitude ratio > 2, mirrored yaw (accepted) or the 4041 motor order, yaw torque disabled (km 0, rejected by ratio test). | Add those three cases to GeometryOtherThanQuadXIsRejected. |
| 7 | MINOR | MeasuredRotor.cpp:97 vs indi_rate_control.hpp:197 | u = (omega/w_max)^2 exists twice (`normalisedThrustFromRpm` clamps, MeasuredRotor does not). | One definition, used by both. |

Verdict: spec-conformant and the stock-equivalence of B, signs, units and saturation order are right.
No BLOCKER. Fix MAJOR 1 (loss of all authority when a motor reads above 1, behaviour lost against the old clamp) and MAJOR 2 (real
effectiveness path untested) before merge; the MINORs can follow.

## Re-check of the MAJOR fixes (orchestrator, S280)
Commit amended a4db27ebb5 -> 7a319199bb. MAJOR 1 closed: MeasuredRotor.cpp clamps u to [0, 1] (ratio > 1.5 still
rejected); tests at ratio 1.015 in MeasuredRotorTest and IndiAllocatorTest, break-checked (3 tests fail without the
clamp). MAJOR 2 closed: IndiAllocatorEffectivenessTest runs the real ActuatorEffectivenessMultirotor with the CA_ROTOR*
values of 4001, 4040, 4041 against the stock ControlAllocationPseudoInverse (3/3; not break-checked). MINOR 2 fixed
(frozen window floor 0.1 s). MINORs 1 (test board line: packaging leaf P4.d2.7), 3, 5, 6, 7 open, deferred to P4.d2.9.
Tests 33/33 (results/pr_control_d23/tests_fix.log).
