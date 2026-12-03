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
RC262/RC267 current. S270: verdicts frozen until P6; no route-check agent bought while P4 has a defined plan.

## Next actions (P4 rebuild, order = directive item 10; gate rows re-planned via the (c) question, then P5)
1. P4.d1.3 second key on the pr/indi-sim diff -> design/pr_review/PR_SIM_KEY2.md; P4.d1.4 smoke flight ->
   results/pr_sim_smoke_s279/README.md. Fix findings on the branch before P4.d2.
2. P4.d2.1.. pr/indi-control from pr/indi-sim (worktree /tmp/indi_pr_control), one leaf = one commit, order =
   PLAN leaf order; brief every coder with F-10 and MODE_DESIGN.md.
3. Sim prune (injectors, baro fix e.g. 74a41870c9): once P5 fixes the campaign list, before P4.e.1. Same time:
   PR_SIM_KEY2 row 4 (quad5in model absent upstream: add the model or keep the airframe out of the PR).
4. After the S279 fix pass: one short targeted re-check of key-2 rows 0-3 only (haiku/sonnet low), then P4.d1.3 DONE
   (evidence = PR_SIM_KEY2.md + new tip sha). v1 note: old ground truth angular_velocity was Euler-differenced
   (key-2 row 1); check whether any v1 keyed script read it before v2 cites v1 numbers (ANOMALIES line if so).
5. (e) PRs on the fork, general comment + close PR #1; (f) P5 retest plan.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4) if
the new allocator keeps those cases.

## Tasks in flight
S279: key-2 done (0 BLOCKER, 5 MAJOR); fix pass rows 0-3 + autosquash (sonnet high) -> section "Fix pass S279"
in design/pr_review/PR_SIM_KEY2.md, results/pr_sim_fix_s279/; P4.d2.1 libs commit on
pr/indi-control (worktree /tmp/indi_pr_control, sonnet medium) -> results/pr_control_d21_s279/README.md.
Resume: read those files; relaunch the missing one. pr/indi-sim has fixup 516a88d515 (build fix) on top: squash it
together with the key-2 fixes (`GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash main`), then rebase
pr/indi-control onto the new pr/indi-sim and update the shas cited in PLAN/key-2 note.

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
