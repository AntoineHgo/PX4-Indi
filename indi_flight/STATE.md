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
   e1-e4 DONE (TUNING_RESULTS.md): set B flown; +-20 % margins not held by any set, vel-step settle regression,
   budget used -> Q59 asked (P8.2.f WAITING OWNER; blocks the INDI freeze and P8.4/P8.5 only, D-TUNE-E4-Q59).
   On the answer: confirming flights (xy break points Tp 20 seeds 1-3, vel step, H1) on the picked set, freeze.
   Robustness work paused. Archive files (*_ARCHIVE.md): grep a specific entry only, never read in full.
0b. P8.3 tuned PID reference (directive step 3), meanwhile: a rate loop (autotune + break points, in flight),
   b outer-loop gain design from a model (same rules: 3-5x separation, PM >= 45, GM >= 6, z too),
   c break points + training + held-out with the PID set, d PID_TUNING_RESULTS.md in the INDI format.
   Feed-forward checked (design/tuning/PID_FF_CHECK.md): same pva stream, stock adds acc ff. Before c, drive.py
   must set the PID params file, match MPC_XY_VEL_MAX/TILTMAX_AIR/z limits to INDI, pin MPC_ACC_DECOUPLE, check
   trajectory_setpoint.acceleration on one PID log.
   Route check 100 (S415, design/route_check_100.md): P8.3.a/b leaf text fixed (no autotune; b confirmed by c cells).
   Cut NOT taken: merging training/held-out and dropping +-20 % for PID (owner step 3 asks the same care as INDI).
   P8.3 does not wait for Q59; only P8.3.e left.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- P8.3.a DONE (S415): tuned PID rate cells PM 51.5-54.0, GM 7.3-7.9 dB. P8.3.b DONE: outer set = provisional
  (XY_P 0.7, XY_VP 2.4, Z_P 1.2, Z_VP 5), all in bench/params/quad5in_pid_tuned.params; outer loops model-only.
- P8.3.c: harness ready (26ececddd7, design/tuning/PID_HARNESS.md). Pre-test done (results/p83c_pid/PRETEST.md):
  flies, ff present; lemniscate PID 0.644 m vs INDI 0.213 (LEMNISCATE_GAP.md: structural, no jerk ff + att lag;
  no harness unfairness) -> D-P83-ATTP: att P 12, XY 0.8/3.0 (552b79cb48, model only, not flown).
  Scorer: g2_accel_cell --c-source pid (af1d777f46) + saturation/VELD_LP fix 82ad98bf4d (CSOURCE_FIX.md), key 2
  AGREES 06f0cca92b (CSOURCE_FIX_KEY2.md; MINOR 1: DECOUPLE 1 can flag a cell invalid with no limiter, conservative).
  PID xy crossover 0.25 Hz at band edge (first line 0.20 Hz): PID cells need lines below 0.2 Hz /
  longer Tp (check drive_accel_pid.py band options; say why in one line if a new option is needed).
  S416: att-12 pre-test PASS (PRETEST_ATT12.md, 2bfefebf16: rate PM 50.5/52.7); campaign block 1 done
  (CAMPAIGN.md, 644bcd1e58: xy bp 6/6 valid PM 48.6-49.8 at Tp 20 vs INDI B Tp 10 3/6 valid; lemniscate h_rms
  0.51 vs INDI 0.21; held-out 2.2-3.1x INDI; vel step PID no settle in 4.8 s). Tp mismatch noted: INDI confirming
  flights at Tp 20 come with Q59. +-20 % (SENS.md, b80323e0a2): smooth 0.85-1.19; margins not held at att P +20 %
  (model att PM 44.2), same structure as INDI. P8.3.c, P8.3.d DONE (PID_TUNING_RESULTS.md, 994adc8160).
  P8.3.e DONE (GAPS.md, 0b322d7097): rate s2-3 pass; PID z bp PM 42.2-42.8 < 45 (s2 invalid, cross-check 10.4/10).
  P8.3.f DONE (S417, ZRETUNE.md, 73f29e7fee): Z_P 0.8 / Z_VP 6, z bp PM 51.8-53.0 GM 17.2 s1-3 all valid; model
  overpredicts z PM 13-18 deg (not constant). Vel step unchanged; PID hover z_rms 0.038 -> 0.056 m (single seed,
  ~5 cm mean offset, not investigated: bound = report as single-seed, reopen if step 4 hover shows it).
  P8.3 complete. Blocked on Q59 (P8.2.f freeze, steps 4-5): WAIT_OWNER set S417.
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
