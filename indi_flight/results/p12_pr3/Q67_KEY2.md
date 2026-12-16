AGREE WITH MINORS

Second key on `git diff 95a591312a 7db450e039` (worktree /tmp/indi_pr_control, branch pr/indi-control), code against D-OWNER-Q67 items 1-3.
No source in /tmp/indi_pr_control was edited (git status clean before and after). Break checks ran in a detached worktree
/tmp/indi_q67_key (since removed) by compiling a modified MeasuredRotor.cpp and linking it ahead of the existing
unit-MeasuredRotor objects of build s482.

No BLOCKER. No MAJOR.

## 1. Rule correctness (MeasuredRotor.cpp:86-92)
- Line 88-90: `failed = has_sample && error_delta != 0 && counter_delta <= error_delta`. Matches spec item 1 (accept only if counter delta > error delta).
- Wrap: error_delta is uint32 minus uint32 (wraps right); counter_delta is `uint16_t = int(uint16 - uint16)`, narrowed back to uint16, so it wraps mod 65536. Comparison promotes both to non-negative, no sign trap. OK.
- Counter static (delta 0): `0 <= error_delta` is always true, so failed == (error_delta != 0), identical to 95a591312a (`has_sample && error_count != prev`). With error_delta == 0 both give "not failed". Equivalence holds for every input where the counter does not move, including drivers that never set it.
- First sample: has_sample false, so never refused (as before). Counter/error baseline is stored on every ingested report (92, 91), also when refused.
- Baseline only advances when a new report timestamp is ingested (early return at 80), so both deltas always span the same interval. Consistent.
- Reset paths: nothing resets motor.esc_counter / error_count on arm edge (update() 119-125 only restarts windows), on offline (140-143 clears has_sample/frozen only), or on mode entry. That is fine: has_sample=false makes the first report after reconnect unconditionally accepted (pre-existing), and the baselines are overwritten then. An ESC error-count reset gives a huge error_delta, so refused as before.
- MINOR-1 (MeasuredRotor.cpp:89): a producer restart that resets `counter` to 0 while the error count also rises a little would give a huge counter_delta and accept one held report once. Not reachable on the listed producers in practice; no action needed, optional comment.
- MINOR-2 (MeasuredRotor.cpp:88-90): if update() is not called for a long time while enabled() is false (omega_max param 0, update() returns at 127 before ingest), the baselines go stale and the first look afterwards compares across the gap; the "newest rpm at most one poll interval old" statement of spec item 1 does not hold for that one look (kSampleMaxAge_us still bounds the timestamp). Param toggling only; not a flight-path case.

## 2. Interaction with frozen / age / stale
- Accepted held rpm (DShot "use previous" at DShot.cpp ~700, gz `_erpm_last_rpm`): sameBits(rpm, last_rpm) is true, so the frozen window is neither restarted nor started (107-109). Same as the old behaviour for a repeated value, so detection is neither masked nor falsely triggered by the new rule; the evaluation uses now_us, not the sample time (160).
- Age: accepted report sets sample_time_us = report timestamp (104), checked < kSampleMaxAge_us (163). The rpm itself can be older than that timestamp. With counter_delta > error_delta at least one good frame lies inside the look interval, and the held value is the newest good one, so the rpm is at most one look old (10 ms inactive, ~1 frame when polled at gyro rate, where delta 1 vs 1 still refuses). Holds only if errors and counter are one-per-frame (see 3).
- Offline path: DShot channel offline gives esc_online_flags cleared and has_sample=false (stale), so no held-value acceptance there.
- Poll: McIndiControl.cpp:325 takes `_esc_status.counter` from the same message copy as the esc[] reports (subscription instance 0; the gz truth publication on instance 1 is not read). Consistent.

## 3. Counter semantics per producer
- DShot.cpp:105: one `counter++` per cycle in which serial or bdshot updated, covering all motors; motor errors rise at most once per cycle per source. Serial-only publishes once per full round (all_telem_sampled), errors once per round per motor. When serial and bdshot both run, error_count = serial + bdshot errors (DShot.cpp:785) can rise by 2 against one counter step: refused, safe side. OK.
- uavcan esc.cpp:151: one per round (repeated index), not per frame of one motor; error_count is the ESC's own counter (msg.error_count). A rise without a frame loss can only be accepted if the counter moved more, which is the intended lenient case. OK.
- gz bridge GZMixingInterfaceESC.cpp:291: one `++` per motorSpeedCallback publish, before process_esc (FailureInjection.cpp:168 does not drop or alter counter or error count); `_erpm_errors[i]++` (loss mask or drop probability) is at most one per motor per publish, so 8 of 8 failed gives delta 8 vs 8: refused. uint16 member `_esc_status_counter` (hpp:187). OK. The truth publication (instance 1) is a copy and not consumed.
- voxl_esc.cpp:545 bumps the counter per single-motor feedback packet (not per round), but never writes esc_errorcount (stays 0), so the new rule is inert there. Cyphal EscClient.hpp:250-252 and vertiq (telemetry_manager.cpp:88,128) also set errorcount 0 with a counter bump per message: inert. tap_esc, sih, simulator_mavlink: counter never set (0): old behaviour.
- No producer was found that bumps the counter without a frame AND reports errors, so no path accepts a failed report.

## 4. Tests (MeasuredRotorTest.cpp:214-267)
- GoodFrameAmongFailedOnesIsAccepted: 8 frames, 2 failed (25 %), valid, new rpm taken, sample time advanced. Covers spec case 1 (the 20 % figure is not exact, 2 of 8 is the nearest count; fine).
- AllFramesFailedKeepsPreviousSample: 8 of 8, previous sample and time kept. Spec case 2.
- StaticCounterWithRisingErrorsKeepsPreviousSample: counter step 0, 2 errors, previous kept. Spec case 3 (old behaviour). Note it covers only the refusing half of the equivalence.
- CounterWrapAroundCountsTheFrames: 65532+8 -> 4, accepted.
- Run: existing /tmp/indi_pr_control_build_s482/unit-MeasuredRotor, 19/19 pass (14 + 5 frozen). Rebuilt from the worktree sources: 19/19 pass.
- Break checks (each restored; worktree removed):
  - drop counter condition (old behaviour): GoodFrameAmongFailedOnesIsAccepted and CounterWrapAroundCountsTheFrames FAIL.
  - `<=` changed to `<`: AllFramesFailedKeepsPreviousSample FAILS (boundary pinned).
  - `counter_delta == 0` instead of `<= error_delta`: AllFramesFailedKeepsPreviousSample FAILS.
  - counter delta computed as signed int32 (no uint16 wrap): all 19 still PASS.
- MINOR-3 (MeasuredRotorTest.cpp:253-260): the wrap test cannot catch a missing uint16 wrap, because a negative delta converts to a huge unsigned and is also accepted. Add a wrap case that must be refused (counter 65532 -> 4 with 8 failed frames, expect previous sample kept); that one fails with the signed variant.
- MINOR-4: no test for static counter with no error rise (old: accepted); logically identical, optional.
- No test for the McIndiControl.cpp:325 plumbing (esc_counter forwarded); acceptable, it is one line.

## 5. F-10 style
- Comments short, no project ids, paths, gate or owner words (grep of added lines for Q/G ids, D-OWNER, /tmp, indi_flight, freeze, owner: empty). Names explicit (error_delta, counter_delta, esc_counter).
- Tools/astyle/check_code_style.sh passes on the 6 changed files (all exit 0).
- MINOR-5 (MeasuredRotor.hpp:61): the comment "(0 steps: no counter)" is slightly cryptic; "stays 0 if the driver has no counter" reads better. Cosmetic.
- MINOR-6 (GZMixingInterfaceESC.hpp:187): the counter sits between the two publications; cosmetic.
- Commit placement (cherry-pick, no rebase) is covered by D-Q67-IMPL and the spec fallback; same tree on both branches (2504b1d44a vs a3764f9dab), not re-diffed beyond the 2-line change shown in the diff.
