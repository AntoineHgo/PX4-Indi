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
RC102 (S308, design/route_check_102.md, short form on RC101): G5.11 is NOT blocked: the reset is MAVLink
620 (yaw +5 deg, T0+3 s) and 43003 (xy 1 m, T0+12 s) from bench/g5_events.py:96-107 via run_scenario.py:380; the
worktree handles both (results/p6_g5_11_s308/INJECTOR_CHECK.md). A session only picks a leaf that can reach
DONE/FAILED without an owner answer.
RC101 (S307, design/route_check_101.md). Nothing verified since S302: G5.8 rc row is held by Q47, G2 accel
search serves an already FAILED leaf. Cuts adopted: (1) G2 accel z cause search DEFERRED until free rows are scored
(leaf stays FAILED on the S304 evidence); (2) rc 3 m/s case not flown unless a moving INDI setpoint stream already
exists (note it); (3) no re-fly of G5.2/G5.3M/link row. Next leaf: P6.G5.11 (no open question), then G5.10, G5.5,
G2.RATE/ATT, G4. G5.8 not split (owner rule). RC99 (b), (f) stand.

## Next actions (P6, option B per D-OWNER-Q40: wind 0-8 m/s, gust <= 12 m/s; leaves in PLAN.tsv)
Q41-Q45 answered and recorded S302 (DECISIONS D-OWNER-Q41..Q45, GATES "Owner amendment Q41-Q45"); N2 DONE,
G2.ACCEL FAILED (z as written).
1. P6.G5.2 + P6.G5.3M WAIT on Q46 (shaped re-fly: z passes, xy os and G5.3M speed fail BOTH stacks, INDI <= PID;
   results/p6_g5_shaped_s302). Do not re-fly or re-score them until answered. Fly serially only (A-66).
2. P6.G5.9K/9R DONE. Optional info run (kill released after ~0.5 s) not flown.
3. G2 accel z route B (D-OWNER-Q42; ACCEL_INV DONE S304, results/p6_g2_accel_inv_s304: peak REAL, d = 0 |a/c|
   5.5-7.6 at 8 Hz, 9.0 at 8.5 Hz, truth = measured; near limit cycle at 8.5 Hz, amplitude dependent; contradicts the
   s299 GM 14.5 dB). Next: one-session cause search (sonnet high): substitute truth for the specific-force input, then
   motor-lag/ACT_TC mismatch, on the same drive.py 8 Hz step; firmware only if a probe removes the peak (freeze rule).
   Bound to one session, then re-open the outer-loop decision it depends on.
4. P6.G5.8 (results/p6_g5_8_s303): link row WAITS on Q47 (1 Hz-logged telemetry_status reference; PID identical,
   PID_REF_S304.md); no re-fly/re-score of link until answered. rc row: key 2 done (KEY2_S304.md, agrees on rc1 PASS).
   rc row hover 3 seeds PASS on both keys (S306, README "rc row seeds 2-3": exit +0.010 s, excursion <= 0.04 m).
   Next: rc 3 m/s case (GATES row says 3 m/s; AMEND text silent: fly it if a moving INDI setpoint stream exists,
   else note it). Fly serially. Key 2 needs `--variant rc`. Leaf P6.G5.8 stays TODO until the link row (Q47).
   Arm blocked unless failsafe params are set after the GCS link is up (driver does it).
5. NEXT (RC102): P6.G5.11 EKF reset while in the INDI mode (hold): one sonnet medium agent; send 620/43003 as
   g5_events.py does, but after INDI mode entry in hover (reuse the G5.8 driver's entry steps); pre-test 1 flight,
   then 3 seeds serial on bench/run_wt_control.sh, score bench/g511_check.py (v1 ref results/g511_fix_s161, key 2
   results/g511_fix_s161/key2_g511.py); PID ref same seeds. Output results/p6_g5_11_s308/. Unverified: 620 path in
   mavlink_receiver at e544a526e2 (check on the pre-test log: reset counter moves). Then G5.10 (g510_check.py),
   G5.5, G5.7, G2.RATE/ATT, G4. Item 3 deferred (RC101).
   Fact for docs: re-arm refused while INDI mode selected (select POSCTL first).
2. v2 notes: N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt ~42 deg stopping from 3 m/s; N4 DONE
   S297 (A-64 closed, hole_report armed-only window).
3. P6 harness facts for every brief: DO_SET_MODE makes no action_request (N2 needs --t-req and a refused-entry driver
   via action_request or component 190); N3 needs a trajectory_setpoint stream that then stops (truth >= 50 Hz, else
   INVALID); first status 0.16 s after the entry edge (bound: N3 INVALID only > 2.2 s); NOT-COMPUTED / INVALID rows
   investigated, never dropped; G3 wind direction drawn (PID corner probe was +x only, results/g3_wind_corner_pid_s293).
4. PR #2 (pr/indi-sim), #3 (pr/indi-control, tip 9d52af48d5) open: triage owner comments per TRIAGE.tsv when they come.
5. A-60 only if v2 cites a v1 rate-based number.
Carry-over limits for the docs page: tiltrotor/heli, reversed motors, backup cadence (COMMIT1_KEY2 MINORs 2-4);
GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss failsafe in the mode, 200 ms stale hold only; calm-hover frozen
rpm not observable (Q41: entry, failsafe exit 1.4 s; outlook repeated-raw-value detector); G2 accel z NOT PASSED.

## Tasks in flight
- None. Worktree /tmp/indi_pr_control at e544a526e2, SITL binary rebuilt S303 from it (sha256 b4c90f94f5b9...). Kill-fix MINORs open: Run() wiring untested (flight check), readiness while killed (m5), docs (m4).
- Worktree /tmp/indi_pr_control (pr/indi-control), runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi at e544a526e2; unit-test build /tmp/indi_pr_control_build_s293.
- Recorded, not fixed (pr/indi-control): entry 1-cycle delay, reset() default 0, shell wiring untested, 0.5 boundary;
  SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs; McIndiControl shell not unit tested, NuttX build not run
  (G7 later). hole_report residual MINOR end-edge; n1n4 mid-window truth gap unchecked.

## Notes
- Gate binary = 903eae63 (D-BINARY-GZFIX): do NOT rebuild build/px4_sitl_default from HEAD for old-gate re-scores.
- G5 trap: key2 rows script writes results/g5_events_s145/key2_rows.md (fixed path): `git checkout` it after use.
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- v1 runner traps: margins_of hangs if ts_true=0.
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
