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
   P7.1 inventory DONE: design/v2_results_inventory.md ("Unverified" items 1, 3, 4 settled in its last section).
2. PR #2, #3 open: triage owner comments per TRIAGE.tsv when they come.
Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps.

## Tasks in flight
- S400: P7.6 split by budget into 3 cross-check+fix parts (one agent each, sonnet/medium): A = ch 00-05 + CH3_S399
  items -> report/pdf_v2/reviews/XCHECK_P76_A.md; B = ch 06-07 + FIGS_S399 items; C = ch 08-10 + appendices +
  CH_S399 items. Each agent fixes what its check shows and logs every fix in its file. Then build + P7.7.
  A DONE (1132fddf56), B DONE (reviews/XCHECK_P76_B.md, 0 BLOCKER, all FLAGs in 00-07 resolved). NEXT: part C
  (08, 09, 10, A, B, C + CH_S399 items; B_review_changes FLAG W_MAX/gains on pr/indi-control), then build, mark P7.6.
  Fact: yaw flew MC_INDI_K_Y 10 (default; 4040 sets only K_R/K_P); v2_results_inventory.md header saying K_Y 8.5 is wrong.
  Unverified from B: G5.2/G5.5 limits, N3/N4 thresholds, PID 33 Hz values checked against inventory only.
- S398: chapter 07 written and committed (16 passed / 6 not passed / 1 not tested of 23 rows; G5.11 text corrected by
  hand: stock 0.530 m only from the pre-test at another setting). Open FLAG comments in 07 for P7.6: R20/R4/C20
  wording vs GATES G4, G5.9 first-second unit, derived G3 counts 102/102/100 of 121 to verify. No siunitx in preamble.
- S398: chapter 06 committed (3 FLAG inferences for P7.6: PM vs K trend, PM/DM vs rate, xy PM vs overshoot).
- S398: chapter 08 committed (4 FLAG inferences for P7.6: xy PM cause, step gap cause, draw 70 framing, G5.2 cause;
  2 sentences corrected by hand: PID chatter 4.96e-4 at ~33 Hz, item 4 PID 60/60 without the guard claim).
- S399: P7.4 DONE (figures g2_margins/g3_b150/g4_profiles, inner-loop diagram; b31babd279, scripts 10273b6758).
  P7.5 DONE: all chapters and appendices written (62 pages; appendices a163085a5f). No agent running.
  NEXT: P7.6, one cross-check agent (sonnet/high) of v2 against the P6 results and inventory, resolving every
  % FLAG comment and the items below, then one fix pass. Then P7.7.
  CH3_S399.md: K_Y flown 8.5 (inventory) vs 4040 sets only K_R/K_P (default 10) -> check a frozen-config log's
  initial params; K unit rad/s (yaml) vs 1/s (ch 04).
  01/02/B unverified for P7.6: B last two sentences FLAG (W_MAX refusal, gains independent of PID: check on
  pr/indi-control); 01 gate table paraphrased from MISSION; 02 "tens of ms" rotor lag and accel filtering general.
- P7.6 items besides the FLAG comments: CH_S399.md (09 bring-up must follow docs/en/flight_modes_mc/indi.md on
  pr/indi-control, NOT docs/en/config_mc/indi_control.md on this branch, which is the old two-module page; 20 ms
  telemetry derived; G5.8 link wording); FIGS_S399.md (G2 fig key 1 only, DM limit drawn at the loosest 7.5 ms ->
  per-rate limits needed, accel cells assumed 800 Hz, PID60 denominators assumed 60, G4 limits hard-coded,
  inner-loop diagram not checked against code, yaw G2/lead not drawn).
- P7.3 DONE S398 (chapters 03-05). Chapter 04 uses \indidiagram{inner-loop} (placeholder until diagrams/inner-loop.tex
  exists; macro fails on underscores). Chapters 00-02 still have no \chapter heading, so numbering is off until written.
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
