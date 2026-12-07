# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- FROZEN S385: D-FREEZE-0986b4b7 (supersedes K85). Firmware changes only per freeze discipline.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- No open question. P6.REFLY2 done and scored; new freeze declared; next B150/PID60.
  Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Cuts in force (route checks S341, 369, 376; S377 cut below)
No v2 drafting until P6 leaves are closed; one leaf per session, order RATE, ACCEL, STEP, then FREEZE. Settle scoring
ambiguities by S337 precedent (rule C) in the same session. No 017 probe, no wrapper MINORs, every row re-flown as gated.
S378 (route-check request, 4 sessions without a leaf): route_check_376 stands; its blocker (RATE hole class) closed
by one agent, P6.REFLY2.RATE DONE (verified). Cut: next is ACCEL+STEP in ONE batch (follow-up list, bin 0986b4b7),
no further hole/table verification agents, no route check before that batch is scored.
S388 (route_check_388): FAILED P6 rows are final verdicts, no more work on them; PID60 may fly alongside B150; B150
scored by g3_checks + rule A, no per-run review; no route check before B150 is scored. Not acted on: v2 skeleton
during B150 (cut S341: no v2 drafting until P6 closes). Chatter-item check folded into B150 scoring (pre-test passed).
S390 (supervisor request, 4 sessions without a leaf): route_check_388 stands; next leaf P6.G3.B150 is blocked by CPU
time only (run 45/149). No cut; no new route-check agent until B150 is scored (spend goes to PID60 launch only).
S391 (route_check_391): same; B150 run 47/149, PID60 run 1/59, PRs no comments. No cut. Sessions until both end:
check status, commit progress, end (no agents).
S392 (supervisor request, 6 sessions without a leaf): route_check_391 stands; blocker = CPU time only (B150 run 49/149,
PID60 run 2/59, both containers up 01:13Z). No cut. Supervisor "g3_campaign_f10 finished" line is the stale v1 chain.
S393 (supervisor request, 7 sessions): route_check_391 stands; blocker = CPU time only (B150 run 49/149, PID60 run
3/59, both up 01:14Z, ~2.6 min/run -> B150 ~4.3 h, PID60 ~2.5 h left). No cut, no agents until B150 ends.

## Next actions (open work only; leaves in PLAN.tsv)
R. P6.REFLY2 (bin 0986b4b7). G4 DONE (D-OWNER-G4CHATTER); G5A FAILED (G5.2); G5B FAILED (G5.11 xy, N4); G5.8 link
   PASS 3/3 on Q48 ref (S379). Template per leaf:
   results/p6_refly_frozen_s337/ SCORES files.
   b. RATE DONE S378 (HOLE_CLASS_CHECK_S378.md). v2 evidence limit: indi_control_status gaps 271-804 ms in 5 cells
      (fault bits unobserved there; torque from rpm, not the status topic). hole_report.py counts 2 extra topics in
      "controller" (not GATES); fix only with the next hole_report change.
   c. ACCEL FAILED, STEP FAILED, FREEZE DONE (D-FREEZE-0986b4b7), N1 DONE: see JOURNAL S381-S385.
      RUNNING: P6.G3.B150 runs 3-149 on bin 0986b4b7 (g3p6_run.py, wind 0-8 / gust 12). Read
      results/p6_g3_b150/README.md first (launch, resume line 40, status.txt). ~2.6 min/run, container
      px4-indi-g3b150_*; status.txt dirty = running chain output (commit its progress each session).
      Unverified from S387: is the sustained command chatter the G4 harness artefact, and which g3_checks item is it.
      NEXT: when finished, commit run metrics, score items 1-5 (sonnet/medium, g3_checks + rule A), then PID60.
      PID60 (S390): recipe results/p6_g3_pid60/README.md (g3p6_run.py --stack pid, draws 0-59 of b150_samples,
      container px4-indi-g3pid60_*, status results/p6_g3_pid60/status.txt). Pre-test run 0 rc 0, g3_checks ran
      (item 4 tracking FAIL on PID, reference only). RUNNING S390: runs 1-59 (log build/g3p6/pid60_loop_r1.log);
      status.txt line 2 "DONE" is run 0's loop end, not the batch's. Both status files dirty = running output.
      NEXT: when both finish, commit metrics, score B150 items 1-5 and PID60 alongside (sonnet/medium).
   Progress: tail results/p6_refly2/status.txt; console build/p6_refly2/chain_console.log; resume = rerun chain.sh.
   Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps.
0b. G3 (PRE DONE S345): B150/PID60 after the new freeze. Wrapper fix keyed AGREES (S346); 016/017 item 2 counted INDI
   failures (D-AUTO-C-G3ITEM2, OSC016_017_CAUSE.md); 018 fails both -> rule A at verdict. Wrapper MINORs: fix only with
   the next wrapper change. B150 draws: new GNSS nominal. v2 limit (S343): STEP_RP FAILED 6/6, accel never settles,
   steady gap 9-10 % under drag, results/p6_g2_step_rp_s343.
0c. Report limit (v2): accel xy PM 30.5-33.9 deg (z ~60), crossover 0.4 Hz; G2.ATT and G2.ACCEL FAILED (S342).
5. P6.G5.11 FAILED S342 (D-Q49-FALLBACK-B); v2 limit: INDI holds the reset frame.
6. G3 PRE/B150/PID60 (g3_run.py, g3_chain.sh: check option B wind first).
8. PR #2, #3 open: triage owner comments per TRIAGE.tsv when they come.
9. Docs page / v2 facts: G5.8 last heartbeat -> flag 5.26-5.27 s in both stacks, 1 Hz status; key 2 needs
   `--variant rc`; arm blocked unless failsafe params are set after the GCS link is up (driver does it); re-arm refused
   while INDI mode selected (select POSCTL first); N1 moving entry thrust step 7.9-9.1 % of the 10 % limit, peak tilt
   ~42 deg stopping from 3 m/s; outlook: read the stock hover thrust estimate instead of MC_INDI_THR_HOV. Limits:
   tiltrotor/heli, reversed motors, backup cadence; GLOBAL_INT setpoints OFFBOARD-only; no offboard-loss failsafe in
   the mode, 200 ms stale hold only; calm-hover frozen rpm not observable (Q41).
Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).

## Tasks in flight
- A-71 (PROBE007): item 5 INDI-only, bounded until B150.
- 017 probe INDI half DEFERRED (results/p6_g3_017_probe_s350/README.md).
- Worktree /tmp/indi_pr_control (pr/indi-control), runner bench/run_wt_control.sh, SITL binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 (check sha in the run.json before reuse).
- Recorded, not fixed (pr/indi-control): SEED_KEY2 MINORs 2-3; kill-fix MINORs; entry 1-cycle delay, reset() default
  0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs; McIndiControl shell not unit tested,
  NuttX build not run (G7 later). hole_report residual MINOR end-edge. G3 PRE MINORs: results/p6_g3_pre/README.md.

## Notes
- chatter_cruise_s176.py without RAW= overwrites tracked results/g4_gate_s169/chatter_cruise_s176_raw.txt.
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).
- Guard blocks long `git commit -m`: use `-F <file>`. Guard denies a segment naming indi_project with rm/tee/git
  apply; run each run.sh call alone, redirect only into indi_flight/. Guard blocks shell reads that touch
  supervisor files (USAGE_TARGETS) in a compound command.
- Worktrees and big builds go OUTSIDE the repo (S196 OOM).
- Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
