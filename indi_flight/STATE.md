# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- Open owner questions, each blocking only its rows: Q49 (G5.11 xy), Q50 (re-fly scope of the P6 INDI rows flown with
  MC_INDI_THR_HOV 0.5), Q51 (G2.ACCEL z validity window), Q52 (G4 cruise chatter 33.3 Hz). Unblocked leaves: G5.7,
  G2.RATE.

## Route check S320 (design/route_check_320.md; acted on)
Root of the stall: 4040 never set MC_INDI_THR_HOV (Q50/Q51 follow). Soonest DONE leaf: P6.G4.PROFILES.
Cut: G4 split, PROFILES batch flies now (S320, no chatter scorer needed); prerequisite (iii) R20 note is report text,
not a batch input; 33 Hz check runs beside the batch. Kept from S318/S319: no new hover-thrust work; no xy G2.ACCEL
before z is scored; G2.ATT, G2.STEP_* deferred; one sim batch at a time: G4, then G5.7, then G2.RATE; G3 last.

## Next actions (open work only; leaves in PLAN.tsv)
1. P6.G4.PROFILES/CHATTER (next leaf). Pre-test DONE (results/p6_g4_pretest_s319/README.md, driver drive.py sets
   PX4_PARAM_SIM_GZ_* noise env; cruise = o1 lemniscate 4 laps): R20/R4/C20/clip pass by 1-3 orders. Before the 18-run
   batch: (i) chatter scorer needs an INDI-window arg + 3 s entry-edge skip: extend g4_chatter_skip_key1/2 with
   self-test, second key before gate use (sonnet high); (ii) DONE S322: 33 Hz line is in the PID guard too (PID 2.8e-4
   vs INDI 4.3e-4 at 33.3 Hz; LINE33_PID_S322.md): driver-stream fact, not INDI work (owner note pt 1); report both
   values, the chatter scorer must not count it as INDI chatter. Time base: README times = .ulg time - 13.65 s.
2. P6.G5.7: fly fresh on the fixed binary (MC_INDI_THR_HOV 0.137); P6.S1 is DONE, the old deferral is void.
3. P6.G2.RATE: tooling READY (results/p6_g2_rate_tool_s312/, G2_RATE_KEY2_RECHECK.md). Pre-test 1 cell (G1 x I_total vs
   real N m per unit torque, injector rotation/timing in gz), then 3 axes x {800, 400} x 2 seeds + 267 Hz reported. Rate
   via --rate-hz / IMU_GYRO_RATEMAX. disturbance.py sha d57d072e (re-pin if a chain starts). MINOR m1: model-variant
   runs not refused. test_disturbance_multisine.py 6/8 (2 old failures: g2_accel_cell.lagint missing).
4. After Q50: G5.2 re-fly (s309 touched the thrust floor 3/3: re-flown in any option) plus the rows the answer names.
   Unverified: 12 lemniscate logs (G5.5 o1/o3/o4) not floor-scanned (script ZeroDivision on zero z amplitude).
5. After Q51: G2.ACCEL z per answer (A: scorer change, second key, self-test, re-score the 4 logs, no flight).
6. P6.G5.11: yaw PASS 3/3 both keys; xy waits Q49 (no re-fly, re-score or notes on xy).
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

## Route check S324 (design/route_check_324.md): stall = brief too big for a $1.24 session, not design.
Cut: P6.G4.CHATTER item (i) split in 3 one-agent sessions, each agent (sonnet medium; (c) haiku low) launched right
after the startup reads, no other turn first: (a) key1 `--indi-window` + 3 s entry skip + self-test; (b) key2 same,
written without reading (a); (c) score the 18 S320 logs both keys + PID guard 33.3 Hz, SCORES, mark leaf. Next: (a).

S325 (supervisor asked route check, 3 sessions no DONE leaf): route check 324 is one session old and its cut is
being executed ((a) done S324); a new check would repeat the stall cause (session size). Acted on it: (b) launched.
S326 (supervisor asked again, 4 sessions): same answer, cut 324 step (b) done S325; blocker of the next leaf is only
step (c), launched as first act (haiku low) -> results/p6_g4_s320/CHATTER_SCORES.md. No other work started. Q49-Q51
still unanswered (no change).

## Tasks in flight
- S326 task (c) DONE: results/p6_g4_s320/CHATTER_SCORES.md, keys agree 18/18: hover 9/9 PASS, cruise 0/9 strict (33.3 Hz
  line, INDI 6.9-8.1e-4 vs PID 5.0e-4). Q52 asked (blocks cruise chatter rows only; leaf stays TODO). Unverified: key2
  per-window freq for a 33.3 Hz exclusion. Next session: P6.G5.7 fresh fly (one agent, first turn).
- S325 task (b) DONE 6f3d794a40: key2 `--indi-window START,END` (log time) `--entry-skip-s`, self-test 18/0, break
  ok (results/p6_g4_s320/CHATTER_KEY2_EXT.md); same flag format as key1 (checked). Next: (c) haiku low, first
  launch turn: derive the INDI window per log from vehicle_status, run both keys on the 18 S320 logs + PID guard
  33.3 Hz, write SCORES, mark P6.G4.CHATTER. Unverified: neither key run yet on a real .ulg.
- S324 cut task (a) DONE: key1 `--indi-window`/`--entry-skip-s`, self-test ok + break check
  (results/p6_g4_s320/CHATTER_KEY1_EXT.md; run with indi_interval/.venv/bin/python, system python3 lacks scipy).
  Unverified: CLI on a real .ulg (no pyulog in that venv): (c) runs it first. Next: (b) key2, same brief, no key1 read. S321: P6.G4.PROFILES DONE, PASS 18/18 (results/p6_g4_s320/SCORES.md). README scorer line: `--json` takes a
  path (`--json <file>`), not a redirect. Next leaf: P6.G4.CHATTER (next action 1 items (i), (ii)).
- S320: 33 Hz line agent -> results/p6_g4_pretest_s319/LINE33_S320.md (+ bench/setpoint_line_check.py if written).
- Worktree /tmp/indi_pr_control (pr/indi-control), runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 (rebuilt S318 with MC_INDI_THR_HOV 0.137; check sha in the run.json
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
