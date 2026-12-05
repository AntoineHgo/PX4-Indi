# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control (QUESTIONS.md directive 2026-12-02 late). P6 = retest.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- Open owner question Q49 (S311): G5.11 xy test defect, blocking for that row only; other leaves continue.

## Route check S319 (supervisor: 3 sessions without a verified leaf; S318 check below still holds)
Blocker of the next leaf (P6.G2.ACCEL re-score on the THR_HOV 0.137 binary): S318 flew seed 1 only, session cut.
S319: 3 seeds flown + scored (e0e9b4ac12): GM 16.5, PM 59-60, c->a 1.04, but INVALID 3/3 (coherence < 0.9
in the decade of the new 0.67 Hz crossover; xcheck breach seeds 1, 3). Investigation (INVESTIGATION.md, 194d77ca5c): scorer window
fc/10..10fc counts dropped lines below the 0.2 Hz excitation floor -> Q51 (blocking z only). S319 G4 pre-test agent
-> results/p6_g4_pretest_s319/README.md (2 flights). The s309 scan touched the floor on G5.2
(3/3), so G5.2 is re-flown in any Q50 option. Cut: no new hover-thrust work (outlook "read stock hover estimate" is
v2 text only); no xy G2.ACCEL work before z is scored. One sim batch at a time: z, then G4 pre-test, then G5.7.

## Route check (S318, design/route_check_318.md; acted on)
Cause of the stall: thrust floor fix (D-THRMIN-5IN) + freeze rule invalidated G2.ACCEL z / G5.2 evidence.
Next leaves, one session each: (a) P6.G5.7 (P6.S1 is DONE, so the old "needs P6.S1" deferral is void);
(b) s309 floor scan, no flight (S318 running: results/p6_g5_shaped_ff_s309/THRFLOOR_SCAN.md); clean -> G5.2/G5.3M stand;
(c) G4.PROFILES + CHATTER (1 seed per profile pre-test first). Then G2.RATE, G3 last.
Cut: A-68 capped at the one S318 investigation: set-up fault -> re-fly z once; else declare z on existing evidence.
Deferred: G2.ATT, G2.STEP_*. Parked: G5.11 xy (Q49).

## Next actions (P6, option B per D-OWNER-Q40: wind 0-8 m/s, gust <= 12 m/s; leaves in PLAN.tsv)
1. Thrust floor fix 239324bec3 (D-THRMIN-5IN, pushed to PR #3; binary rebuilt sha256 17c0d962...): P6.G5.5 DONE S316.
   Next: re-fly G2.ACCEL z (FAILED row, invalidated) and G5.2 with the new binary, same scripts. Unverified: 12
   lemniscate logs (G5.5 o1/o3/o4 among them) not scanned; MC_INDI_THR_MIN 0.05 not read back from a log. (b) S316 scan (results/p6_thrfloor_scan_s316.md, haiku wrapper, not
   keyed): floor hit in G2.ACCEL (p6_g2_accel_s297 seeds 1-2, amp_s299, pretest_s296) and G5.2 (p6_g5_2_s299 s1-s3); per
   freeze rule those rows are invalidated by 239324bec3 and re-flown (G2.ACCEL z NOT PASSED may change). 12 lemniscate
   logs not scanned (script ZeroDivision on zero z amplitude). Unverified: MC_INDI_THR_HOV 0.5 left unset.
2. Docs page/v2 facts (G5.8): 5.26-5.27 s last-hb -> flag, 1 Hz status; key 2 needs `--variant rc`; arm blocked
   unless failsafe params are set after the GCS link is up (driver does it).
3. P6.G5.11: yaw PASS 3/3 both keys (TILT_SOURCE_KEY2.md). xy WAITS Q49: no re-fly/re-score/notes on xy until answered.
4. P6.G5.10 SKIPPED S311 (covered by G3 C3): when the P6 G3 leaves run, check option B keeps a saturation corner.
4a. P6.G4.PROFILES/CHATTER: pre-test DONE S319 (0ce212c3c3, results/p6_g4_pretest_s319/README.md, driver drive.py
   sets PX4_PARAM_SIM_GZ_* noise env; cruise = o1 lemniscate 4 laps): R20/R4/C20/clip pass by 1-3 orders. Before the
   18-run batch: (i) chatter scorer needs an INDI-window arg + 3 s entry-edge skip (amended row): copy/extend
   g4_chatter_skip_key1/2 with self-test, second key before gate use (sonnet high); (ii) 33 Hz line in harsh cruise =
   driver MAVLink setpoint rate? check on the log (setpoint update rate vs line), then use the PID guard pair (same
   stream, stock position mode) as the rule says, no stream change to hide it; (iii) R20 far below S64 floor: one line why.
4b. P6.G2.RATE: tooling 9ceb3b93ec + fixes 92ef47f2b4 (S315: B1 whole-body inertia from the sdf, M1 u = torque_measured
   from 800 Hz rpm x B, band 1-60 Hz kept (no owner question), M3 INVALID on any read error; self-test 17/17; README
   "S315 fixes" in results/p6_g2_rate_tool_s312/). Key-2 re-check B1/M1 CLOSED, READY (G2_RATE_KEY2_RECHECK.md).
   If READY: pre-test 1 cell (check G1 x I_total vs the real N m per unit torque, injector rotation/timing in gz),
   then 3 axes x {800, 400} x 2 seeds + 267 Hz reported. Rate via --rate-hz / IMU_GYRO_RATEMAX. disturbance.py sha
   now d57d072e (re-pin if a chain starts). Open MINOR m1: model-variant runs not refused.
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
- S317 G2.ACCEL z re-fly done (a5dc516672, results/p6_g2_accel_z_s317): 3/3 INVALID, no crossover, c->a peak ~4.6
  (A-68). S318 CAUSE.md: real 8.6 Hz INDI z oscillation, hypothesis MC_INDI_THR_HOV 0.5 (default, never set
  for the sim airframe) vs true hover 0.137. Probe CONFIRMED (results/p6_thrhov_probe_s318: rms 0.001, c->a 1.04,
  PM 62). Fix 3f7ff4996f on pr/indi-control (4040 sets MC_INDI_THR_HOV 0.137, D-THRHOV-5IN, pushed). Q50 asks the
  re-fly scope (all P6 INDI rows flew with z gain x3.6). S318 agent: rebuild + G2.ACCEL z 3 seeds on the new binary
  -> results/p6_g2_accel_z_s318/README.md. G5.2 re-fly waits for Q50. Binary path for the sha check: .../px4_sitl_indi/bin/px4.
  G5.2: current evidence is p6_g5_shaped_ff_s309, which the S316 scan did not cover (it flagged the superseded
  s299): scan s309 before re-flying G5.2.
- S315 cause search done (CAUSE_S315.md, committed 8c50ba0205).
- S315 G2.RATE key-2 re-check: B1, M1 CLOSED, READY (G2_RATE_KEY2_RECHECK.md); minor: ESC rpm latency kept in u
  (pessimistic margins). Next: pre-test 1 cell, after the G5.5 re-fly (one sim batch at a time).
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
