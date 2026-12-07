# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- FROZEN S385: D-FREEZE-0986b4b7 (supersedes K85). Firmware changes only per freeze discipline.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- No open question. Only open P6 leaves: G3.B150, G3.PID60 (batches running).
  Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Cuts in force (route checks S341, 369, 376; S377 cut below)
No v2 drafting until P6 leaves are closed; one leaf per session, order RATE, ACCEL, STEP, then FREEZE. Settle scoring
ambiguities by S337 precedent (rule C) in the same session. No 017 probe, no wrapper MINORs, every row re-flown as gated.
route_check_388/391/396 stand: FAILED P6 rows are final; B150 scored by g3_checks + rule A, no per-run review; PID60
flies alongside; no v2 drafting before B150 is scored. S397 route note (supervisor asked; no new agent, 396 is one
session old): CPU blocker gone (B150 150/150, PID60 60/60 DONE). Only path to the next leaf = final scoring +
verdict note. Cut: no new probes, no A-71/017 work, no per-draw cause search; v2 (P7) starts after both leaves.

## Next actions (open work only; leaves in PLAN.tsv)
v2 limits and docs facts collected so far: design/v2_inputs.md (read at P7, not at launch).
1. P6.G3.B150 + P6.G3.PID60 (bin 0986b4b7, wind 0-8 / gust 12). FLOWN, both DONE (S397). Scoring S397 agent:
   bench/g3p6_final_score.sh all build/g3p6/final_partial -> results/p6_g3_b150/TALLY_FINAL.md, verdict note
   results/p6_g3_b150/SCORES_P6_G3.md. Then write the P6.G3 leaves (B150 FAILED: item 1 LOC 070 INDI-only).
   - Early-exit draws (rpm fault -> stock; 16 by draw 70) fail in g3p6_post.sh: score with
     bench/g3_checks_early_exit.py (key 1) and bench/g3_checks_key2_early_exit.py (key 2, reviewed AGREES), then zstd
     their plain .ulg by hand (g3p6_post.sh step 3). Done up to 070 (KEY2_EARLY_EXIT_S394.md); new: 076 079 (+ later).
   - Item 1 FAIL both keys: 058 (85.7 deg after INDI re-entry; PID ref = PID60 draw 58), 070 (136 deg, INDI-only, PID
     ref 38.5 deg PASS; cause closed A-72). 062 0.189 s vs 0.2 s. FAILED rows final, no fix.
   - Tally: bench/g3p6_tally.py (TALLY_PARTIAL_S394.md, UNSCORED_15_S394.md). PID item 4 fails every draw.
2. PR #2, #3 open: triage owner comments per TRIAGE.tsv when they come.
3. P7 report v2 only after P6 closes (owner directive 2026-12-02 item 12).
Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps.

## Tasks in flight
- S397 agent (sonnet/medium): final scoring of B150 + PID60 -> results/p6_g3_b150/TALLY_FINAL.md + SCORES_P6_G3.md.
  If missing at next launch, re-brief; the script skips draws already scored in build/g3p6/final_partial.
- S395 item 2 keys DONE to draw 79/28: ITEM2_KEYS_S395.md (causes), NAVSKIP_RESCORE_S395.md (key 1 re-run with
  --skip-nav-change into build/g3p6/rescore_navskip/, flips exactly 17 21 35 45 55 59 60 / PID 13 19 22).
  Final scoring: (1) key 1 + --skip-nav-change on every draw (D-AUTO-B-G3NAVSKIP; post.sh not edited while running);
  (2) remaining key disagreements count as item-2 FAIL (D-AUTO-C-G3ITEM2KEYS: INDI 10 34 74, PID 21 so far);
  (3) table skipped land-entry lines both stacks (scorer gives no freq/amp: use ITEM2_KEYS_S395 recomputation, INDI
  21 has 48 dps at 11 Hz); (4) new early-exit draws 076 079 (+ later) through both exit wrappers.
- A-71 (PROBE007): item 5 INDI-only, bounded until B150.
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
