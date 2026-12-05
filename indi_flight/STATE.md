# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control (QUESTIONS.md directive 2026-12-02 late). P6 = retest.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- Open owner question Q49 (S311): G5.11 xy test defect, blocking for that row only; other leaves continue.

## Route check (S315; RC104 design/route_check_313.md stands)
Supervisor: 4 sessions without a verified leaf. The blocker was the G5.5 batch; it ended, S315 declared P6.G5.5 FAILED.
Next leaf: none can be DONE cheaply; G5.5 o5/o6 is an INDI-only gate failure -> one session of cause search (rule),
then re-open the decision it depends on or ask the owner. Order after it: G4 -> G2.RATE -> G3 last.
Cut: G5.7 deferred (needs P6.S1, no leaf ready); G2.STEP_* wait for G2.RATE tooling. Parked: G2.ATT, G5.11 xy (Q49).

## Next actions (P6, option B per D-OWNER-Q40: wind 0-8 m/s, gust <= 12 m/s; leaves in PLAN.tsv)
1. P6.G5.5 fix (cause found S315, CAUSE_S315.md, D-THRMIN-5IN): one sonnet-medium agent: (a) commit on pr/indi-control
   (worktree /tmp/indi_pr_control) `param set-default MC_INDI_THR_MIN 0.05` in airframe 4040_gz_quad5in + docs page line
   "set MC_INDI_THR_MIN like MPC_THR_MIN"; rebuild px4_sitl_indi; (b) scan the other P6 INDI logs for thrust at the 0.12
   floor (bench/g55_z_trace.py), list rows touched; (c) re-fly INDI o5/o6 x 3 seeds with batch_g55.sh's command
   (new folder results/p6_g5_5_s315/), score with score_g55.py both keys; then P6.G5.5 re-declared (FAILED row kept as
   history in note). Push pr/indi-control after (PR #3). Unverified: MC_INDI_THR_HOV 0.5 left unset.
2. Docs page/v2 facts (G5.8): 5.26-5.27 s last-hb -> flag, 1 Hz status; key 2 needs `--variant rc`; arm blocked
   unless failsafe params are set after the GCS link is up (driver does it).
3. P6.G5.11: yaw PASS 3/3 both keys (TILT_SOURCE_KEY2.md). xy WAITS Q49: no re-fly/re-score/notes on xy until answered.
4. P6.G5.10 SKIPPED S311 (covered by G3 C3): when the P6 G3 leaves run, check option B keeps a saturation corner.
4a. P6.G4.PROFILES/CHATTER: no P6 log reusable (results/p6_g4_reuse_s313/README.md): fly hover 60 s + lemniscate
   cruise x 3 profiles x 3 seeds (18 INDI) + matching PID guard runs (one sim batch at a time).
   Confirm quiet/harsh flags in design/noise_profiles.md first; pre-test 1-2 flights.
4b. P6.G2.RATE: tooling 9ceb3b93ec (torque_multisine in bench/disturbance.py, key-1 bench/g2_rate_cell.py, self-test
   11/11; results/p6_g2_rate_tool_s312/). Key 2 (G2_RATE_KEY2.md there): NOT READY, 1 BLOCKER 3 MAJOR. NEXT (one
   sonnet-high fix agent, ~$1.3): B1 normalise d by whole-body inertia (1.4e-3/1.5e-3/2.7e-3, not base_link), M1
   primary c = torque_measured (d enters after the actuators), M3 any read error -> INVALID; self-test gains a case
   with d after a motor lag and an inertia check. M2 band 1-40 Hz vs v1 1-60 is a test change: first try 1-60 with
   torque_measured per step (esc_status / actuator_motors at full rate with the B matrix); if impossible, owner
   question (blocking for G2.RATE). Then targeted key-2 re-check of B1/M1, pre-test 1 cell, then 3 axes x {800, 400}
   x 2 seeds + 267 Hz reported. Rate via --rate-hz / IMU_GYRO_RATEMAX; d in N m world frame -> body, d/(I G1).
   test_disturbance_multisine.py 6/8 (2 old failures: g2_accel_cell.lagint missing). G2.ATT follows G2.ACCEL xy.
5. Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
   NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
   Re-arm refused while INDI mode selected (select POSCTL first): fact for the docs page.
6. PR #2 (pr/indi-sim), #3 (pr/indi-control, tip 9d52af48d5) open: triage owner comments per TRIAGE.tsv when they come.
7. v2 notes: N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt ~42 deg stopping from 3 m/s. A-60
   only if v2 cites a v1 rate-based number.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4);
GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss failsafe in the mode, 200 ms stale hold only; calm-hover frozen
rpm not observable (Q41); G2 accel z NOT PASSED; link loss 5.27 s last heartbeat -> flag in both stacks (Q47).

## Tasks in flight
- S315 cause search done (CAUSE_S315.md, committed 8c50ba0205).
- S315 P6.G2.RATE scorer fix agent (B1, M1, M3, M2 try) -> results/p6_g2_rate_tool_s312/README.md "S315 fixes";
  then targeted key-2 re-check of B1/M1 only.
- Worktree /tmp/indi_pr_control (pr/indi-control) at e544a526e2, runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi (rebuilt S303, sha256 b4c90f94f5b9...); unit-test build
  /tmp/indi_pr_control_build_s293. G5.5 driver/batch: results/p6_g5_5_s311/ (drive.py, batch_g55.sh, score_g55.py path in README).
- Recorded, not fixed (pr/indi-control): kill-fix MINORs (Run() wiring untested, readiness while killed m5, docs m4);
  entry 1-cycle delay, reset() default 0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs;
  McIndiControl shell not unit tested, NuttX build not run (G7 later). hole_report residual MINOR end-edge.

## Notes
- Gate binary = 903eae63 (D-BINARY-GZFIX): do NOT rebuild build/px4_sitl_default from HEAD for old-gate re-scores.
- G5 trap: key2 rows script writes results/g5_events_s145/key2_rows.md (fixed path): `git checkout` it after use.
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM: VS Code indexed an in-repo worktree to 23 GB).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
