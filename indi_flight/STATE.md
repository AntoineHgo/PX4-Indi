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

## Cuts in force (route check S341, history in JOURNAL S348)
No v2 drafting until P6 leaves are closed; one task per session on the gate leaves.

## Next actions (open work only; leaves in PLAN.tsv)
R. Route check 369 (design/route_check_369.md). P6.REFLY2.G4 FAILED S369 (profiles PASS, chatter cruise as S337,
   D-AUTO-C-G4AGREE). Cut: only scoring of flown cells, one leaf per session, order G5A, G5B, RATE, ACCEL, STEP;
   settle scoring ambiguities by S337 precedent (rule C) in the same session. Kept cuts: no 017 probe, no wrapper
   MINORs, no v2 before REFLY2.FREEZE, every row re-flown as gated (owner item 4). Chain FINISHED 13:33 S370
   (last cell n5_en1_s3, g7_all mismatches 0); status.txt committed. Template for each leaf: results/p6_refly_frozen_s337/ SCORES files.
   a. G5A, G5B closed (FAILED leaves, SCORES_G5A/G5B.md). G5B: G5.8 link 1/3 as s337 and keys disagree on
      linkq2/3 (judge by rule C per D-AUTO-C-G4AGREE when the G5 verdict is written); G5.11 xy FAIL as s337.
      Next leaf: RATE (item b).
   b. RATE (SCORES_RATE.md 15/15 PASS both keys, worst PM 46.24) not closed: in-window holes > 10 ms (max 26 ms
      roll_267 s1) need the GATES leave-out check (rule B script, keyed); 6 whole-log hole FAILs: S337 precedent
      (README l.99-130, S341) read S375 = whole-log 10 ms single-hole FAIL is not a re-fly trigger; re-fly only if a
      class fraction > 0.1 %; hole outside window -> VALID; inside -> leave-out check. S375 haiku table (UNVERIFIED,
      RATE_HOLES_S375.md): RE-FLY 5 (controller fraction > 0.1 % from indi_control_status gaps: check that topic
      is in the controller class per GATES G1 before re-flying), LEAVE-OUT 4, VALID 6; gt sim-info ~13 % missing
      on 800 Hz cells (no class bound, check).
      S376 route check (design/route_check_376.md) CUT: no agent verification of the table. GATES l.88-94 read
      S376: controller holes = gaps in vehicle_angular_velocity / actuator_motors only (indi_control_status is NOT a
      class), sim holes = sensor_gyro / sim_ground_truth; > 0.1 % per run -> re-fly. So the 5 RE-FLY rows rest on
      the wrong topic. Next (one haiku/low run): hole_report.py counts per class on the 15 cells (incl. whether the
      13 % sim_ground_truth gap is a logger-rate artefact vs a real sim hole: if real, every 800 Hz cell re-flies);
      re-fly the cells over 0.1 % in the same batch as the ACCEL xy + STEP_RP/YAW cells (item c); leave-out
      check on in-window holes; close RATE. No more route checks or STATE trims until RATE closes.
      S376 haiku recount (HOLES_BY_CLASS_S376.md, UNVERIFIED): GATES-named topics all <= 0.053 % (sim max 0.045 %),
      so no cell is over 0.1 % as GATES is written; hole_report.py's "controller" total (> 0.1 % in pitch_267/400 s1,
      roll_400 s2, yaw_267 s1, yaw_400 s2; 270-800 ms holes on unnamed topics) counts more topics than GATES l.91.
      Next: sonnet/medium reads hole_report.py's class topic list vs GATES l.88-94 -> rule B (i) fix + key 2 if
      broader, else find the topic; then leave-out check (pitch_800 s2 single hole on vehicle_local_position_setpoint).
   c. GAP: chain.sh lacks G2.STEP_RP/YAW and G2.ACCEL xy cells: follow-up fly list after the chain (bin 0986b4b7).
   Progress: tail results/p6_refly2/status.txt; console build/p6_refly2/chain_console.log; resume = rerun chain.sh.
   Scores per leaf into results/p6_refly2/SCORES_*.md. Unit-test build /tmp/indi_pr_control_build_s293,
   PYTHONPATH=/tmp/indi_pr_pydeps.
0c. P6.REFLY2 after both fixes: g7_defaults_diff on the first log, re-fly all P6 INDI rows, new freeze, then B150.
0b. G3 (PRE DONE S345): B150/PID60 after the new freeze. Wrapper fix keyed AGREES (S346);
   016/017 item 2 counted INDI failures (D-AUTO-C-G3ITEM2, OSC016_017_CAUSE.md); 018 fails both -> rule A at verdict.
   Wrapper MINORs (z_rest twice, stale comment): fix only with the next wrapper change. B150 draws: new GNSS nominal. v2 limit (S343): STEP_RP FAILED 6/6,
   accel never settles, steady gap 9-10 % under drag (ramp disturbance vs 0.4 Hz accel loop), results/p6_g2_step_rp_s343.
0c. Report limit (v2): accel xy PM 30.5-33.9 deg (z ~60), crossover 0.4 Hz; G2.ATT and G2.ACCEL FAILED (S342). No cause
   search (verdict as written; freeze holds).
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
- A-71 (PROBE007): item 5 INDI-only, bounded until B150.
- 017 probe INDI half DEFERRED (results/p6_g3_017_probe_s350/README.md): set PX4_INDI_BUILD, check the bin sha.
- SEED_KEY2 MINORs 2-3 (dt=0 restart, test gaps) recorded, not fixed (pr/indi-control).
- G3 PRE: results/p6_g3_pre/README.md (runner `--stack pid`, early-exit timeline). Open MINORs: coherence drop window
  differs between keys (no effect); g2_accel_cell.py flat-2 (harmless on z); yaw per-line linearity unverified.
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

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
