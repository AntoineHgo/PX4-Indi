# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- No open question. UNFREEZE S347 (D-OWNER-Q56/Q57) for mc_indi_control: two fixes (P6.FW.ENTRY, P6.FW.GAP), then one
  re-fly of every P6 INDI row (P6.REFLY2), new freeze, then B150/PID60. Old freeze D-FREEZE-K85: 56a25bc633, sha 356c9d3a.
  Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Route check S341: design/route_check_341.md (acted on)
Scoring done, 7 leaves closed S341 (P6 21/32). Adopted: close leaves straight from frozen scores; size G3 from PRE.
Rejected: its "close G2.ATT as xy not flown by rule C" (dropping a row needs the owner, directive item 4): fly the xy
accel cells or ask. Cut kept: no v2 drafting until P6 leaves are closed.
S342: supervisor "no DONE leaf for 7 sessions" is stale (S341 closed 7 verified leaves, plan 22/32); no new route
check. Cut: one task per session on the gate leaves (G2.ATT xy, then STEP_RP scorer, G5.11, G3 PRE); nothing else.

## Next actions (open work only; leaves in PLAN.tsv)
0. P6.FW.ENTRY (Q56 B, D-Q56-ENTRY): 5bc955f99b on pr/indi-control (not pushed; MC_INDI_ENT_JERK default 30
   placeholder, 42+15 tests, break-checked), results/p6_fw_entry_s347/README.md. Key 2 -> ENTRY_KEY2.md; N1 probe J 15/30/50
   + stop distance -> results/p6_entry_probe_s347/README.md: step 15.1 -> 0.38 % at J 30, stop not longer; default 30 kept.
   Unit-test build: /tmp/indi_pr_control_build_s293 with PYTHONPATH=/tmp/indi_pr_pydeps ninja.
   Key 2 AGREES (ENTRY_KEY2.md, 6 MINOR). Before the re-fly, one follow-up commit (two keys): seed from an average of
   recent specific-force samples (raw single sample: e 3-5 m/s2 under x5 vibration -> 17-27 deg tilt demand 0.1-0.17 s,
   a G3 risk), tests with non-identity q, vector-vs-per-axis clamp, rejected-cycle hold; yaml long text (release rule).
0a. P6.FW.GAP (D-Q57-GAP, method chosen S347): next session one sonnet-high coder: per-motor gain g_i vs actuator model,
   output-space limits [g u_min, g u_max], sent u/g, hold rules, MC_INDI_GAIN_TC, g_i in status topic; 0.7-motor
   closed-loop test break-checked; then key 2; then draw-007 probe over tau_g {0.2,0.3,0.5,1.0}, nominal g_i ~1.
0c. P6.REFLY2 after both fixes: g7_defaults_diff on the first log, re-fly all P6 INDI rows, new freeze, then B150.
0b. G3 (PRE DONE S345): B150/PID60 after the new freeze. Wrapper fix keyed AGREES (S346);
   016/017 item 2 counted INDI failures (D-AUTO-C-G3ITEM2, OSC016_017_CAUSE.md); 018 fails both -> rule A at verdict.
   Wrapper MINORs (z_rest twice, stale comment): fix only with the next wrapper change. B150 draws: new GNSS nominal. v2 limit (S343): STEP_RP FAILED 6/6,
   accel never settles, steady gap 9-10 % under drag (ramp disturbance vs 0.4 Hz accel loop), results/p6_g2_step_rp_s343.
0c. Report limit (v2): accel xy PM 30.5-33.9 deg (z ~60), crossover 0.4 Hz; G2.ATT and G2.ACCEL FAILED (S342). No cause
   search (verdict as written; freeze holds).
1. P6.G2.RATE: roll/pitch/yaw scorers keyed (Ue break, coherence); leaf closes from the chain cells. hole_report.py
   numpy-2 uint8 crash fixed S338 (e7ab756da0, all axes; key 2 HOLE_FIX_KEY2.md). Hole windows: a single hole > 10 ms
   inside the analysis window needs the GATES "result unchanged without it" check; no leave-out re-score exists
   (yaw amp 0.006 pre-test UNRESOLVED, HOLE_FIX_S338.md): apply per GATES on chain cells (rule B if a script is needed).
5. P6.G5.11 FAILED S342 (D-Q49-FALLBACK-B, param3 0.05 read back from both logs); v2 limit: INDI holds the reset frame.
6. Then G2.STEP_RP/YAW (g2_step_metrics.py), G3 PRE/B150/PID60 (g3_run.py, g3_chain.sh: check option B wind first).
7. P6.G5.10 SKIPPED S311 (covered by G3 C3): when the P6 G3 leaves run, check option B keeps a saturation corner.
8. PR #2, #3 open: triage owner comments per TRIAGE.tsv when they come.
9. Docs page / v2 facts: G5.8 last heartbeat -> flag 5.26-5.27 s in both stacks, 1 Hz status; key 2 needs
   `--variant rc`; arm blocked unless failsafe params are set after the GCS link is up (driver does it); re-arm refused
   while INDI mode selected (select POSCTL first); N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt
   ~42 deg stopping from 3 m/s; A-60 only if v2 cites a v1 rate-based number; outlook: read the stock hover thrust
   estimate instead of MC_INDI_THR_HOV. Limits: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs
   2-4); GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss failsafe in the mode, 200 ms stale hold only; calm-hover
   frozen rpm not observable (Q41).
Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).

## Tasks in flight
- Nothing in flight. S347: key 2 AGREES, N1 probe done (J 30 kept, D-Q56-ENTRY-DEFAULT, bb520f7137). pr/indi-control
  5bc955f99b NOT pushed yet: push it with the next firmware commit (PR #3 is open on it). Next session (2 agents max):
  (1) P6.FW.GAP coder; (2) entry seed-averaging follow-up coder (separate commit, same worktree: run sequentially or
  in a second worktree to avoid build races).
- S344: G3 PRE flown + scored (results/p6_g3_pre/README.md, raw build/g3p6/pre/, loop bench/g3p6_pre_loop.sh): 1/19
  pass. S345 closed a)-c) (A70_FIX.md, PID_REF.md, TELLOSS_EXIT.md, LOC007_CAUSE.md, CHECKER_EXIT.md); runner has
  `--stack pid` and the early-exit timeline. Nothing in flight.
- S341: N1 moving-entry thrust step 15 % (limit 10 % of hover) cause check -> p6_refly_frozen_s337/N1_CAUSE_S341.md;
  Chain final g7_all step still running at S341 end (status.txt may be dirty: commit it next session); G2.ATT xy pre-test
  done (next action 0c; raw build/p6_g2_accel_xy_s341).
- Chain p6_refly_frozen_s337 finished and committed (c3b99bd198), incl. the 14 S340 re-flights and G5.7 (POS_TB 0.3);
  G2/G4 scores SCORES_G2_G4.md; defaults check G7_ALL_S340.md. Not in chain: STEP_RP, chatter 50 Hz probe (item 5),
  FW.KILL, PID cells. Open MINORs: coherence drop window differs
  between keys (no effect); g2_accel_cell.py flat-2 (harmless on z); yaw per-line linearity unverified.
- Worktree /tmp/indi_pr_control (pr/indi-control), runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 (rebuilt S336 at 56a25bc633, sha 356c9d3a; S335 K 7 binary was be8d4a6b; check sha in the run.json
  before reuse); unit-test build /tmp/indi_pr_control_build_s293.
- Recorded, not fixed (pr/indi-control): kill-fix MINORs (Run() wiring untested, readiness while killed m5, docs m4);
  entry 1-cycle delay, reset() default 0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs;
  McIndiControl shell not unit tested, NuttX build not run (G7 later). hole_report residual MINOR end-edge.

## Notes
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM: VS Code indexed an in-repo worktree to 23 GB).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).
- v1 only: gate binary 903eae63 (D-BINARY-GZFIX); key2 rows script writes results/g5_events_s145/key2_rows.md (fixed
  path, `git checkout` it after use).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
