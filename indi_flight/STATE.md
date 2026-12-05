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
0. OWNER DIRECTIVE 2026-12-05 evening (QUESTIONS.md last section) comes first: freeze lifted for 4040 INDI params.
   Steps 1-2 done S335 (D-OWNER-ACTC-TUNE): 4040 ACT_TC 0.033 + K_R=K_P 7.0, pr/indi-control bd0c93e7e0 (not pushed).
   Item 4a DONE S335 for K 7: roll/pitch 10/10 both keys, PM 48.6-49.5 (results/p6_g2_rate_s335). D-FREEZE-S335
   SUSPENDED S336 (D-OWNER-K-RESPONSIVE). S336 (results/p6_k_resp_s336): K 8.5 PM 46.18-46.80 on 10/10 cells both
   keys; G5.2 s1 PASS at K 7/8.5/10; STEP_RP pre-test FAILS at every K (drag creep, STEP_CREEP_CAUSE.md) -> Q55
   (BLOCKING STEP_RP and the re-fly): row definition + confirm freeze at K 8.5. pr/indi-control 56a25bc633 ships
   K_R=K_P 8.5 + W_MAX 2700 (not pushed), binary sha 356c9d3a... built S336. On Q55 answer: declare freeze, record
   D-FREEZE, then item 4b. Item 7 DONE S336 (results/g7_defaults_s336): run `g7_defaults_diff.py --flown-ulg F
   --allow MC_INDI_EN` (via run_wt_control.sh, no host pyulog) on the first re-fly log and the final set; run_scenario
   / bench params edits not applied (v1 chain pins, README). Item 4b: re-fly EVERY DONE P6 INDI row + paused Q50 rows once on the frozen binary
   (one chain modelled on p6_q50_refly_s334/chain.sh; include G4.PROFILES). Item 5: G4 chatter re-score + 50 Hz
   probe (INDI+PID same seed). Digest line per item. Yaw: A-69 scorer fix (Ue, rule B, two keys) before yaw flies.
1. Q50 re-fly chain PAUSED S335 at 15/63 (README "Paused"); scored on the old binary: G5.3M, G5.3H DONE; G5.2 FAILED
   (s1 x settle 4.20 s, INDI loop wave, G52_S1_CAUSE.md). All re-flown in item 0.
2. P6.G2.RATE roll/pitch PASS on the S335 freeze (leaf TODO until yaw). Yaw still to report: A-69 cause
   confirmed S335 (A69_YAW_CHECK.md: loop break must use Ue = (1+jw G2/G1)U; yaw PM ~50 deg, crossover 5-6 Hz;
   coherence window re-decide); fix both yaw scorers (rule B, two keys), then re-fly at higher amplitude.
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

## Route check S337 (design/route_check_337.md)
Stall cause: D-OWNER-Q50 (re-fly on final config) + K-RESPONSIVE tied the freeze to STEP_RP, which cannot pass by drag.
Acted on: re-fly chain prepared now (results/p6_refly_frozen_s337), launched the moment Q55 confirms K; yaw finished by
precedent (rule C, D-AUTO-B-G2ACCELZ) without a question; no further K work; G3 PRE/B150/PID60 batched after the
freeze. Not acted on: declaring the freeze before Q55 (rule 4 "still ask" + Q55 blocking as written); closing
STEP_RP FAILED (Q55 decides the row). Never-flown rows (N1, N3-N5, G5.8, G5.9, G5.11, G5.5) join the chain after
it (second chain), each with its PID reference in the same batch. S334 cuts still stand.

## Tasks in flight
- S337 done: yaw Ue break keyed both (d23a18fade + dea7c7f6c7, YAW_KEY2.md AGREES); re-fly chain prepared
  (results/p6_refly_frozen_s337, 112 flights ~3.7 h, d4a2ee86f8): launch per its README the moment Q55 confirms K
  (if another K: rebuild, change SHA_PREFIX). G5.7 S327 params forced K 20/ACT_TC 0.033 (flown != shipped; chain
  uses a stripped copy, final defaults check covers the rest). Not in chain: STEP_RP (Q55), chatter 50 Hz probe
  (item 5), FW.KILL, PID cells.
- S337: coherence conformance keyed both (48dc1b064b + key 2 COHERENCE_KEY2.md AGREES 17/17). Open MINORs: drop
  window differs between keys (no effect), g2_accel_cell.py still flat-2 (harmless on z cells). G2.RATE scorers ready
  for the re-fly; yaw leaf closes from the chain's yaw cells (+ hole report fix).
  Yaw amp pre-test (3ec12770f9): 0.003/0.006 both fly, PM 49.6/49.9 valid; per-line linearity unverified (scorer has
  no per-line L: chain yaw cells can be checked once a scorer writes it); hole report OverflowError on yaw: it is a GATES
  validity check (hole windows), so fix it (rule B, two keys) before yaw cells count as evidence; next session.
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
