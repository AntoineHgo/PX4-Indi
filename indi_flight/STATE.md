# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## v1 (history): verdicts in GATE_STATUS.tsv (G3, G6 NOT PASSED), v1 PDF report/pdf/indi_report.pdf (S269).

## Status
- Plan P4 done (PLAN.tsv, `python3 indi_flight/plan.py`): one module `mc_indi_control`, own mode, own allocator, stock
  zero diff, stacked PRs #2 pr/indi-sim, #3 pr/indi-control. P6 = retest, option B (D-OWNER-Q40: wind 0-8, gust <= 12).
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- v2 PDF waits for P6 (PLAN P7). G3 chain line from the supervisor is stale: ignore it.
- Open: Q55 (S336, STEP_RP definition under drag + freeze at K 8.5), blocking STEP_RP and the item 4b re-fly only. Q49-Q54 closed S334 (D-OWNER-Q49/Q50, D-AUTO-*; digest in QUESTIONS.md). Owner directive
  2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only; leaves in PLAN.tsv; order from design/route_check_334.md)
0. Owner evening directive (QUESTIONS.md): K 8.5 candidate on pr/indi-control 56a25bc633 (not pushed), binary sha
   356c9d3a. Q55 open (STEP_RP definition + confirm freeze at K 8.5). Re-fly chain results/p6_refly_frozen_s337
   (112 flights) flown PROVISIONALLY from S338 (D-REFLY-PROVISIONAL): counts as evidence only if Q55 confirms K 8.5;
   then declare D-FREEZE and score per its README. Another K: rebuild, change SHA_PREFIX, re-fly. Item 5: G4 chatter
   re-score + 50 Hz probe (INDI+PID same seed), after the freeze. Digest line per item.
1. P6.G2.RATE: roll/pitch/yaw scorers keyed (Ue break, coherence); leaf closes from the chain cells. hole_report.py
   numpy-2 uint8 crash fixed S338 (e7ab756da0, all axes; key 2 HOLE_FIX_KEY2.md). Hole windows: a single hole > 10 ms
   inside the analysis window needs the GATES "result unchanged without it" check; no leave-out re-score exists
   (yaw amp 0.006 pre-test UNRESOLVED, HOLE_FIX_S338.md): apply per GATES on chain cells (rule B if a script is needed).
3. P6.G5.7 DONE S334 (key-2 MINORs in results/p6_g5_7_s327/G57_CONFORMANCE_KEY2.md, report only).
4. P6.G2.ACCEL z closed S335 (rule B, keyed, NOT PASSED as written). Decide P6.G2.ATT leaf state (xy not flown).
5. P6.G5.11 xy (D-OWNER-Q49): driver param3 ~0.05 m, pre-test 1 INDI + 1 stock Hold, then 3 seeds; fallback B.
   Yaw half re-flown in the Q50 chain.
   Unverified: 12 lemniscate logs (G5.5 o1/o3/o4) not floor-scanned (script ZeroDivision on zero z amplitude).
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

## Route check S339 (design/route_check_339.md): blocked on Q55, WAIT_OWNER set
PR #2/#3 have 0 comments (item 8 idle). G2.ATT/ACCEL xy come from the frozen cells (directive 6b), so item 4 also waits on Q55.
v2 drafting (item 9) is not gate work before P6 ends. Not adopted: closing STEP_RP without the answer (Q55 is blocking).
Adopted: a one-line reply form on Q55; once answered, one scripted scoring pass over the chain (no per-row agents);
apply the yaw-hole "unchanged without it" check by hand. Chain results/p6_refly_frozen_s337 runs on (status.txt stays dirty until it ends).

## Route check S338 (supervisor: 3 sessions without a DONE leaf; design/route_check_337.md stands)
Blocks the next P6 leaf: every leaf needs flights on the frozen binary; the freeze waits for Q55. Cut: stop waiting
idle. The chain (all P6 INDI rows incl. never-flown G5.5/G5.8/G5.9K/G5.11/N1/N3-N5) flies now on the K 8.5 candidate,
provisionally (D-REFLY-PROVISIONAL); no scoring or notes on those cells until Q55. Freeze not declared, STEP_RP not
closed (Q55). No K work, no new probes. G3 PRE/B150/PID60 after the freeze. S334 cuts stand.

## Tasks in flight
- Re-fly chain RUNNING since 2026-12-05 14:03 (PID 2562402, ~3.7 h; defaults gate cleared by hand, README "S338
  note"; status.txt keeps a stale first-launch STOP line). Resume/progress commands in results/p6_refly_frozen_s337/README.md "Resume". Not in
  chain: STEP_RP (Q55), chatter 50 Hz probe (item 5), FW.KILL, PID cells. Open MINORs: coherence drop window differs
  between keys (no effect); g2_accel_cell.py flat-2 (harmless on z); yaw per-line linearity unverified.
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
