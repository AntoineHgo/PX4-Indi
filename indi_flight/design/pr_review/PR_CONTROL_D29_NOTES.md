# D29 notes: deferred MINORs of pr/indi-control closed

Worktree /tmp/indi_pr_control, branch pr/indi-control, from f741b3f9b1 to ef34c85c69 (16 commits, not pushed).
All builds and tests in Docker with indi_flight/bench/run_wt_control.sh (build dir build/px4_sitl_test, build/px4_sitl_indi).
Commit messages via `git commit -F`, trailer `Assisted-by: Claude` only. "Break" = break-check: the fix was broken by one edit, the new test
run and seen to fail, the edit restored (restore verified by `git status`).

## A. PR_CONTROL_D23_KEY2.md

| item | decision | commit | test and break-check |
|---|---|---|---|
| MINOR 3 (board line, Kconfig depends) | fixed. Board line was already in test.px4board. Kconfig now `depends on MODULES_CONTROL_ALLOCATOR` only (the module reads CA_ROTOR*, defined by that module; it replaces mc_pos/att_control, so those depends were wrong) | 6209162625 | no unit test possible; px4_sitl_test and px4_sitl_indi configure and build with it |
| MINOR 5 (own determinant) | fixed as a removal: determinant3/4 and the 1e-4 check deleted; Singular and non finite inverse still reported by `matrix::inv` bool + finite check. Reason it is safe: the quad X pattern test (ratio < 2 around the mean, sign pattern) already bounds the conditioning. A random search over 300000 matrices accepted by the pattern test gave a smallest normalised determinant of 0.28, far above 1e-4 (a numerical check, not a proof). A Singular status test is therefore not constructible: the status stays as a guard, untested (recorded) | df1e5e8ea3 | existing 15 tests pass unchanged; new test below proves B_inv consistency |
| MINOR 6 (geometry thresholds) | fixed: ratio above 2 rejected (ct 20 vs 6.5), below 1/2 rejected (ct 0.5), 1.8 x accepted and its inverse reproduces an increment, mirrored yaw accepted. 4041 motor order and km = 0 were already covered by IndiAllocatorEffectivenessTest (kBeta75x, RotorsWithoutMomentCoefficientAreRejected) | 19771d3db1 | 3 new tests. Break 1: ratio limit 2 -> 3 and `_B_inv = b`: the uneven and too-strong tests fail. Break 2: reject yaw sign `< 0` on motor 0: only MirroredYawDirectionsAreAccepted fails |
| MINOR 7 (u = (w/w_max)^2 twice) | fixed: MeasuredRotor calls `IndiRateControl::normalisedThrustFromRpm` (clamp to [0,1], 1.5 limit, non finite reject), own constant kMaxOmegaRatio removed | cb97a08e98 | MeasuredRotor 15/15, IndiAllocator 15/15. Break: remove the clamp in the library function: SlightlyAboveFullThrustIsLimitedToOne and ImplausibleRotorSpeedIsRejected fail in the module test |

## B. PR_CONTROL_D25_KEY2.md

| item | decision | commit | test and break-check |
|---|---|---|---|
| F1 (norm check unreachable) | fixed: `!(input.q.norm() > 0.5f)` before normalising, held output | f7314d7984 | new case "attitude of tiny norm" in RejectedInputsRepeat... ; break: restore old code, that test fails |
| F2 (setConfig unvalidated) | already closed before this round: IndiControlCycle::isValidPositionConfig + setPositionConfig keeps the previous config (tests InvalidPositionConfigurationIsRefusedAndThePreviousOneKept etc., 4 isValid cases). The stock-thrust failure path of F2 is also gone with F3. No change | none | n/a |
| F3 (four dead calls) | fixed: tilt limit, thrust limits, horizontal margin and hover thrust no longer set on the stock controller (only its velocity/acceleration output is used); comment updated, constant removed. This also removes the hover thrust clamp mismatch | 640e79fde2 | refactor: IndiPositionLoop 34/34 and IndiControlCycle 11/11 unchanged |
| F4 (jerk only at yaw 0, level) | fixed: test at heading 90 deg (north jerk -> negative roll rate, east jerk -> negative pitch rate, yaw rate output) and with a tilted attitude setpoint (pitch rate -j g / c^2) | 41230c7ff1 | Break: R(q_d) -> R(q) in the lib fails only the tilt test; y_b -> x_b fails the heading test and two older ones |
| F5 (Case cases[12]) | fixed: std::vector | 1dc02903ef | IndiPositionLoop passes with the extra tiny case (36 tests at the end) |
| F6 (two thrust fields) | fixed by documentation: reset output carries collective_thrust, first accepted cycle thrusts from the delayed mean_u, outputs outside limits possible (0 before reset) | b38f124a99, 2c8ccf4516 | comment only |
| F7 ("freeze" wording) | rejected for `blend_frozen` and `MC_INDI_FRZ_T`/frozen rpm (technical anti-windup and stuck-telemetry meaning; renaming a public parameter and library field is beyond the triage bound and `held` is taken). The verb "freeze/freezes" in 4 comments and one test name replaced by "hold" because the F-10 word list names it | ef34c85c69 | format, build and tests pass |

## C. PR_CONTROL_D26_KEY2.md and RECHECK

| item | decision | commit | test and break-check |
|---|---|---|---|
| F3 (setpoint published before entry followed for 200 ms) | fixed: `SetpointHold::reset(..., entry_time_us)`, a setpoint stamped before entry is never followed; the cycle passes the entry time | 3f2c5e196a | SetpointHold test and IndiControlCycle test. Break 1: remove the timestamp condition: both fail. Break 2: do not pass the entry time from the cycle: the cycle test fails |
| F4 (capture of non finite estimate) | closed earlier by the per-axis capture (22d74d160c, tests AxesWithoutEstimateAtTheEdge..., ResetKeepsAMissingAxisMissing); re-run now 14/14. No change | none | n/a |
| F5 (no touchdown detection in the mode) | fixed in docs: limitation bullet added in docs/en/flight_modes_mc/indi.md (land detector turns off thrust based ground contact for direct actuator modes, no disarm on touchdown, land in a stock mode). The spec row MODE_DESIGN C in the project repo still says the reply turns false after touchdown: to be corrected there, not code | 921a425855 | docs only |
| F6 (thin entry preconditions) | fixed: `entryEstimatesUsable()` (acceleration and attitude published and younger than 100 ms, all three force components finite, attitude norm > 0.5, xy, z, v_xy, v_z valid), used by McIndiControl::enterMode | 611f99ea1a | new EntryEstimatesTest. Break 1: drop velocity validity, Break 2: drop the age check: test fails both times |
| F7 (silent failed entry) | deferred: needs the shell to publish indi_control_status while the entry is pending and no in-mode bridge before first entry; shell behaviour, no unit test possible, needs a SITL run | none | n/a |
| F8 (setpoint_config_reply never read) | deferred: optional warning, same as upstream mc_nn_control; no testable behaviour | none | n/a |
| F10 (spec row resetIntegral) | no code change: integral gain is zero so `_vel_int` stays zero; the spec row in MODE_DESIGN D should read "not needed, I gain zero" (project repo) | none | n/a |
| McIndiControl reset wiring untested | fixed by extraction: counter comparison, per-axis flags, delta copy, report once, entry baseline moved into `EstimatorResets` (plain values); the shell only forwards uORB fields. McIndiControl itself still has no unit test | 3b7865e3e4 | new EstimatorResetsTest, 5 tests. Break 1: z flag compares the xy counter: 3 fail. Break 2: z counter not updated: 3 fail. Shell compiles in px4_sitl_test and px4_sitl_indi |
| NaN yaw reference (RECHECK last section) | verified, no code change needed: the stock PositionControl substitutes the estimate yaw for a NaN yaw setpoint (loop test YawSetpointAndYawRateAreOutputs gives finite q_d at the estimate yaw), and the acceleration library falls back to the current yaw and a zero yaw rate for a NaN yaw reference (test NaNYawKeepsCurrentYaw) | none | Break: library fallback `Eulerf(q).psi()` -> 0: NaNYawKeepsCurrentYaw fails. The loop test passes with that break (stock substitutes first), so the library test is the one that guards the second line of defence |

Counts: new commits 16. Fixed with a new commit: 13 items (A3, A5, A6, A7, B-F1, F3, F4, F5, F6, C-F3, F5, F6, reset wiring). Closed earlier or verified without change: 3
(B-F2, C-F4, NaN yaw). Rejected: 1 (B-F7 for the identifiers). Deferred: 3 (C-F7, F8; F10 is a spec-only edit).

## Final checks

1. Stock zero diff: `git diff --stat main...HEAD` = 58 files, 15728 insertions, 24 deletions. Beyond mc_indi_control and src/lib/indi_*: ROMFS rc.mc_apps (5 lines),
   boards/px4/sitl/indi.px4board and test.px4board (1 line), msg additions (IndiControlStatus, SimGroundTruth, SimScheduleApplied, msg/CMakeLists),
   logger/logged_topics.cpp (1 line), docs/en (SUMMARY, flight_modes_mc/indi.md), src/lib/CMakeLists.txt (2 lines), and the pr/indi-sim files
   (gz_bridge, sim_scenario_player, ROMFS rcS and airframe 4040_gz_quad5in + its CMakeLists). `git diff --name-only main...HEAD | grep -E
   "mc_rate_control|mc_att_control|mc_pos_control|control_allocator|lib/control_allocation|commander|PositionControl"` prints nothing (grep exit 1).
   The 24 deleted lines are in gz_bridge and rcS (sim PR), not in a flight control module.
2. `make format` (Docker) then `git status --short` and `git diff`: empty. It formatted two files once; committed as style 6b2dc1ac87. Final run: "Format checks passed", 0 changed files.
3. All gtests (Docker, px4_sitl_test, after the last code commit): functional-IndiAllocatorEffectiveness 3, EstimatorResets 5, IndiAccelControl 63, IndiAllocator 18,
   IndiControlCycle 13, IndiPositionLoop 36, IndiRateLoop 27, MeasuredRotor 15, SetpointHold 14, indi_rate_control_test 77 = 271 passed, 0 failed. After the
   comment-only commit ef34c85c69: IndiPositionLoop 36, IndiAccelControl 63, indi_rate_control_test 77 re-run, passed. `make px4_sitl_indi`: 300/300 linked bin/px4 (also
   39/39 incremental earlier).
4. Project ids and paths: `git diff --name-only -z main...HEAD | xargs -0 grep -nE "\b(D-[0-9]+|A-[0-9]+|S2[0-9]{2}|Q[0-9]{2}|K[0-9]+)\b|indi_flight|indi_project|PR_CONTROL|MODE_DESIGN|\bowner\b|\bgate\b|[Ff]reez"`:
   no id, path, owner or gate hit. Remaining matches are the physical symbols G1 and G2 (control effectiveness, used in the docs page and the rate library) and
   unrelated docs/SUMMARY.md board names. The first grep attempt used a shell variable that did not split in zsh and printed nothing by mistake; redone with xargs -0 as above.

## Not verified

- McIndiControl (shell) is still not unit tested, no SITL flight with the new entry checks and reset helper.
- NuttX build not run.
- Singular geometry status has no test (not reachable after the pattern test).
