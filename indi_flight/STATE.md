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
2. P4.d2.6 key 2, then d2.7.. on pr/indi-control (worktree /tmp/indi_pr_control, tip ff3a6ebb3e), one leaf = one commit, order = PLAN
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
- S285: key 2 done (PR_CONTROL_D26_KEY2.md, 90484d8821): MAJOR F1 (reset re-base of hold) + F2 (fresh-but-invalid
  setpoint); MINOR F3-F8, F10 -> d2.9. Fix agent in flight: amends ff3a6ebb3e, notes design/pr_review/PR_CONTROL_D26_FIX.md.
  If cut: check worktree `git -C /tmp/indi_pr_control log -1` / status, relaunch the fix. After the fix: one short
  targeted re-check of F1/F2 only (RC99 a), file PR_CONTROL_D26_RECHECK_KEY2.md citing the new sha, then P4.d2.6 DONE.
  Docs draft done (DOCS_PAGE_DRAFT.md, 7df335aec3): TODOs wait for d2.7.
- (history) Key 2 of P4.d2.6 commit ff3a6ebb3e (worktree tip; notes PR_CONTROL_D26_NOTES.md,
  12 new tests, 17 break-checks) on entry/exit/hold + bumpless init + attitude-reset adaptation only (RC99 c), one
  sonnet high agent, file design/pr_review/PR_CONTROL_D26_KEY2.md citing ff3a6ebb3e; BLOCKER/MAJOR fixed, then
  P4.d2.6 DONE. Also ask it: local-position/heading reset does not move the hold capture (coder's unverified item;
  stock re-bases setpoints on xy/z/heading reset) — MAJOR or d2.9? Shell itself never run: first SITL run in P4.f.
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
