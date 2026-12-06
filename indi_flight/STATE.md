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
R. Route check S367 (supervisor: 2 sessions without a DONE leaf): no new agent, design/route_check_363.md is 4
   sessions old and still holds; the blocker is CPU (REFLY2 chain, pid 1336770, still flying G5.5 at S367) plus the
   RATE hole check. Cut S367: score each leaf as soon as its cells are flown (ACCEL, G4 now) instead of after the
   chain; no other work. GAP found S367: chain.sh has no G2.STEP_RP/YAW cells and no G2.ACCEL xy cells (only z x4);
   leaves STEP and ACCEL need a follow-up fly list after the chain (same bin 0986b4b7). G4 scoring S367 NOT done: haiku agent's host
   run was denied by permissions (first try with python -I lost pyulog; outputs deleted). Next: score the 18 G4
   cells via the Docker path of results/p6_g4*/README (checks.py window entry+3.3 to +63.3 s hover, +35.9 s cruise,
   S320) -> results/p6_refly2/SCORES_G4.md; brief: no -I, no host python on results. Cut in force: no 017 probe, no wrapper MINORs, no v2 before REFLY2.FREEZE.
   RATE (SCORES_RATE.md, 15/15 PASS both keys, worst PM 46.24 roll) NOT closed: holes > 10 ms in window (max 26 ms
   roll_267 s1; in-window scan was an unkeyed scratch script) need the GATES leave-out check (rule B script, keyed), and 6
   whole-log hole FAILs need the GATES re-fly rule (as S337: compare its README l.99-130 handling first); status.txt is committed as a snapshot while the chain runs; progress:
   tail results/p6_refly2/status.txt, console build/p6_refly2/chain_console.log; resume = rerun chain.sh (skips ok
   cells). Then score per leaf RATE/ACCEL/STEP/G4/G5A/G5B into results/p6_refly2/SCORES_*.md. Route-check cut "1 seed first" NOT adopted (owner item 4: every row re-flown as gated). KEY2 MINORs open (stale motor holds 4 gains, 0.6 s restore, wiring untested).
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
- A-71 (PROBE007, JOURNAL S360-S362): item 5 INDI-only, bounded until B150.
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
