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
  zero diff, stacked branches pr/indi-sim -> pr/indi-control from `main` in worktrees outside the repo.
  F-1/F-6/F-7 amended there (stock modes are the fallback; activation in flight only).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- Open owner question Q49 (S311): G5.11 xy test defect, blocking for that row only; other leaves continue.

## Route check
RC103 (S309, design/route_check_309.md; file name avoids the S103 route_check_103.md): no owner blocker left. Cuts
adopted: G5.8 link seeds and G5.11 flown by one agent (shared entry driver); G5.2/G5.3M one serial re-fly, FAILED as
written if both stacks fail; G5.10/G5.5 closed FAILED as written on the first scored result if stock misses the
limit too; G2.RATE/ATT: check whether existing cells can be scored before flying. Deferred: G2 accel z cause search,
rc 3 m/s case, G3 last. G2.STEP_RP/YAW: harness/scorer to confirm. RC101 cuts stand.
S310 (supervisor: 5 sessions without a DONE leaf): RC103 is one session old, no new agent. Blocker of the next
leaves P6.G5.2/G5.3M was a key-2 defect (g51_g52_key2.py z settle band plain 2 %, GATES Q10 B says max(2 % d, 0.10 m));
fixed and re-scored S310, then the leaves are declared. No further cut: G5.8 link, G5.11 are the next leaves.

## Next actions (P6, option B per D-OWNER-Q40: wind 0-8 m/s, gust <= 12 m/s; leaves in PLAN.tsv)
1. (P6.G5.2, P6.G5.3M DONE S310: PASS 3/3 both keys, results/p6_g5_shaped_ff_s309/README.md.)
2. (P6.G5.8 DONE S310: rc 3/3, link 3/3 vs flag rise, Q48 A.) Docs page/v2: 5.26-5.27 s last-hb -> flag, 1 Hz status. Key 2 needs `--variant rc`. Arm blocked unless failsafe params are set after
   the GCS link is up (driver does it). Output results/p6_g5_8_s303/ (new subfolders linkN).
3. P6.G5.11: yaw PASS 3/3 both keys (tilt source keyed S311, TILT_SOURCE_KEY2.md). xy WAITS Q49 (blocking for the xy
   row only): cause found S311 (CAUSE_S311.md): 43003 param3 = 0 -> GNSS pulls the estimate back in ~1 s without a
   counted reset; INDI rebase correct. No re-fly/re-score/notes on xy until Q49 is answered.
4. (P6.G5.10 SKIPPED S311: invalid both stacks, covered by G3 C3 per the amendment row; when the P6 G3 leaves run,
   check option B keeps a saturation corner, else say so in the G3 write-up.) Next: G5.5, G5.7, G4.
4b. P6.G2.RATE: no reusable data (results/p6_g2_rate_att_reuse_s310/README.md). Needs (i) torque multisine profile in
   bench/disturbance.py (sim hook, two keys; L = -u/v with v = u + d at plant input), (ii) ULog rate-cell scorer key 1
   + key 2 from g2_accel_cell.py / g2_key2_outer_s164.py, c from indi_control_status, then pre-test 1 cell, then
   3 axes x {800, 400} x 2 seeds + 267 Hz reported. (iii) done S310 (RATE_PREREQ.md in that folder): status 100 Hz,
   band ~40 Hz vs crossover ~1.6 Hz; rate via --rate-hz / IMU_GYRO_RATEMAX, no firmware change; d in N m world frame
   -> rotate to body, d/(I G1) to normalised torque.
   P6.G2.ATT has no cell (amendment row 2): follows P6.G2.ACCEL xy (not flown).
5. Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
   NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
   Re-arm refused while INDI mode selected (select POSCTL first): fact for the docs page.
6. PR #2 (pr/indi-sim), #3 (pr/indi-control, tip 9d52af48d5) open: triage owner comments per TRIAGE.tsv when they come.
7. v2 notes: N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt ~42 deg stopping from 3 m/s. A-60
   only if v2 cites a v1 rate-based number.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4);
GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss failsafe in the mode, 200 ms stale hold only; calm-hover frozen
rpm not observable (Q41: entry, failsafe exit 1.4 s; outlook repeated-raw-value detector); G2 accel z NOT PASSED;
link loss: 5.27 s from last heartbeat sent to the flag in both stacks (stock, Q47).

## Tasks in flight
- S312 P6.G5.5: pre-test valid, INDI 2/2 PASS both keys (README.md). batch_g55.sh RUNNING detached (started 00:20,
  44 runs serial, ends ~02:30): results/p6_g5_5_s311/ (run folders, batch.log) stays dirty until it ends. Then commit
  run.json + scores.jsonl + SCORES.md, check INVALID lines, mark P6.G5.5 DONE/FAILED. Resume: see README.md
  (re-running batch_g55.sh skips runs with a run.json).
- S312 P6.G2.RATE tooling committed 9ceb3b93ec (torque_multisine in bench/disturbance.py, key-1 bench/g2_rate_cell.py,
  self-test 11/11; README results/p6_g2_rate_tool_s312/). Key 2 (G2_RATE_KEY2.md there): NOT READY, 1 BLOCKER 3 MAJOR.
  NEXT (one sonnet-high fix agent, ~$1.3): B1 normalise d by whole-body inertia (1.4e-3/1.5e-3/2.7e-3, not base_link),
  M1 primary c = torque_measured (d enters after the actuators), M3 catch any read error -> INVALID; self-test gains a
  case with d after a motor lag and an inertia check. M2 band 1-40 Hz vs v1 1-60 is a test-definition change: first try
  to keep 1-60 by computing torque_measured per step (esc_status / actuator_motors at full rate with the B matrix);
  only if impossible, owner question (blocking for G2.RATE). Then targeted key-2 re-check of B1/M1, then pre-test.
  test_disturbance_multisine.py 6/8 (2 old failures: g2_accel_cell.lagint missing), anomaly line if it matters.
- Worktree /tmp/indi_pr_control (pr/indi-control) at e544a526e2, runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi (rebuilt S303, sha256 b4c90f94f5b9...); unit-test build
  /tmp/indi_pr_control_build_s293.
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
