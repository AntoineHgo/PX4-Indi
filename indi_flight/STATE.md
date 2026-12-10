# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary of the v2 deliverable (S401, 2026-12-08; DONE removed by the owner for the 2026-12-08 tuning directive)
- Deliverable: INDI as its own PX4 flight mode, `mc_indi_control` (rate INDI + acceleration INDI + own allocator),
  stock stack at zero diff; stacked PRs on the owner's fork: #2 `pr/indi-sim`, #3 `pr/indi-control` (open, owner review).
- Report v2: `report/pdf_v2/indi_report_v2.pdf` (63 pages, builds from a clean checkout with `report/pdf_v2/build.sh`),
  cross-checked against the P6 results (reviews/XCHECK_P76_A/B/C.md), skeptical-expert reread (REREAD_P77.md), every
  page checked (PAGECHECK_P77.md). v1 PDF `report/pdf/indi_report.pdf` stays as history.
- P6 verdicts (frozen config D-FREEZE-0986b4b7, PLAN.tsv): 16 of 23 gate rows PASSED, 6 NOT PASSED, 1 not tested.
  NOT PASSED: G2.ATT/G2.ACCEL xy (accel-loop PM 30.5-32.8 deg vs 45), G2.STEP_RP (does not settle), G3.B150 (52 of 150
  draws fail an item; 4 LOC on rpm-fault draws), G5.2 (settle 4.06 s vs 4 s; PID 4.30 s), G5.11 (EKF reset excursion
  0.985-1.118 m vs 0.5). G5.10 saturation part skipped. Rate loop passes all 15 margin cells (worst PM 46.24 deg).
- All evidence is Gazebo simulation of one 5-inch ~600 g quad; no hardware flight. Bring-up checklist: report ch 09.
- GATE_STATUS.tsv holds the v1 verdicts (history, G3/G6 NOT PASSED there); not edited for P6 (owner directive 2026-12-03).

## Status
- Freeze D-FREEZE-0986b4b7 LIFTED for tuning (directive 2026-12-08 step 2, D-OWNER-Q58). New freeze at the end of P8.2.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Q59 answered A (vel-step log diagnosis first). Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only)
0. P8.2.f per Q59 owner answer A (2026-12-10), in order: (1) no flight: vel-step stall diagnosis from e3 logs
   (build/p82e3_training/vstep_s{1,2}, frozen p6_refly_frozen_s337 indi_offb_vel_step_s{1,2}) + overshoot window
   fix (ends before step-down, both stacks, GATES "Owner amendment 2026-12-08" note), re-score B and frozen ->
   TUNING_RESULTS.md e5; (2) ~6 flights on att P 9 / XY_P 0.6 / XY_VP 2.4: xy bp 3 seeds Tp 20, vel step s1-2, H1;
   (3) only if (1) names a cause and att P 9 still stalls: <= 4 flights; (4) freeze, limits in report.
   Then P8.4 (comparison set), P8.5 (gate rows). Robustness work paused. Archive files (*_ARCHIVE.md): grep only.
1. P8.3 tuned PID DONE (bench/params/quad5in_pid_tuned.params, PID_TUNING_RESULTS.md, ZRETUNE.md). PID hover
   z_rms 0.056 single seed: report as single-seed, reopen if step 4 hover shows it.
2. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- S420: PLAN P8.2.f1 and f2 DONE. Window fix key 2 AGREES (design/tuning/VSTEP_WINDOW_KEY2.md, self-test
  bench/tests/test_vstep_window_key2.py; MINORs: negative step collapses window, silent vhold fallback -> add
  edge_source field, p82f1 README line 72 stale). Still to do (haiku/sonnet medium): PID notes
  (PID_TUNING_RESULTS.md, p83c_pid) and p82f2 README to quote the new-window overshoot.
- NEXT: step (3) <= 4 flights (one session) on the plateau cause, then f3 freeze.
- Route check 100 done (design/route_check_100.md): on path; only blocker of f1 is key 2. Its item 6 (skip step 3)
  NOT taken: the Q59 condition for step 3 holds (cause named, set F plateau 1.87 m/s), so step 3 stays, capped at
  <= 4 flights in ONE session, then f3 freeze whatever it shows (plateau goes to report limits if not removed).
  New worktrees/builds outside /tmp is wiped at reboot: use build/ or ~/indi_wt (not inside the repo tree watched).
- S418: /tmp wiped by reboot (2026-12-10 12:34): worktree /tmp/indi_pr_control, its SITL build and the UNCOMMITTED
  S402 diagnostic diff are LOST (D-DIAGDIFF-LOST). 46dc60edf1 was on no branch: local pr/indi-control fast-forwarded
  to it (still unpushed). New flights use a rebuild from pr/indi-control without the diagnostic fields.
- S418 agents f1/f2 were cut by the session end; partial outputs committed S419 (5266d72cc2). Worktree
  /tmp/indi_pr_control and its SITL build were rebuilt by f2 (build/p82f2_confirm/build.out).
- P8.2.f step (1) DONE S419 (ac42b3ad3d, results/p82f1_vstep_diag/README.md): stall = small P command 2.4*(2-vx)
  + ~1.4 deg attitude undershoot at att P 9-10, no limit active; set F plateau 1.87 m/s (milder). Overshoot window
  fixed (GATES "Scorer fix 2026-12-10", D-VSTEP-WINDOW): KEY 2 of track_metrics.py diff + self-test still to do
  (sonnet medium). PID notes (PID_TUNING_RESULTS.md, p83c_pid) quote old-window overshoot: update after key 2.
  Use /usr/bin/python3 (PATH python3 venv lacks pyulog).
- P8.2.f step (2) DONE S419 (results/p82f2_confirm/README.md, binary 43fbe784...8be): set F 8 flights; xy bp PM
  48.4-52.8, GM 8.6-8.8 dB, xover 0.39-0.40 Hz (x s1, y s3 invalid on cross-check 14.8/12.0 deg > 10, coherence
  >= 0.94); vstep t90 0.44 s, settle 0.95 s, overshoot (new window) 0.76/1.20 %, z dip 11-13 cm; hover z_rms 0.070.
  README overshoot 4.95/5.64 is the OLD window. Set F confirmed only from driver.log, not ulg params.
- NEXT: P8.2.f step (3): set F still plateaus (1.87 m/s), cause named -> <= 4 flights testing it (e.g. att P / XY_VP
  so delivered tilt meets demand), then step (4) freeze. First: key 2 of the window fix (above).
- P8.2.b done: 46dc60edf1 on pr/indi-control (NOT pushed; push with key 2 AGREES), 228/0 unit tests, break-check
  ok; SITL binary sha c7a23bd9... includes the diagnostic diff. Unit tests now via build/px4_sitl_test in the worktree
  (/tmp/indi_pr_control_build_s293 is gone). Not flown yet: first velocity-step probe after key 2.
- P8.2.b2 key 2 AGREES (ZFIX_KEY2.md, 0 BLOCKER/MAJOR). MINORs to fold into the next pr/indi-control commit
  batch: hpp header comment lacks c = -t_c.z_b (1); keep MC_INDI_THR_MIN > 0 (2); tests for z_only tilted path /
  blend freeze at thr_min (3). pr/indi-control push deferred to the end-of-P8.2 freeze.
- /tmp/indi_pr_control has an UNCOMMITTED diagnostic diff (IndiControlStatus extra fields, 400 Hz status; S402,
  "not for merge"): never commit it, never discard it without a decision.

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
