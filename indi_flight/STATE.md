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

## Next actions (open work only; leaves in PLAN.tsv)
1. P6.G4.CHATTER cruise: after Q52 only (no re-score or notes before).
2. P6.G5.7: flown S327 (results/p6_g5_7_s327/SCORES.md, scenario mode_switch10_indi 821997fdce, binary sha in README):
   10/10 edges, thrust worst 0.27 %, but both keys INVALID (sequence list lacks nav_state 23; entries from H/A/S at
   0 m/s vs the >= 1.5 m/s rule) and P->I entries at 1.6-2.2 m/s give 26-34 deg attitude (limit 5; other edges
   <= 4.3). N1 passed its 5 deg tilt jump with ~42 deg braking peak: first check (one agent, sonnet medium) whether the
   G5.7 attitude metric is a jump or the braking peak (compare windows with N1 scorer), and fly the PID reference
   P->Hold at the same speed (owner rule) before any cause search. Exit edges thrust NOT COMPUTED (NaN), cause open.
   If the row is a test-definition misfit for a hold-at-entry mode, that is an owner question (blocks the row).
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

## Route check S328 (design/route_check_328.md; acted on)
Stall cause: scorers/validity rules fixed before real INDI flights (Q49-Q52 and G5.7 are misfits). Only P6.G2.RATE can
reach DONE without an owner answer. Cut: next session launches G2.RATE (pre-test 1 cell, then the batch) as its first
turn; G5.7 = metric check (S328) + PID P->Hold reference flight, then Q53 if the 5 deg limit misfits a hold-at-entry
mode. Dropped: exit-edge NaN thrust cause search; any G4/G2.ACCEL re-score until Q51/Q52 answers. No WAIT_OWNER.
P6.G4.CHATTER: hover 9/9 PASS, cruise waits Q52 (results/p6_g4_s320/CHATTER_SCORES.md; key2 33.3 Hz exclusion unchecked).

S330-S332 route-check requests (no DONE leaf): S328 check stands; Q49-Q53 block every other leaf. Only P6.G2.RATE
runs until answers. A batch's first cell is checked for injector output, not only exit code.

## Tasks in flight
- S329 G2.RATE pre-test done (results/p6_g2_rate_s329/README.md, 50c1e57d73): VALID, GO, but roll 800 s1 PM 43.4 deg
  (<45 FAIL), GM 9.5 dB, DM 19.6 ms; c=command x-check PM 27.6. G1 x I_total = plant 1.000 (roll, constants only).
  Hole report crashes (OverflowError uint8, bench/ untouched).
- S332 G2.RATE batch re-fly done 15/15, key 1 scored (results/p6_g2_rate_s330/SCORES_KEY1.md): roll/pitch PM
  43.3-44.8 deg on ALL 10 cells (800/400/267, both seeds; limit 45), GM >= 7.76 dB, DM >= 19.5 ms PASS. Yaw 4/5 INVALID
  (coherence), yaw_800_s2 passes at ~1.2 Hz crossover (doubtful). holes.pass False on roll_400_s1, yaw_400_s2.
  NEXT (owner rule, before any cause search): one haiku agent flies the PID reference of roll_800_s1 and pitch_800_s1
  (same batch.sh, PID stack) and scores them with key 1; yaw INVALID = set-up (excitation too weak for coherence):
  re-fly yaw at higher amplitude after the PID cell. If PID PM is also near/below 45: owner question (blocks row). KEY 2 GAP (S332, results/p6_g2_rate_s330/KEY2_GAP.md): no
  independent key 2 exists (S312/S315 "key 2" = code reviews; key 1 calls K.margins/PK.analyse, so margins share code).
  Next: one sonnet-high agent writes bench/g2_rate_key2_cli.py (own FRF on 1-60 Hz np=3 + own GM/PM/DM, self-test,
  no edit of existing bench files), then a haiku agent runs it on the 15 cells. Leaf not DONE before key 2 agrees.
  If PM < 45 repeats: PID reference cell first, then the decision.
- S328: G5.7 attitude metric is truth minus a stale vehicle_attitude_setpoint (module publishes none) -> Q53 asked;
  P6.G5.7 blocked on Q53 (no re-score, PID reference or notes before the answer). Open questions now Q49-Q53.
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
