# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary
- Deliverable: INDI as PX4 flight mode `mc_indi_control`, stock stack zero diff; PRs #2 `pr/indi-sim`, #3
  `pr/indi-control` on owner's fork. Report v2 PDF (pre-tuning); v3 after G3 verdict (Q60 B). Sim only, one 5-inch quad.
- GATE_STATUS.tsv = v1 verdicts (history). History: JOURNAL.md (S429 summary, P8, P9.4-P9.7 in S455 line).

## Status
- Freeze D-FREEZE-ba446c3a (pr/indi-control ba446c3aa1, unpushed); D-FREEZE-8bd32ce9 (set F) is history for re-fly.
- F-10 for every coder brief. Commit trailer: AGENTS.md wins, `Assisted-by:` only. Directive 2026-12-05 rules A/B/C:
  record each use as D-AUTO-<rule>-<row> plus a digest line. DONE stays absent until report v3 is done.

## Next actions (open work only)
S. G3 verdict DONE S464: NOT PASSED (items 2, 3, 5 INDI-only; item 1 0 LOC), GATES "G3 verdict, re-fly on freeze
   ba446c3a (S464)". Leftover (not verdict-deciding): record 75/76/143 (INDI entry refused, A-76) in report v3.
   Q35 C guard applied S465: item 4 0 counted (9 shared draws INDI 0.51-0.61 m < PID 0.79-0.86 m), ITEM4_Q35C.md;
   its 2 flags (metric = horizontal RMS; key-1 RMS not compared) go into report v3 text.
R. P9.8.R split S466 into leaves R1-R5 (PLAN.tsv; list results/p98_refly/ROWS_8BD32CE9.md). R1 (G5 rows, 33
   DONE S470: 33/33 PASS both keys (g5_refly/SCORES_*.md); A-77 vstep vx offset (bound, report v3 limit).
   R2+R4+R3 = ONE detached batch (47 cells, launched S470 ~14:15Z, ~1.5-2 h, pre-test 4/4 rc 0 + key-1 verdicts):
   results/p98_refly/g2g4_refly/README.md (resume command), status.txt dirty = running batch output. While it has
   no DONE line, do not spend a session checking it. At DONE: score per leaf with the p85 key-1/key-2 scorers (G4
   scorers need scipy: run in docker via run_wt_f5.sh, see README), one haiku agent per leaf, max 2 at a time.
   Not pre-tested: ACCEL x/y (drive_bp.py) and rate pitch/yaw cells: check their rc first.
   R5 is optional (reported only), last, and cut if the v3 budget is tight. Stagger CPU jobs (shared host).
   S471 R2 scored (SCORES_R2_G2ACCEL.md "Verdict reading"): z 4/4, xy 6/6 valid PASS (PM 45.5-46.9, F5 lag
   explained), x_amp2.0_s1 INVALID (A-78): after batch DONE re-fly it alone (move its build dir aside, then
   CELLS="indi_g2accel_x_amp2.0_s1" loop.sh; rc-0 status line must not skip it), score, close R2.
   R4 scored (SCORES_R4_G2RATE.md "Verdict reading"): all valid margins PASS both keys, STEP_YAW 3/3; re-fly
   pitch_800hz_s2 (flight FAILED, rc 0 misreported), roll_800hz_s1, roll_400hz_s1 (holes) with the R2 cell.
   rc 0 in status.txt does not prove a good flight: grep each <cell>.out for FAILED before scoring R3.
V. OWNER DIRECTIVE 2026-12-13: NO v3 writing until owner approves. When P9.8.R is done: blocking checkpoint question
   (G3 verdict, R1-R5 outcomes, v3 scope + chapter plan, cost), WAIT_OWNER, stop. S470 v3 text predates it (kept).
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
