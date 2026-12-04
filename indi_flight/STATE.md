# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S259, 2026-11-27; DONE removed S260 for the owner PDF directive)
- G1, G2, G4, G5, G7, G8 PASSED (G7, G8 with justified limits). G3 NOT PASSED (final, owner Q35 A: draw 3 INDI-only
  2 Hz pitch, draw 264 LOC on saturation + weak motor). G6 NOT PASSED (needs G3; item 7 6/58 failures). All written
  up with data: GATES.md verdict sections, report 03_validation 3.3/3.6, 04_limits 4.1/4.2. Simulation only.
- R1 enforced in firmware: INDI refuses arming without fresh rpm on every motor (e6af4b6b0d) or with W_MAX 0 / no
  rotor geometry (ac744d360e); 6 break-checked tests (results/q36_s258, q37_s259).
- v1 PDF finished S269 (report/pdf/indi_report.pdf, d835072368, 93 pages).

## Status
- Plan P4 (PLAN.tsv, `python3 indi_flight/plan.py`) = rebuild per owner directive 2026-12-02 late (QUESTIONS.md "INDI as its own flight mode"):
  one module `mc_indi_control` with its own mode (mc_nn_control/mc_raptor model), own allocator, every stock module
  zero diff, stacked branches pr/indi-sim -> pr/indi-control from `main` in worktrees outside the repo. It supersedes
  the Q38 refactor: commits 1-3 (e375ef913a..f02f235959) stay on feat/indi-flight as history; commit 4 never started.
  F-1/F-6/F-7 amended there (stock modes are the fallback; activation in flight only).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.

## Route check
RC99 (S283, design/route_check_99.md) current. Cuts adopted: (a) first fix pass = BLOCKER/MAJOR only, MINORs to
d2.9 (S283 fix 2 already carries K2-5/6/7, kept as it was in flight); (b) test-only fixes re-checked by tests +
break-checks, no agent; (c) d2.7 no key 2; d2.6 key 2 only on entry/exit/hold (bumpless init is control law, so not
cut); (d) d2.8 docs page drafted alongside d2.6/d2.7; (e) P4.e.1 opens once d2.9 is green, sim prune as follow-up
commit; (f) P4.f retest plan drafted while d2.9 runs; A-60 and carry-over limits go to the docs page text only.

## Next actions (P4 rebuild, order = directive item 10; gate rows re-planned via the (c) question, then P5)
1. P4.d1 done except the prune (item 3); key-2 rows 0-3 re-checked CLOSED (S279).
2. P4.d2.8.. on pr/indi-control (worktree /tmp/indi_pr_control, tip 1b02a292d6), one leaf = one commit, order = PLAN
   leaf order; brief every coder with F-10 and MODE_DESIGN.md; worktree runner = bench/run_wt_control.sh.
   Two-key leaves need a KEY2 note citing the 10-char sha. d2.7 adds CONFIG_MODULES_MC_INDI_CONTROL=y to
   boards/px4/sitl/test.px4board; d2.9 closes PR_CONTROL_D23_KEY2 MINORs 3, 5-7.
3. Sim prune (injectors, baro fix 45e0215159): once P5 fixes the campaign list, before P4.e.1. Same time:
   PR_SIM_KEY2 row 4 (quad5in model absent upstream: add the model or keep the airframe out of the PR), deferred MINORs.
4. A-60 (v1 gate scripts read the Euler-differenced truth rate): applies only if v2 cites a v1 rate-based number.
5. (e) PRs on the fork, general comment + close PR #1; (f) P5 retest plan.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4) if
the new allocator keeps those cases.

## Tasks in flight
- None. P4.d2.8 DONE f741b3f9b1, P4.d2.9 DONE ef34c85c69 (16 commits, 271 gtests pass, 58 files all allowed, format
  clean; notes design/pr_review/PR_CONTROL_D29_NOTES.md). pr/indi-control not pushed yet (P4.e pushes).
- S287 key 2 on the d2.9 behaviour commits done: PR_CONTROL_D29_KEY2_A.md (4 MINOR), _B.md (3 MINOR), 0 BLOCKER/MAJOR.
- P4.d2 DONE S287 at 746546e2fd (3 MINOR fixes aad07cc567, 77b7747dd2, 746546e2fd; PR_CONTROL_D29_MINOR_FIX.md).
  Other MINORs (entry 1-cycle delay, reset() default 0, shell wiring untested, 0.5 boundary) stay recorded, not fixed.
- Pre-test S287 part 1 flown (results/pr_control_pretest_s287/README.md, 4040_gz_quad5in, 746546e2fd): ext1 entry from
  loiter, 35 s hold (std z 0.007 m), exit to land; entry step 0.3 %, tilt 0.27 deg, dip 0.011 m; no allocator refusal.
  Part 2 S287 (same README): Position->INDI->Position at speed 1 and 4 PASS (thrust step <= 1.3 %, exit excursion
  18.7 % in +-1 s vs 20 %, tilt <= 0.28 deg, dip <= 0.017 m, osc SUSTAINED False); hole_report FAIL only on the
  stock setpoint topics silent in the mode (needs a mode-aware hole_report before gate use).
- OPEN DESIGN GAP (first, before P6 trajectory rows): no trajectory_setpoint ever reaches the mode: MAVLink
  (mavlink_receiver.cpp:1340,1464) and sim_scenario_player publish it only when accepts_offboard_setpoints, which
  mc_indi_control does not request, so the mode is hold-only. Study done S288 (design/pr_review/SETPOINT_SOURCE.md,
  D-MODE-SETPOINTS): fix = `request.request_offboard_setpoints = true;` in McIndiControl::registerMode()
  (McIndiControl.cpp:143-150), as mc_raptor.cpp:263. NEXT: sonnet medium makes the commit on pr/indi-control
  (F-10, format, gtests, SITL build; also check NaN fields of a position-only setpoint are handled), key 2 (sonnet
  medium, one interface: commit vs D-MODE-SETPOINTS), fix probe = constant LOCAL_NED / scenario-player setpoint leg
  in INDI then sender stop -> hold, no failsafe (probe in SETPOINT_SOURCE.md). Docs page: GLOBAL_INT stays
  OFFBOARD-only; no offboard-loss failsafe in the mode, 200 ms stale hold only.
- MODE_DESIGN rows C (touchdown) and D (resetIntegral) corrected S287. D26 F7, F8 deferred (notes). McIndiControl
  shell not unit tested, NuttX build not run (G7 check later).
- P4.f DONE: design/pr_review/RETEST_PLAN.md, asked as Q40 (open; recommend B). Q40 blocks the sim prune and so
  P4.e (unless the owner answers "prune after P6"); d2.9 + its key 2 continue meanwhile. No WAIT_OWNER while d2.9 runs.
- px4_sitl_indi builds (d2.7); boot start from rc.mc_apps unverified until the first SITL run (retest pre-test).
- d2.9 also carries PR_CONTROL_D26_KEY2 MINORs F3-F8, F10, untested McIndiControl reset wiring, and the NaN yaw
  reference check (PR_CONTROL_D26_RECHECK_KEY2.md last section). Shell never run: first SITL run in P4.f.
  Params renamed for 16 chars: MC_INDI_FRZ_T, MC_INDI_VMAX_UP/DN, MC_INDI_THR_HOV; MC_INDI_ERPM_TO dropped.
- d2.9 carries PR_CONTROL_D25_KEY2 MINORs F1-F7 (F1 q norm check in update, F2 setConfig validation, F4 jerk test at
  non-level attitude/yaw); d2.5 key 2 had 0 BLOCKER/0 MAJOR.
- test.px4board already has CONFIG_MODULES_MC_INDI_CONTROL=y (in cb301ca5e2); d2.7 does px4_sitl_indi, rc.mc_apps, logging.

## Notes
- Gate binary = 903eae63 (D-BINARY-GZFIX): do NOT rebuild build/px4_sitl_default from HEAD for old-gate re-scores.
- G5 trap: key2 rows script writes results/g5_events_s145/key2_rows.md (fixed path): `git checkout` it after use.
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Runner traps: MC_INDI_EN 1 in a params file does not start the module, only MC_RATE_CTL_TYPE 1 does.
  margins_of hangs if ts_true=0. Logger misses the first ~0.2 s of indi_pos_status (late subscription).
- quad5in defaults: bench/params/quad5in_indi_defaults.params (ACT_TC 0.033); MC_INDI_ID_OK 0 halves K.
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM: VS Code indexed an in-repo worktree to 23 GB).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop; 267 Hz
  analytic only. Motor latency optional (lat_s, S175).
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
