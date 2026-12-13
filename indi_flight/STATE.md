# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary
- Deliverable: INDI as PX4 flight mode `mc_indi_control`, stock stack zero diff; PRs #2 `pr/indi-sim`, #3
  `pr/indi-control` on owner's fork. Report v2 PDF (pre-tuning); v3 after G3 verdict (Q60 B). Sim only, one 5-inch quad.
- GATE_STATUS.tsv = v1 verdicts (history). History: JOURNAL.md (S429 summary, P8, P9.4-P9.7 in S455 line).

## Status
- Q63 answered (all A, S473): v3 writing unblocked; G2.RATE PASSED 15/15 on ba446c3a (GATES). Freeze D-FREEZE-ba446c3a (pr/indi-control ba446c3aa1, unpushed); D-FREEZE-8bd32ce9 (set F) is history for re-fly.
- F-10 for every coder brief. Commit trailer: AGENTS.md wins, `Assisted-by:` only. Directive 2026-12-05 rules A/B/C:
  record each use as D-AUTO-<rule>-<row> plus a digest line. DONE stays absent until report v3 is done.

## Next actions (open work only)
S. G3 verdict DONE S464: NOT PASSED (items 2, 3, 5 INDI-only; item 1 0 LOC), GATES "G3 verdict, re-fly on freeze
   ba446c3a (S464)". Leftover (not verdict-deciding): record 75/76/143 (INDI entry refused, A-76) in report v3.
   Q35 C guard applied S465: item 4 0 counted (9 shared draws INDI 0.51-0.61 m < PID 0.79-0.86 m), ITEM4_Q35C.md;
   its 2 flags (metric = horizontal RMS; key-1 RMS not compared) go into report v3 text.
R. P9.8.R split S466 into leaves R1-R5 (PLAN.tsv; list results/p98_refly/ROWS_8BD32CE9.md). R1 (G5 rows, 33
   DONE S470: 33/33 PASS both keys (g5_refly/SCORES_*.md); A-77 vstep vx offset (bound, report v3 limit).
   S472: R2 DONE (11/11 PASS), R3 DONE (18/18 PASS). S473: R4 DONE (G2.RATE PASSED 15/15, Q63 q1 A).
   R5 DONE S473 (0/8 both keys, reported only; step_rp_r5/SCORES.md). R6 (D-P98-R6): S473 batch flew 12/39 ok,
   27 rc=2 (drivers deleted by cleanup 60eda95871; restored S474 0f1fb3a490). S474 chain /tmp/p98_r6/chain_r6_rest.sh
   re-flew the 27. R6 DONE S475: 39/39 valid, every computed row passes (g5b_r6/SCORES.md); R6 text in
   07_validation/08_limits committed S475 (report/v3/R6_TEXT_S475.md). A-81 (N1 time to rest) logged.
   C_traceability.tex on ba446c3a committed S475 (APPENDIX_S470.md "C_traceability (S475)"; 5 rows Unverified:
   G2.ACCEL_INV, G3.PRE, G3.WIND_PID, G5.10, v2 inventory). P9.9.3 DONE S476 (c87676044b, SUMMARY_TEXT_S476.md).
   P9.9.4: review S476 (REVIEW_S476.md, 1 BLOCKER/3 MAJOR/6 MINOR) and fix pass S476 (FIXES_S476.md, 91184c664e,
   PDF 75 pp) done. Left for P9.9.4: (a) BLOCKER/MAJOR re-check by a fresh haiku/sonnet low agent against
   REVIEW_S476.md + FIXES_S476.md; include the new G3 sentence "Items 1 to 5 fail on 0, 7, 1, 150, 3 of 150 draws"
   (check vs 07 tab:val_g3_items: 34/1/9/15, may be PID or wrong); (b) figure g2_margins may still plot 0986b4b7
   points (regenerate with its bench/report_figs script or caption it); (c) MINOR 10 (08 chatter/logging-gap
   numbers) stays Unverified. Then mark P9.9.4 DONE and write the v3 checkpoint to the owner.
V. v3 writing approved (Q63 q3 A; ch 2 keeps P8.4 numbers, freeze 0986b4b7 named, not re-flown).
   P9.9.2 G4/G5/N part written S473 (07_validation.tex, notes report/v3/G4G5N_TEXT_S473.md; 3 Unverified there).
   G5.7/G5.8/G5.9K/R/N1-N5 text still on S373 numbers: P9.8.R6 (D-P98-R6) re-fly ~30 flights after R5, one haiku
   agent alone on host, drivers/scorers of results/p6_refly2/SCORES_G5B.md, then update val_g5/val_n. Stale:
   08_limits sec:lim_g52, sec:lim_ekf (P9.9.3). G2 part DONE S473 (notes report/v3/G2_TEXT_S473.md,
   4 Unverified). P9.9.2 left: val_g5/val_n after R6. P9.9.3 stale: 08_limits sec:lim_pm, sec:lim_step (old PM
   30.5-32.8 and STEP_RP numbers), 00_summary.tex, C_traceability.tex. (ch 6 numbers: R2 ACCEL, R4 RATE/STEP_YAW, R5 STEP_RP, G1 host-load limit).
   P9.9 report v3 (Q60 B), leaves P9.9.1-4 in PLAN. P9.9.1 DONE S470 (report/pdf_v3/, ch 4/5/10/A_parameters,
   report/v3/DESIGN_TEXT_S470.md); open: 09_bringup cites sec:lim_passed (ch 8, update in P9.9.3); A-77 limit line.
   G3 ch 7 + ch 8 G3 limits written S470 (report/v3/G3_TEXT_S470.md; fig bench/report_figs_v3/g3_b150.py). Its
   flags for P9.9.4 review: GATES G3 wind text 0-5/gust 3-9 vs flown 0-8/12 (Q40 B, check GATES amendment);
   Unverified causes on new freeze (item 3 draw 123, items 2/5 grouping from old freeze). Appendix B/C updated S470
   (report/v3/APPENDIX_S470.md): G2/G4 PLACEHOLDER line in B and row in C, fill after R2-R4 scoring. Still stale:
   00_summary.tex, 08_limits.tex non-G3 parts (OUTLINE "outdated" list), ch 6/8 numbers (P9.9.2), ch 1/11 (P9.9.3).
   Outline report/v3/OUTLINE.md; deferred to after the G3 verdict:
   A-75, F-fix MINORs, A-4/A-6/A-34/A-35; A-74 only a v3 limit sentence. Keep build/p84b, build/p85 raw logs until v3.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- Scratch build/g3p6/rs_one* (guard blocks rm). INDI raw build/g3p6/p98_b150.
- Freeze binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4 sha 3d97667b...435a (worktree branch
  pr/indi-control-f5 = pr/indi-control = ba446c3aa1); the /tmp/indi_pr_control binary is stale (pre-F5).
- Guard blocks indi_project/docker/run.sh for agents: they used /tmp wrappers on image px4-indi-sim (S436).
- Previous freeze D-FREEZE-8bd32ce9 (results/p82f3_freeze/README.md): pr/indi-control 8bd32ce9b5, binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 7dd93a74...0f06; /tmp wiped at reboot: rebuild if missing.
- Use /usr/bin/python3 (PATH python3 venv lacks pyulog).

## Notes
- Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps. Worktree /tmp/indi_pr_control
  (pr/indi-control), runner bench/run_wt_control.sh, SITL binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
  (check sha in the run.json before reuse).
- Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
  NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
- Recorded, not fixed (pr/indi-control): SEED_KEY2 MINORs 2-3; kill-fix MINORs; entry 1-cycle delay, reset() default
  0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs; McIndiControl shell not unit tested.
- Report v2 unverified items (as stated in its text): draws 58/103/140 LOC mechanisms, re-arm refusal cause inferred
  from code, ch 08 "backup cadence" scope item from design/v2_inputs.md only.
- Guard blocks long `git commit -m`: use `-F <file>`; blocks `rm -r` with variable paths. Worktrees and big builds go
  OUTSIDE the repo (S196 OOM). Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).

## Open problems (deferred, written up in the report limits)
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72; 017 probe INDI half deferred.
