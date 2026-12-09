# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary of the v2 deliverable (S401, 2026-12-08; DONE removed by the owner for the 2026-12-08 tuning directive)
- Deliverable: INDI as its own PX4 flight mode, `mc_indi_control` (rate INDI + acceleration INDI + own allocator),
  stock stack at zero diff; stacked PRs on the owner's fork: #2 `pr/indi-sim`, #3 `pr/indi-control` (open, owner review).
- Report v2: `report/pdf_v2/indi_report_v2.pdf` (63 pages, builds from a clean checkout with `report/pdf_v2/build.sh`),
  cross-checked against the P6 results (reviews/XCHECK_P76_A/B/C.md), skeptical-expert reread (REREAD_P77.md), every
  page checked (PAGECHECK_P77.md). v1 PDF `report/pdf/indi_report.pdf` stays as history.
- P6 verdicts (frozen config D-FREEZE-0986b4b7, PLAN.tsv): 16 of 23 gate rows PASSED, 6 NOT PASSED, 1 not tested.
  NOT PASSED: G2.ATT/G2.ACCEL xy (accel-loop PM 30.5-32.8 deg vs 45), G2.STEP_RP (does not settle), G3.B150 (52 of 150
  draws fail an item; 4 LOC on rpm-fault draws), G5.2 (settle 4.06 s vs 4 s; PID 4.30 s), G5.11 (EKF reset excursion
  0.985-1.118 m vs 0.5). G5.10 saturation part skipped. Rate loop passes all 15 margin cells (worst PM 46.24 deg).
- All evidence is Gazebo simulation of one 5-inch ~600 g quad; no hardware flight. Bring-up checklist: report ch 09.
- GATE_STATUS.tsv holds the v1 verdicts (history, G3/G6 NOT PASSED there); not edited for P6 (owner directive 2026-12-03).

## Status
- Freeze D-FREEZE-0986b4b7 LIFTED for tuning (directive 2026-12-08 step 2, D-OWNER-Q58). New freeze at the end of P8.2.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- No open question. Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only)
0. P8.2 per D-OWNER-Q58 (leaves in PLAN.tsv): a, b, b2, c, d DONE. d (S405, design/tuning/GAIN_DESIGN.md at K 8.5,
   sweep gain_sweep_k85.csv): set A att P 8/Kp 0.6/Kv 2.0 pred PM 52.5, GM 9.6 dB, sep 3.5/3.3 (att PM 51.9);
   set B att P 10/Kp 0.6/Kv 2.4 pred PM 54.3, sep 4.2/3.2, att PM 46.5 (owner prefers responsiveness, but att PM
   near limit). Position crossover drops 0.19 -> 0.09 Hz: tracking must come from feed-forward (step 2b).
   e split into e1-e4 (PLAN.tsv). e1 DONE (results/p82e1_vstep_probe: set A flies, no oscillation, rise 0.72 vs
   0.43 s, settle 1.09 vs 0.52 s, z up-excursion 1.0 vs 6.4 cm then 3.9 cm dip; params MC_INDI_ROLL_P/PITCH_P 8,
   XY_P 0.6, XY_VP 2.0 via drive_setA.py). Next e2: G2.ACCEL xy + attitude PM for A and B on the break points
   (reuse the P6 break-point scripts, params via a drive copy like drive_setA.py), pick. Unverified in d: y axis
   (gain 0.97), rate PM at att P 8/10, z gains unchanged (no z model).
   Robustness work paused. Archive files (*_ARCHIVE.md): grep a specific entry only, never read in full.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- S409 e3 scoring agent (sonnet): all 6 cells flown (raw build/p82e3_training/), writes
  results/p82e3_training/README.md + TUNING_RESULTS.md e3 section. If cut: re-run with the scripts there (no re-fly).
- S409 e4a scoring agent (sonnet): all held-out cells flown (raw build/p82e4_heldout/, h1-h3 seed 3, B and base),
  writes results/p82e4_heldout/README.md. If cut: re-run track_metrics.py there (no re-fly).
  Then e4b: +-20 % sensitivity (att P, XY_P, XY_VP) on H1, margins from the gain_sweep model.
- P8.2.b done: 46dc60edf1 on pr/indi-control (NOT pushed; push with key 2 AGREES), 228/0 unit tests, break-check
  ok; SITL binary sha c7a23bd9... includes the diagnostic diff. Unit tests now via build/px4_sitl_test in the worktree
  (/tmp/indi_pr_control_build_s293 is gone). Not flown yet: first velocity-step probe after key 2.
- P8.2.b2 key 2 AGREES (ZFIX_KEY2.md, 0 BLOCKER/MAJOR). MINORs to fold into the next pr/indi-control commit
  batch: hpp header comment lacks c = -t_c.z_b (1); keep MC_INDI_THR_MIN > 0 (2); tests for z_only tilted path /
  blend freeze at thr_min (3). pr/indi-control push deferred to the end-of-P8.2 freeze.
- /tmp/indi_pr_control has an UNCOMMITTED diagnostic diff (IndiControlStatus extra fields, 400 Hz status; S402,
  "not for merge"): never commit it, never discard it without a decision.

## Notes
- Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps. Worktree /tmp/indi_pr_control
  (pr/indi-control), runner bench/run_wt_control.sh, SITL binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
  (check sha in the run.json before reuse).
- Harness facts for every brief: DO_SET_MODE makes no action_request; first status 0.16 s after the entry edge;
  NOT-COMPUTED / INVALID rows investigated, never dropped; G3 wind direction drawn (PID corner probe +x only).
- Recorded, not fixed (pr/indi-control): SEED_KEY2 MINORs 2-3; kill-fix MINORs; entry 1-cycle delay, reset() default
  0, 0.5 boundary; SETPOINT_KEY2 MINOR 1-2; D26 F7, F8; STATUS_AC_KEY2 MINORs; McIndiControl shell not unit tested.
- Report v2 unverified items (as stated in its text): draws 58/103/140 LOC mechanisms, re-arm refusal cause inferred
  from code, ch 08 "backup cadence" scope item from design/v2_inputs.md only.
- Guard blocks long `git commit -m`: use `-F <file>`; blocks `rm -r` with variable paths. Worktrees and big builds go
  OUTSIDE the repo (S196 OOM). Before editing any file under bench/, check no chain pins it (chain_freeze.sha256).
- Nominal plant: matched GNSS --gps-dly 110 --gnss-delay 110. G4 typical noise: --vib-acc 10 --vib-gyr 0
  --imu-noise-scale 4.0 (D-NOISE-PROF).

## Open problems (deferred, written up in the report limits)
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72; 017 probe INDI half deferred.
