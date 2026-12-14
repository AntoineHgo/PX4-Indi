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
W. Owner directive 2026-12-14 (QUESTIONS.md): ~15 new v3 figures INDI vs PID (PLAN P10.1-P10.7), then Q65
   checkpoint and DONE. Q64 closed (A/A): ch 10 G6-outlook sentence added S478 (PDF not yet rebuilt: P10.5).
   Do not push to or rework PR branches while the owner waits for reviews.
   P10.1 DONE: report/v3/FIG_PLAN_S478.md (17 candidates; D-P10-FIGDATA: freeze-binary data only).
   P10.2 done S478: F01-F03, F05, F07, F15 (g3_figs.py, cache build/figcache_g3, FIGS_G3_S478.md), F13, F14
   (FIGS_INDI_S478.md). F04 dropped (no wind dependence, F15 colour). F06 built, not inserted (INDI publishes no
   attitude/rate setpoint; references differ). 9 figures so far -> need ~6 more: F08-F11 from the flights, plus
   candidates: G5 hold (F12) / G5.5 (F16) need stock-PID flights M5 (optional, 18).
   P10.5 part 1 done S478: 8 figures in ch 07 (sec:val_g3_pid, G4 chatter) and 08 (lim_step), PDF 82 pp.
   P10.3 done (30/30 flights). P10.4 done S479 (dbb8f43cc8): F08-F11 p10_flight_figs.py, captions
   report/v3/FIGS_P10_S479.md (gust applied, along y; unverified: p98_g5 seeds sha, F11 axis inferred, F09 z offset).
   P10.5 done S479 (c298327bb9): F08-F10 ch 07 sec:val_g3_pid, F11 ch 08; PDF 87 pp. P10.6 review done S479 (report/v3/REVIEW_FIGS_S479.md,
   0 BLOCKER/3 MAJOR/6 MINOR). Next: P10.6 fix pass (one sonnet medium: captions per MAJOR 1-3 + MINORs,
   F10 title gust_y, F09 setpoint/label; say 3d97667b = binary sha256 of commit ba446c3a; rebuild PDF), then
   targeted re-check of MAJOR 1-3 only (haiku low), P10.7 Q65 + DONE. PID vstep oddity: A-82 (bounded).
   12 figures (F12/F16 via M5 only if cheap).
   Report v3 S477: report/pdf_v3/indi_report_v3.pdf 75 pp (RECHECK_S477.md, FIGS_S477.md, DOCS_S477.md).
   Left in v3 as stated Unverified: MINOR 10 (08 chatter/logging-gap numbers), K=8.5 "highest gain" claim, 8 Hz peak.
   GATE_STATUS v3.* rows S477 (19 passed / 2 not passed / 1 not tested; GATES "G5 and N re-fly on freeze ba446c3a").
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
