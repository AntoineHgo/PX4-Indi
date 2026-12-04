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
RC100 (S289, design/route_check_100.md) current; blocker of P4.e.1 = Q40 only. Cuts adopted: setpoint fix = own
leaf P4.d2.10 (one commit, one key 2, probe reuses the pre-test harness, no new scorer, NaN check = one gtest);
draft both PR bodies while Q40 is open. Not adopted: opening pr/indi-sim before Q40 (Q40 told the owner P4.e waits
for the option unless they answer "prune after P6"; reversing that unasked is not ours). RC99 cuts (b), (f) stand.

## Next actions (Q40 ANSWERED 2026-12-04: B, wind 0-10 m/s, gust <= 15 m/s; Q40b (a); D-OWNER-Q40)
1. P4 DONE (S292): PRs #2 (pr/indi-sim -> main) and #3 (pr/indi-control -> pr/indi-sim) open, PR #1 closed;
   option B drops no injector; quad5in airframe 4040 on pr/indi-sim (172e838d99), gz model external
   (PX4_GZ_MODELS); baro fix on pr/indi-sim (design/pr_review/P4E_S292.md). Owner review comments on #2/#3 are
   triaged as in the P4 rule (TRIAGE.tsv) when they arrive. Deferred PR_SIM_KEY2 MINORs stay recorded there.
2. P6.S1: finish per "Tasks in flight" S292 (i)-(iii). Add P6 leaves per D-OWNER-Q40 (one per row,
   P6.G<n>.<row>); amend RETEST_PLAN G3 wind/gust and fly the PID wind corner once (O-13) before the G3 set.
3. P6.S3 (G2 accel rows): scorer key 1 d76411c132 (bench/g2_accel_cell.py, 7/7). Before key 2 and any G2 accel
   flight: (a) firmware commit on pr/indi-control publishing a_c (IndiPositionLoop.cpp:157) as
   indi_control_status.acceleration_setpoint[3] NED (status-only, two keys, gtest); (b) bench LOG_TOPICS logs
   indi_control_status at full rate (debug profile is 20 Hz, scorer needs >= 64 Hz); (c) force-multisine profile in
   bench/disturbance.py. Recon c-source is approximate: never gate evidence. Then key 2 of the scorer.
4. A-60 (v1 gate scripts read the Euler-differenced truth rate): applies only if v2 cites a v1 rate-based number.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4) if
the new allocator keeps those cases; GLOBAL_INT setpoints stay OFFBOARD-only; no offboard-loss failsafe in the mode,
200 ms stale hold only.

## Tasks in flight
- S292: P6.S1 Q40b (a) committed 3c8d4328d4 (results/scorers_s290/N1_TILT_Q40B.md, 24/0 self-tests, break-check
  ok, no real ulog scored). Open before P6.S1 DONE: (i) the change also redefines the N4 exit tilt (shared
  function); decide in DECISIONS (keep: same step definition both edges, or restore G5.7 at exit where the stock
  setpoint exists) and record; (ii) empty truth window gives NOT-COMPUTED (script has no INVALID) - harness brief
  must treat it as investigate, never pass; (iii) one targeted re-check agent (sonnet medium, tilt change only,
  incl. one real S287 pre-test ulog), then P6.S1 DONE with evidence the re-check file.
- S291: P6.S4 N3 scorer DONE (6c35162b80, N3_RECHECK.md; deferred MINORs F-8/F-9). P6 harness
  brief must say: truth topics logged at >= 50 Hz (else N3 INVALID); an INVALID N3 row is investigated, never
  dropped (a late engagement > 2.2 s shows as INVALID, not FAIL). P6.S3 waits on next action 3 (a)-(c).
- S290 scorers, results/scorers_s290/: P6.S2 (G5 stack validity, N2) DONE 8b1d06d4ad. P6 harness must request the
  INDI switch via action_request / DO_SET_MODE (not `commander mode ext1`) or N2 has no refusal marker.
  P6.S1 N1/N4 (bench/n1n4_edges.py, fix 7a0395e6aa): thrust/dip/LOC/silence CLOSED (N1N4_RECHECK.md). Tilt jump
  waits Q40b (QUESTIONS.md S290 update 4): on answer (a) replace g57 tilt_metrics call by the 0.1 s truth-tilt step,
  one test, break-check, targeted re-check, then P6.S1 DONE. Residual MINOR: mid-window truth gap not checked.
- pr/indi-control tip f65b3a6227 (P4.d2 DONE incl. d2.10 setpoint source, keyed, probe PASS), not pushed (P4.e
  pushes); worktree /tmp/indi_pr_control, runner bench/run_wt_control.sh. Recorded, not fixed: MINORs entry 1-cycle
  delay, reset() default 0, shell wiring untested, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8. McIndiControl
  shell not unit tested, NuttX build not run (G7 check later).
- bench/hole_report.py is mode-aware (d38446cb6c, keyed: HOLE_REPORT_KEY2.md, MAJORs closed; residual MINOR:
  possible end-edge false FAIL if a window ends > 1.5 periods after the last status sample, not seen on real logs).
  S287 pre-test log now FAILs on a status-less INDI window: A-62 (closing test before the P6 pre-test).
- Q40 closed S292 (B, wind 0-10 m/s, gust <= 15 m/s; Q40b (a)). No open owner question.
- Params renamed for 16 chars: MC_INDI_FRZ_T, MC_INDI_VMAX_UP/DN, MC_INDI_THR_HOV; MC_INDI_ERPM_TO dropped.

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
