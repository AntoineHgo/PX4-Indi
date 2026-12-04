# PR control D29 key 2 (reviewer A): four fix commits on pr/indi-control

Worktree /tmp/indi_pr_control, tip ef34c85c69. Commits: 611f99ea1a, 3f2c5e196a, f7314d7984, 3b7865e3e4.
Findings read from PR_CONTROL_D26_KEY2.md (F6, F3) and PR_CONTROL_D25_KEY2.md (F1); the "reset wiring untested" finding is quoted in PR_CONTROL_D26_RECHECK_KEY2.md line 39.
Baseline before breaking: unit-IndiPositionLoop 36, unit-EstimatorResets 5, unit-SetpointHold 14, unit-IndiControlCycle 13 tests all pass.

| commit | finding | verdict | severity | break-check done and result | note |
|---|---|---|---|---|---|
| 611f99ea1a | D26 F6 thin entry preconditions | fixes it | MINOR (note 1) | Yes. Dropped the attitude age check (kept timestamp != 0) and `v_z_valid`: `EntryEstimatesTest.OnlyRecentFiniteEstimatesAreUsable` failed (2 EXPECTs). Not individually broken: acceleration timestamp 0, acceleration age, third acceleration component, v_xy_valid, norm check | all three acceleration components, both ages, norm, four validity flags now required; the check is a pure function with a test |
| 3f2c5e196a | D26 F3 setpoint published before entry followed for 200 ms | fixes it | MINOR (note 2) | Yes. Removed `timestamp >= _entry_time_us`: `SetpointHoldTest.SetpointPublishedBeforeEntryIsNotFollowed` (3 EXPECTs) and `IndiControlCycleTest.SetpointPublishedBeforeEntryIsNotFollowed` failed | `>=` on us timestamps, entry time is the `now` of the entry cycle; no change outside the finding |
| f7314d7984 | D25 F1 tiny quaternion accepted | fixes it | MINOR (note 3) | Yes. Changed `norm() > 0.5f` to `> 0.0f`: `IndiPositionLoopTest.RejectedInputsRepeatThePreviousOutputAndRecover` failed (the new "attitude of tiny norm" case only; the zero-norm case still rejected) | exactly the fix the finding proposed; `!(x > 0.5f)` also rejects NaN |
| 3b7865e3e4 | "McIndiControl reset wiring untested" | partly fixes it | MINOR (note 4) | Yes. Changed xy compare `!=` to `>` and made z flag read the heading counter: `CounterWrapAroundIsAReset`, `EachLocalPositionCounterSetsOnlyItsFlagAndIsReportedOnce`, `ResetsBeforeSyncAreNotReported` and others failed (4 tests) | logic moved verbatim: counters latched at sync, updated when a reset is reported, same order as before; the uORB-to-struct mapping stays in the shell, untested |

All four breaks were restored file by file with `git checkout -- <file>`; `git status --short` is empty.

## Findings

1. MINOR, 611f99ea1a: McIndiControl.cpp takes `now` (line 520) before the subscriptions are copied (548-549). A sample published in that window has `timestamp > now`, and `recent()` rejects it (`now >= timestamp`), so entry is refused for that cycle only. `enterMode` is retried every gyro cycle, so the effect is one cycle of delay. No test covers `timestamp > now_us` or the exact 100 ms edge. The 100 ms age is a local `constexpr` in the function; fine for upstream style.
2. MINOR, 3f2c5e196a: `SetpointHold::reset(..., entry_time_us = 0)` has a default, so a caller that forgets the time silently loses the guard. The only production caller (`IndiControlCycle::enter`) passes it; a required parameter would be safer. The default is used by the older SetpointHold tests.
3. MINOR, f7314d7984: the commit also deletes `#include <vector>` from IndiPositionLoopTest.cpp, but `std::vector<Case>` is still used (line 880). It compiles through gtest's includes, so no break, but it is an unrelated change that makes the test depend on a transitive include. Restore the include. The 0.5 boundary itself (0.4 versus 0.6) is not tested, only 0.01 and 0.
4. MINOR, 3b7865e3e4: the finding asked for the module reset wiring to be tested. The counter logic now is; the mapping `McIndiControl::attitudeResetState` / `localPositionResetState` (uORB field to struct field, `delta_q_reset`, `delta_xy`, `timestamp`) and the call order in `applyLocalPositionReset` / `runRate` remain untested (only SITL/P4.f can cover them). Behaviour read against the old code: identical, including that the counters advance only when a reset is reported and that `sync` happens after `_cycle.enter`.
5. Style: comments are short and carry no project ids or paths. `EstimatorResetsTest.cpp` header comment names `build/px4_sitl_test` as other tests of the module do (not checked against all of them).

Unverified: acceleration-specific branches of the entry check were not individually broken; whether the SITL entry path still enters (no flight or SITL run done, unit tests only).
