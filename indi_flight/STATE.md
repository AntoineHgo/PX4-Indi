# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- FROZEN S385: D-FREEZE-0986b4b7 (supersedes K85). Firmware changes only per freeze discipline.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- P6 DONE (S397): last leaves G3.B150 FAILED, G3.PID60 DONE (results/p6_g3_b150/SCORES_P6_G3.md). P7 report v2 ACTIVE.
  G3 chain line from the supervisor is stale: ignore it. No open question.
  Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Cuts in force
P6 rows are final (route checks 388/391/396/S397): no re-fly, no probe, no per-draw cause search (A-71, A-72, 017
go to the v2 limits text as stated). P7 economy per QUESTIONS.md addendum 8: one cross-check agent against the P6
results, one fix pass, page check, skeptical-expert reread.

## Next actions (open work only; leaves in PLAN.tsv)
v2 limits and docs facts collected so far: design/v2_inputs.md (read at P7, not at launch).
1. P7 report v2 (QUESTIONS.md directives 2026-11-28 queued + 2026-12-02 item 12): split P7 into leaves in
   PLAN.tsv (outline, design chapters, validation from P6, limits/bring-up/why the architecture changed, cross-check +
   fix, page check + reread), then write report/pdf_v2/ from design/v2_inputs.md and the P6 SCORES files.
   G3 facts for v2: B150 NOT PASSED, items 1 (58 70 103 140, all rpm-fault early-exit + INDI re-entry), 2 (19), 4 (19),
   5 (21) fail, item 3 passes; INDI-only on draws 0-59 except item 4; PID60 item 4 fails 60/60 (guard).
   P7.1 inventory DONE: design/v2_results_inventory.md (read its "Unverified" list before P7.4). Settle before
   P7.4: (a) N4 holes settled: D-AUTO-C-N4HOLES, PASS (status-topic gaps go to v2 limits); (b) G5.11 xy limit 1 m (amendments)
   vs 0.5 m (scorer): find the source; NOT PASSED either way (1.118 m > 1 m), v2 states the limit used.
2. PR #2, #3 open: triage owner comments per TRIAGE.tsv when they come.
Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps.

## Tasks in flight
- S398: P7.3 part 2 running: chapters/04_inner_loop.tex and 05_outer_loop.tex (sonnet/medium, one agent each, sources
  /tmp/indi_pr_control at f360337378 = frozen binary). If cut: check both files, rebuild with build.sh, relaunch the missing one.
- P7.3 part 1 done S397: chapters/03_architecture.tex + diagrams/architecture_flow.tex (follows the
  code where MODE_DESIGN.md differs: per-motor gain MC_INDI_GAIN_TC, MC_INDI_ENT_JERK, gyro freshness in the arming
  check, NaN motor sample on kill/disarm, estimator-reset handling, rotor-loss tolerance only in mode). Chapter 03
  uses \ref, switch to \cref once 04/05 have \chapter headings. Next P7.3 part 2: chapters 04, 05 (sonnet/medium,
  one agent each, same brief style; sources MODE_DESIGN.md + /tmp/indi_pr_control code + v1 chapters as wording).
- 017 probe INDI half DEFERRED (results/p6_g3_017_probe_s350/README.md).
- Worktree /tmp/indi_pr_control (pr/indi-control), runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 (check sha in the run.json before reuse).
- Recorded, not fixed (pr/indi-control): SEED_KEY2 MINORs 2-3; kill-fix MINORs; entry 1-cycle delay, reset() default
  0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs; McIndiControl shell not unit tested,
  NuttX build not run (G7 later). hole_report residual MINOR end-edge. G3 PRE MINORs: results/p6_g3_pre/README.md.

## Notes
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
