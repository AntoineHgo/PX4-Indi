# PR_CONTROL_D29 key 2 (B): allocator and position-loop refactor commits

Tip checked: ef34c85c69 (pr/indi-control). Own detached worktree /tmp/indi_pr_control_b (build px4_sitl_test, Docker via a copy of run_wt_control.sh with the path changed); /tmp/indi_pr_control was only read with `git show`. Implementer notes not read.

Commits: df1e5e8ea3 (determinant), cb97a08e98 (one u definition), 640e79fde2 (stock thrust path).

| commit | finding | verdict | severity | break-check | note |
|---|---|---|---|---|---|
| df1e5e8ea3 | D23 K2 MINOR 5 (own determinant4/3 beside matrix::inv) | Accepted. Check was unreachable; inv bool plus isAllFinite remain on both inversions. | MINOR (test gap, not the commit) | Done. (a) both inverse checks neutralised: all 18 unit-IndiAllocator tests still pass, so singular handling is untested. (b) kMaxMagnitudeRatio 2 -> 1000: RotorMoreThanTwiceTheMeanEffectivenessIsRejected fails. Restored. | The claim "pattern check bounds the determinant" holds numerically: 74k sampled matrices with the quad X sign pattern and all magnitudes within the 2x-of-mean window (random, corner and 3-level values) gave min \|det(b)\| = 0.061 on the normalised b (old threshold 1e-4), none singular. Sampling, not proof. D23 asked for a test of Singular: still none. |
| cb97a08e98 | D23 K2 MINOR 7 (u = (omega/w_max)^2 twice, one clamps) | Accepted. Same u, same clamp, same 1.5 limit; one use site of MC_INDI_W_MAX (setOmegaMax, McIndiControl.cpp:135) and the readiness check; no other omega/rpm to thrust conversion in the module. | MINOR | Done. (a) rad/s conversion dropped (rpm fed raw): 5+ MeasuredRotor tests and the allocator above-full-thrust test fail. (b) lib clamp removed: SlightlyAboveFullThrustIsLimitedToOne, ImplausibleRotorSpeedIsRejected, NormalisedThrustFromRpm fail. (c) lib 1.5 limit removed: ImplausibleRotorSpeedIsRejected, NormalisedThrustFromRpm fail. Restored. | Units: caller passes rad/s for both arguments, lib is unit agnostic (ratio); the lib parameter names say rpm, header says "same unit", so it reads slightly misleading. Behaviour differences only at degenerate w_max (enabled() already requires > 0): w_max = +inf was plausible with u = 0, now implausible (safer). Ratio boundary 1.5 compared as rpm > 1.5*max instead of ratio <= 1.5, last-bit difference only. |
| 640e79fde2 | D25 K2 MINOR F3 (thrust limits, tilt, margin, hover set on an unused thrust path), and the F2 root cause | Accepted. Output is unchanged: the module reads only getLocalPositionSetpoint().acceleration/yaw/yawspeed, and `_acc_sp` is computed before and not touched by the stock thrust code. | MINOR | Not required by the brief; not done. IndiPositionLoop 36/36 pass on the tip, so update() still returns true with the limits left at 0. | Reasoned from PositionControl.cpp: with limits and hover thrust 0 the stock thrust path gives `_thr_sp` = 0 (finite, limitTilt with tilt 0 gives body_z = z, cos = 1, no divide by zero); `g / _hover_thrust` = inf and 0*inf = NaN only in a local that makes the anti-windup comparison false, and the integral gain is 0 anyway. No FP traps enabled in the repo. Relies on stock internals, which is the price of keeping the stock class. A "bad thrust limit fails update()" case (F2) can no longer occur. |

## Findings

1. MINOR, test gap: nothing tests GeometryStatus::Singular or a non finite inverse of the effectiveness (neutralising both inverse checks passes all tests). D23 MINOR 5 asked for it; after df1e5e8ea3 the branch is unreachable through setEffectiveness with the quad X gate, so a unit test would need a seam. Acceptable to leave; say so in the PR rather than leave the dead-looking status.
2. MINOR, naming: `normalisedThrustFromRpm(float rpm, float rpm_max, ...)` is now called with rad/s. Rename the parameters (speed, speed_max) or keep the call in rpm.
3. MINOR, comment: MeasuredRotor.hpp says "1.5 times the full thrust speed" while the constant lives in the lib (kMaxRpmRatio); fine, but the number now exists in two places as text.
4. none: no project ids, paths or session names in the three diffs; comments are short.

Counts: BLOCKER 0, MAJOR 0, MINOR 3 (1 to 3), none 1.

## Unverified
- Commit 640e79fde2 equivalence was reasoned from code, not run against the parent commit (no differential run).
- Determinant bound is numerical sampling of the accepted class, not a proof; only one sign pattern (plus its mirrored-yaw equivalent by symmetry) was sampled.
- Only unit tests run (MeasuredRotor 15, IndiAllocator 18, IndiPositionLoop 36, IndiControlCycle 13, indi_rate_control_test 77); functional IndiAllocatorEffectivenessTest and the module shell build were not run.
