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

## Next actions (Q40 ANSWERED 2026-12-04: B, wind 0-8 m/s, gust <= 12 m/s; Q40b (a); D-OWNER-Q40)
1. P4 DONE (S292): PRs #2 (pr/indi-sim -> main) and #3 (pr/indi-control -> pr/indi-sim) open, PR #1 closed;
   option B drops no injector; quad5in airframe 4040 on pr/indi-sim (172e838d99), gz model external
   (PX4_GZ_MODELS); baro fix on pr/indi-sim (design/pr_review/P4E_S292.md). Owner review comments on #2/#3 are
   triaged as in the P4 rule (TRIAGE.tsv) when they arrive. Deferred PR_SIM_KEY2 MINORs stay recorded there.
2. P6.PRE (pre-test on pr/indi-control, 1-3 flights) once P6.S3 (b) is in; G3 B150 sampler uses wind 0-8 m/s,
   gust <= 12 (PID corner flies: results/g3_wind_corner_pid_s293, wind wrapper there holds steady 30 s; G3 wind
   direction should be drawn, the probe was +x only). P6 harness brief must include: n1n4_edges `source` == truth (silent estimator fallback, N1_TILT_RECHECK MINOR);
   NOT-COMPUTED / INVALID rows investigated, never dropped or passed.
3. P6.S3 (G2 accel rows): scorer key 1 d76411c132 (bench/g2_accel_cell.py, 7/7). Before key 2 and any G2 accel
   flight: (a) DONE S293: a_c in indi_control_status.acceleration_setpoint, 9d52af48d5 pushed (PR #3), key 2
   APPROVE (results/p6s3_status_ac_s293/STATUS_AC_KEY2.md; 3 MINORs recorded: held path untested, copyTo
   compile-only, msg comment "has run" = first accepted cycle); (b) indi_control_status added to run_scenario.py
   LOG_TOPICS S293: confirm >= 64 Hz in the P6.PRE log; (c) force-multisine profile in
   bench/disturbance.py. Recon c-source is approximate: never gate evidence. Then key 2 of the scorer.
4. A-60 (v1 gate scripts read the Euler-differenced truth rate): applies only if v2 cites a v1 rate-based number.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4) if
the new allocator keeps those cases; GLOBAL_INT setpoints stay OFFBOARD-only; no offboard-loss failsafe in the mode,
200 ms stale hold only.

## Tasks in flight
- S294: key 2 of bench/g2_accel_cell.py (d76411c132) REJECT (results/p6s3_scorer_key2_s294/G2ACC_KEY2.md: B1 wrong
  loop structure, B2 no-crossover passes, M1 periods, M2 validity). Fix per D-G2ACC-EST in flight -> 
  results/p6s3_scorer_key2_s294/G2ACC_FIX.md; then key 2 re-check by a fresh agent (re-run key2_synth.py/key2_refusals.py).
  P6.PRE flight 1 speed 1 PASS (results/p6_pretest_s294/README.md: rebuilt px4_sitl_indi at 9d52af48d5, entry by
  DO_SET_MODE, exit POSCTL works with a MANUAL_CONTROL stream; status 100 Hz, n1n4 truth PASS, holes PASS, osc 0).
  Speed 4 re-fly in flight -> same README, section "Speed 4". Harness facts for P6 briefs: DO_SET_MODE makes no
  action_request (N2 needs a refused-entry flight with its own marker; N3 needs a trajectory_setpoint stream that
  stops); first status sample 0.16 s after the entry edge (unexplained, n1n4 PASS; bound: N3 INVALID only > 2.2 s).
- S293: P6.S3 (c) force_multisine key 1 34c84d5322 (8/8, end-to-end via score_cell, not yet run in gz; default
  0.08 m/s^2 rms = v1, ~0.5 deg tilt: P6.PRE picks the 2 G2 amplitudes by coherence). Key 2 PASS
  (FORCE_MULTISINE_KEY2.md; MINORs: pass --Tp explicitly when scoring; check the time origin on the first gz run,
  tests re-implement on_clock). Next: key 2 of
  the scorer g2_accel_cell.py (c-source status now exists, 9d52af48d5) -> P6.S3 DONE. Unit-test build dir outside the sim build: /tmp/indi_pr_control_build_s293
  (px4_sitl_test). The SITL build used by flights may predate 9d52af48d5: rebuild px4_sitl_indi before P6.PRE.
- pr/indi-control tip 9d52af48d5 (pushed S293).
- S291: P6.S4 N3 scorer DONE (6c35162b80, N3_RECHECK.md; deferred MINORs F-8/F-9). P6 harness
  brief must say: truth topics logged at >= 50 Hz (else N3 INVALID); an INVALID N3 row is investigated, never
  dropped (a late engagement > 2.2 s shows as INVALID, not FAIL). P6.S3 waits on next action 3 (a)-(c).
- S290 scorers, results/scorers_s290/: P6.S2 (G5 stack validity, N2) DONE 8b1d06d4ad. P6 harness must request the
  INDI switch via action_request / DO_SET_MODE (not `commander mode ext1`) or N2 has no refusal marker.
  P6.S1 N1/N4 DONE S293 (bench/n1n4_edges.py; D-N4-TILT). Residual MINOR: mid-window truth gap not checked.
- pr/indi-control (P4.d2 DONE incl. d2.10 setpoint source, keyed, probe PASS); worktree /tmp/indi_pr_control, runner bench/run_wt_control.sh. Recorded, not fixed: MINORs entry 1-cycle
  delay, reset() default 0, shell wiring untested, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8. McIndiControl
  shell not unit tested, NuttX build not run (G7 check later).
- bench/hole_report.py is mode-aware (d38446cb6c, keyed: HOLE_REPORT_KEY2.md, MAJORs closed; residual MINOR:
  possible end-edge false FAIL if a window ends > 1.5 periods after the last status sample, not seen on real logs).
  S287 pre-test log now FAILs on a status-less INDI window: A-62 (closing test before the P6 pre-test).
- Q40 closed S292 (B, wind 0-8 m/s, gust <= 12 m/s; Q40b (a)). No open owner question.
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
