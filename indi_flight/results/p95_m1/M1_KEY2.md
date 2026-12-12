VERDICT: AGREES WITH MINORS (no BLOCKER, no MAJOR). Reviewed bb1063494f vs 2ca437a08a, spec D-P95-M1. Unit suite not re-run (README trusted).

Paths below are under src/modules/mc_indi_control/ in /tmp/indi_pr_control.

## 1. Same predicate (readiness vs enterMode)
Yes for everything enterMode can refuse: enterMode returns false only on `!entryEstimatesUsable(entryEstimates(now))` (McIndiControl.cpp:~335), and readiness uses the identical call when `!_mode_active` (McIndiControl.cpp:223). `_cycle.enter()` is void; nothing else returns early before the first motor publish except:
- MINOR-1 (McIndiControl.cpp:661-670): enterMode only runs on a Run() with a fresh gyro sample (`gyro_updated`); readiness only needs a gyro younger than 100 ms. Not a refusal, only latency (next gyro), covered by the 100 ms backstop.
- MINOR-2 (McIndiControl.cpp:~338): the return value of `_cycle.setPositionConfig(positionConfig())` is ignored. positionConfig() is rebuilt with the live `_position_period_s`, readiness checks `_position_config_valid` computed earlier. If the rebuilt config were invalid, the cycle would start with the old config silently. Not a refusal, but not covered by the predicate either.
- Timestamp race, MINOR-3 (IndiControlCycle.cpp:69 `now_us >= timestamp_us`): `now` is taken at the top of Run(), then attitude/acceleration are updated; a sample published between the two has timestamp > now and counts as "not recent". Before, this made enterMode retry next cycle. Now it can also make one arming-check reply report EstimatesUnusable (reason 7) for an inactive mode, so one offer can be refused spuriously (small probability per reply, retry works). Cheap fix: accept timestamp > now as age 0, or take `now` after the updates.
Not in the predicate on purpose and fine: Landed, tilt/rate (only meaningful before entry), parameters.

## 2. 100 ms "selected but not running"
- Line McIndiControl.cpp:646: `_start_wait.expired(_mode_active && !_cycle_running, now, kRotorSpeedLoss_us)` is called every Run() after the activation update, so it starts the first Run with active && !running, and clears the same Run that either `_cycle_running` becomes true (set at 666, seen next Run) or the mode becomes inactive (`_cycle_running=false` at :608 and `_mode_active` false). Re-entry restarts from zero (WaitTimeout::expired). Strict `>` window.
- Normal entry: enterMode succeeds in the first Run with a gyro sample (ms), so it cannot reach 100 ms; take-off and a normal switch away clear it because `_mode_active` goes false. Disarmed or killed: `_mode_active` false, cleared.
- Leads to reply: `_start_overdue` -> evaluateReadiness returns CycleNotRunning (:227) -> `reply.can_arm_and_run=false` (:269). Order note: it is the last check, so a more specific reason (stale gyro, landed, rotor) wins; correct.
- Commander side: ExternalChecks::checkAndReport, HealthAndArmingChecks/checks/externalChecks.cpp:~166-170 (`if (!reply.can_arm_and_run) setOrClearRequirementBits(true, ... mode_req_other)`) -> FailsafeBase::modeCanRun fails on `mode_req_other` (failsafe/framework.cpp:717-731) -> Failsafe::checkModeFallback "Last, check can_run for intended mode" selects RTL (failsafe/failsafe.cpp:803-807). So yes, a selected external mode is left when the reply says not ready, via the RTL fallback (and its own further fallbacks, framework.cpp:~550-680 / 678). Same mechanism as rotor loss. Caveat (unchanged from spec): the commander only learns at the next arming-check request; README's ~300 ms window.
- MINOR-4 (McIndiControl.hpp:118/McIndiControl.cpp:646): the start window reuses `kRotorSpeedLoss_us`; name no longer matches its use. A separate `kStartMaxWait_us = 100000` would keep the two limits independent.
- MINOR-5: reason 8 hides the actual cause (which estimate failed); print_status could show it. Optional.

## 3. Legitimate entries refused?
- G5 in-motion switch: only adds xy/z/v_xy/v_z valid, attitude/acceleration age, finite omega, rotor and geometry valid (the last two were already checked before, in enterMode and readiness). Valid in any mode the INDI mode itself requires (mode_req_local_position/alt/attitude/rate are true, :273-276). OK; only MINOR-3 can refuse one offer for one reply.
- Right after take-off: Landed/ground_contact check unchanged; estimates valid in flight. OK.
- Rotor speed recovery (F1 blend): an inactive mode needed `_rotor.valid` before too (rotor_ok is only relaxed when `_mode_active`), nothing new. While active the predicate is not applied, so a recovery in flight is not affected; the 100 ms start timer only runs while the cycle is not running, so it does not fire during F1 blend in a running cycle.
- Estimator reset in hold: resets handled in the running cycle; the predicate is not applied while active and running, and the timer is off. After a reset EKF validity flags normally stay true; if they drop while inactive, offer is withheld (intended).
- Remaining risk: a mode that is active, not running, and the estimates are briefly invalid for >100 ms at entry leaves via RTL; this is the intended behaviour.

## 4. Unit tests
- RotorSpeedGeometryAndRateMustBeValid (IndiControlCycleTest.cpp:~271) fails if rotor_valid, geometry_valid or the omega finite check is removed (README break-checks list 3 matching breaks); good case asserts true, fast omega 5 rad/s still true (pins that tilt/rate are not in the predicate).
- WaitTimeoutTest covers start, exact window, stay expired, clear, restart; 4 breaks listed.
- MAJOR-free but UNPINNED (README admits it): all McIndiControl glue is not unit tested: readiness calling the predicate only while inactive, `_start_overdue` feeding reason 8, the condition `_mode_active && !_cycle_running`, entryEstimates() field mapping (a swapped or missed field, e.g. `rotor_valid=_rotor.valid`, passes all tests), enterMode using the shared builder. Removing those calls passes the suite. Acceptable only if the SITL check ("mode selected, no estimates, leaves in ~100 ms and is not offered") is run before freezing; a small pure function for the readiness decision would pin it. Also unpinned: NaN in omega with finite check only on omega (per-axis loop tests all 3, ok), q norm <= 0.5 not retested here (existing test).

## 5. Style
No project ids, no indi_flight paths in the diff. Comments short. Nits:
- MINOR-6 IndiControlCycle.hpp: `WaitTimeout` is a generic helper placed in the cycle header; fine, but it sits between entry bound functions and the class; consider a small own header. `expired(waiting, ...)` name reads OK.
- MINOR-7 McIndiControl.cpp event text says "100 ms" in the docs while the constant is shared; keep in sync if MINOR-4 is done.
- MINOR-8 doc comment `/// What the mode needs at the entry, with the time the estimates were published` is fine; the member `_start_wait` has no trailing doc comment (siblings do).
