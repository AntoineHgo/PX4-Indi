# G7 mechanical checks at 8051a3aede (pr/indi-control)

Worktree /tmp/indi_pr_control, merge base with main 7d362c6f38. Precedent: ../p12_g7/G7_MECH_84a82071.md.

## 1. Head, tree, delta 4d47c8d3b3..8051a3aede: PASS
- HEAD 8051a3aede04; `git status --porcelain --ignore-submodules=all` empty, before and after.
- Plain `git status` fails in this worktree: submodule src/modules/mavlink/mavlink has no valid HEAD
  ("fatal: bad object HEAD"). Submodule contents therefore not verified.
- 7 files: docs/en/flight_modes_mc/indi.md, 3 tests (IndiAccelControlTest, IndiControlCycleTest, MeasuredRotorTest),
  IndiControlCycle.cpp/.hpp, IndiRateControl.cpp.
- The 3 non-test sources: `git show <rev>:<f> | g++ -fpreprocessed -dD -E -P -x c++ - | sha256sum` is identical
  at both revisions.

## 2. Stock modules vs main: PASS (empty)
`git diff --stat main...8051a3aede -- src/modules/{mc_rate_control,mc_att_control,mc_pos_control,control_allocator}
src/lib/control_allocation src/modules/commander` (no exceptions, as the precedent).

## 3. Format: astyle PASS; two findings
- `make check_format` (px4-indi-sim, worktree read-only): "Format checks passed", then rc 2 at its
  `git diff --check` step: "fatal: bad object HEAD ... submodule src/modules/mavlink/mavlink" (local copy defect).
- `git diff --check --ignore-submodules=all` on the working tree (host): rc 0.
- Beyond the precedent, `git diff --check <base> HEAD`: rc 2,
  `src/modules/mc_indi_control/ModeActivationTest.cpp:344: new blank line at EOF.` Not fixed.

## 4. F-10 grep: PASS (0 project ids or paths)
Pattern: precedent's, plus `\bP[0-9]{1,2}\b|\bF-[0-9]+\b|/home/|/tmp/|Drotek/Codes`.
Scope: the 65 files of base..HEAD (41 C/C++): added lines (21070), full file contents, and file names.
- Added lines: 17 literal hits, all "ownership" identifiers or the verb "freeze" (false positives).
- Full contents: the same words, plus upstream product names (A1, P8, Q95, A55) in docs/en/SUMMARY.md and
  docs/en/releases/main.md.

## 5. INDI unit tests: PASS, 12/12 binaries, 408/408 gtest cases
Wrapper /tmp/g7_8051_scripts/{run.sh,inner.sh}, image px4-indi-sim, own build dir /tmp/g7_8051/build_tests:
`cmake -G Ninja -DCONFIG=px4_sitl_test`, ninja on the INDI targets, ctest, then each binary.
ctest 12 passed, 0 failed (IndiRateControl is one of the 12).
No compiler warning names an INDI file (the log has third-party fuzztest warnings).

| binary | cases |
|---|---|
| IndiRateControl | 82 |
| IndiControlCycle | 78 |
| IndiPositionLoop | 66 |
| IndiAccelControl | 49 |
| IndiAllocator | 41 |
| IndiRateLoop | 27 |
| MeasuredRotor | 21 |
| ModeActivation | 18 |
| SetpointHold | 14 |
| EstimatorResets | 5 |
| ArmingCheckEvents | 4 |
| IndiAllocatorEffectiveness (functional) | 3 |

The worktree was mounted read-write for this step: a read-only mount fails at cmake configure, which writes
posix-configs/SITL/init/test/*_generated. Tree clean afterwards.

## Flown binary and NuttX
- build/px4_sitl_indi/bin/px4 sha256 cdb0d9c49f1a2be265d8d0bfda370bf1878d25774e6d7d441a50134c0ad3033c,
  same before and after; that directory was not built in.
- NuttX v5x not rebuilt: FREEZE_CHECKS.md, on 4d47c8d3b3: default and INDI rc 0, 0 warnings. It carries over
  by the identical comment-stripped sources of check 1.

## Guard
One command was blocked by indi_flight/guard.sh (`cd` combined with a recursive `rm`). The `rm` was dropped and
a new build directory used instead.

## Follow-up (orchestrator, S523)
The EOF blank line in ModeActivationTest.cpp is removed in 027fcd8a63 (test file, one empty line); `git diff --check <base> HEAD` is then empty.
- 2026-12-27 astyle check (Tools/astyle/astylerc, dry-run, Docker): src/modules/simulation/gz_bridge/GZMixingInterfaceESC.cpp on pr/indi-control 7e34cc404b clean (no Formatted output, exit 0). pr/indi-sim blob identical (af49190b06), not re-run.
