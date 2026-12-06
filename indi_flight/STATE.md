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
R. (S360: PROBE007 done, see Tasks.) Route check 100 (S357, design/route_check_100.md): blocker of P6.FW.GAP.KEY2 = CODE2 module wiring not
   compile-checked. Cut: nothing new before KEY2; 017 probe and B150 stay deferred. Order: SITL build (haiku low,
   first action next session) -> KEY2 (sonnet high) -> PROBE007. CODE2 leaf marked DONE (01d061f94c) S357.
   SITL build OK S358 at 01d061f94c, binary sha 1be387ec (results/p6_fw_gap_code2/SITL_BUILD.md). KEY2 DONE S359:
   AGREES WITH MINORS (results/p6_fw_gap_code2/KEY2.md; astyle clean, 283 unit tests pass). MINORs recorded, not
   fixed: one stale motor holds all 4 gains (u_meas_valid AND), 0.6 s restore vs frz window, 0.5/0.3 s tau default
   mismatch, module wiring untested. pr/indi-control pushed S359 (PR #3). Next: PROBE007 (draw-007 tau_g probe).
00. CODE1 c9dbfd53f2 + CODE2 9b0755fc9f/01d061f94c on pr/indi-control (local, NOT pushed until KEY2); 189 gtest.
   Open: SITL build, `make format`, KEY2, then draw-007 probe tau_g {0.2,0.3,0.5,1.0}, nominal g_i ~1.
   Unit-test build: /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps.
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
- S360/S361 PROBE007 DONE: no LOC at GAIN_TC 0.2/0.3, g_0 0.701. Item 4 fails both stacks (INDI 0.64, PID 1.06 m);
  item 5 INDI-only (0.93 m at 0.2, 1.26 m at 0.3, PID 0.174, limit 0.3): A-71, bounded until B150.
  NEXT (first action): one firmware commit on pr/indi-control (/tmp/indi_pr_control at 01d061f94c): MC_INDI_GAIN_TC
  default 0.3 -> 0.2 in mc_indi_control_params.yaml and make the code-side default equal (KEY2 MINOR 0.5/0.3), per
  D-GAIN-TC-DEFAULT; sonnet medium, F-10, unit tests + SITL build (haiku low), sha recorded. Then P6.REFLY2.
- S350 017 probe: PID half done (results/p6_g3_017_probe_s350/README.md); INDI half flew the v1 build because
  PX4_INDI_BUILD was unset (BINARY_CHECK.md). DEFERRED until after P6.FW.GAP (route check 342). Re-fly then with
  run_wt_control.sh ... -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi; check the bin sha, not run.json.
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
- v1 only: gate binary 903eae63 (D-BINARY-GZFIX); key2 rows script writes results/g5_events_s145/key2_rows.md (fixed
  path, `git checkout` it after use).

## Open problems
- Deferred to stage 7 (RC98): MINORs frozen-b on saturated motor, lagging mean_u at reset, lower mean_u limit
  untested, DESCEND failsafe tests: justified in the G7 verdict.
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39.
