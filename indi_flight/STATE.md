# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary
- Deliverable: INDI as PX4 flight mode `mc_indi_control`, stock stack zero diff; PRs #2 `pr/indi-sim`, #3
  `pr/indi-control` on owner's fork. Report v2 PDF (pre-tuning); v3 after G3 verdict (Q60 B). Sim only, one 5-inch quad.
- GATE_STATUS.tsv = v1 verdicts (history). History: JOURNAL.md (S429 summary, P8, P9.4-P9.7 in S455 line).

## Status
- Q63 answered (all A, S473): v3 writing unblocked; G2.RATE PASSED 15/15 on ba446c3a (GATES). Freeze D-FREEZE-ba446c3a (pr/indi-control ba446c3aa1, unpushed); D-FREEZE-8bd32ce9 (set F) is history for re-fly.
- F-10 for every coder brief. Commit trailer: AGENTS.md wins, `Assisted-by:` only. Directive 2026-12-05 rules A/B/C:
  record each use as D-AUTO-<rule>-<row> plus a digest line. DONE stays absent until report v3 is done.

## Next actions (open work only)
W. P12 (D-OWNER-Q66): PR #3 fixes C1-C9 per design/PR3_FIX_PLAN.md on pr/indi-control (worktree
   /tmp/indi_pr_control), coder briefs F-10. Order: C1 (spec D-PR3-C1) -> C1K -> C2 (spec D-PR3-C2) -> C2K -> P12.M pre-test + G2
   rate margins (one re-tune allowed, D-OWNER-Q66 q2) -> C3-C9 -> freeze -> re-fly -> report v4. Freeze ba446c3a and
   all flight results are invalidated by C1. No GitHub replies, thread resolving or push. PID vstep oddity: A-82.
   Report v3: report/pdf_v3/indi_report_v3.pdf (figures: report/v3/FIXES_FIGS_S480.md).
   Left in v3 as stated Unverified: MINOR 10 (08 chatter/logging-gap numbers), K=8.5 "highest gain" claim, 8 Hz peak.
   GATE_STATUS v3.* rows S477 (19 passed / 2 not passed / 1 not tested; GATES "G5 and N re-fly on freeze ba446c3a").
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- P12.C1 DONE dca7f77a40, key 2 AGREE (results/p12_pr3/C1_KEY2.md; minors -> C8).
- P12.C2 DONE 559856b9ab (321 gtest, 10 break-checks; MC_INDI_THR_MIN removed -> MPC_THR_MIN).
  C2 key 2 AGREE WITH MINORS (C2_KEY2.md); MAJOR F1 -> D-PR3-C2F (feedback from clamped base), fix NOT yet coded.
  P12.M pre-test on 559856b9ab FLIES 3/3 (results/p12_pr3/M_PRETEST.md; roll 800 Hz PM 51.6, GM 8.7, DM 37.8 ms).
  C2F DONE bac581dccc; key AGREE WITH MINORS (C2F_KEY2.md), thrust target kept (D-PR3-C2F-THR).
  P12.M DONE: G2 rate 15/15 on bac581dccc (sha b85ca583...), worst PM 49.1, min GM 7.3 dB; no re-tune (M_G2RATE.md).
  C2FT committed 5c4aae6472 (break-check unrecorded -> check in C35K). C4, C5 specs written (D-PR3-C4, D-PR3-C5).
  C3 DONE ae07ae5f55 (341 gtest; shell publish gated like publishMotors, compile-only -> C35K checks it).
  C4 DONE f90b26eabe (343 gtest; updateGain now runs before the u_state loop, blend starts from model -> C35K checks).
  C5 DONE 90afa574f0 (PosLoop 65 gtest; McIndiControl call site compile-only).
  C35K DONE: AGREE WITH MINORS (C35_KEY2.md), 0 BLOCKER/MAJOR; minors M1-M4 -> C8. Law fixes C1-C5 complete.
  C6 spec written: D-PR3-C6 + design/C6_SPEC_DRAFT.md (3 commits). NEXT: C6 coder, one commit per agent (commit 1
  items 9,10,17,16,8 first) -> C6 key over the three -> C7 spec/coder (parameters) -> C8 (+ key minors) -> C9 -> freeze.
  C6 commit 1 DONE e98c5dc171 (items 9,10,17,16,8; C5 set 353 gtest, break-checked; Run() wiring compile-only;
  item 8 reset = exact fixed point, old loop 0.7 % short) -> C6A_IMPL.md. C6 key must check: kill release with a
  refused re-entry in the air leaves type TRAJECTORY in the INDI mode with no INDI output (who flies? failsafe?).
  C7 spec + D-PR3-C7 (+addendum) done; x500 G1 176.5/175.7/12.43, G2_Y 0.1565 (C7_X500_G1.md, 936f586c88).
  C6 commit 2 DONE 287b5c81cf (items 11,12,18,20; 360 gtest, ~15 break-checks) -> C6B_IMPL.md. Deviations the C6 key
  must judge: hold gated on new `command_usable` (not allocation.valid, which is false on rpm loss by design); stop
  refused in mc_indi_control_main before ModuleBase::main (atomic flag); config applied whenever the cycle is not
  running. Compile-only: Run() wiring, stop interception, reason 7 while active. C7 must switch the pos-loss level
  hover thrust from MC_INDI_THR_HOV to hover_thrust_estimate (owner ruling); level->position recovery has no ramp.
  C6 commit 3 DONE 1131d8eae5 (13,15,19,S3; 9 break-checks; reason enum added to src/lib/events/enums.json; request
  id = hash of start time: may repeat per boot in SITL lockstep -> key judges). Shell wiring compile-only.
  C6K DONE: AGREE WITH MINORS (C6_KEY2.md), 0 BLOCKER/MAJOR, Run() wiring traced by reading only. Routing:
  MINOR-3 (pos-loss hover thrust = MC_INDI_THR_HOV, not hover_thrust_estimate) -> C7; MINOR-1 (unusable-allocation
  hold unbounded, silent), MINOR-2 (refused entry reports reason 8 not 6/7), MINOR-5 (request id repeats in lockstep
  SITL), NITs -> C8. MINOR-4 (inactive 10 ms rate seeds entry accel at 100 Hz, noise) -> check in the P12 pre-test.
  NEXT: C7 coder, one commit per agent per design/C7_SPEC_DRAFT.md (item 22 last) -> C7 key -> C8 -> SITL pre-test
  (must exercise C6 shell: entry, kill/re-arm, stop armed, pos loss) -> C9 -> freeze.
  S488: C7 commit order 1=24+26 (yaml text) 2=25 (units) 3=23 (dedup) 4=22 (defaults). C7A DONE 71e4d09b4a (text
  only; it regenerated the docs parameter table: C9 removes tables per owner). C7B DONE 79eeb5f535 (C7B_IMPL.md;
  C7K must judge: entry dt is one gyro sample, not filtered as D-PR3-C7-U says; tie risk at 1 kHz only). C7C DONE
  cb0e139be4 (C7K judges: entry refused on rejected position config; hover estimate path compile-only). C7D DONE
  f9875a4e85 (W_MAX/ACT_TC defaults not 5-inch, left). C7K DONE AGREE WITH MINORS (C7_KEY2.md). C7F DONE 40086e7b9d (MeanPeriod gain 0.05,
  updated on full-rate runs only; diff read). NEXT C7G (sonnet medium, one commit): the mean is seeded by the first
  full-rate sample and first entry after boot comes one run after rate restore, so it still converts from ~1 sample
  on hardware (SITL lockstep exact, unaffected): seed from the nominal gyro rate. C7G coder launched S488 ->
  results/p12_pr3/C7G_IMPL.md; if missing/uncommitted on pr/indi-control, relaunch. Routing: MINOR-2 (refusal event text "previous values stay") -> C8; MINOR-3 (no test
  of wiring/yaml/4040 values) -> SITL pre-test runs 4040 param diff old vs new head; MINOR-4 (x500 claim needs
  THR_MDL_FAC 1, W_MAX 1000), NITs (ACT_TC text, x500 250 Hz ERPM 0 samples) -> C9. Then C8.
  Test build /tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482.
- PR head before P12: c797ef03d4 = ba446c3a + docs only (src identical).
- Scratch build/g3p6/rs_one* (guard blocks rm). INDI raw build/g3p6/p98_b150.
- Freeze binary /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4 sha 3d97667b...435a (worktree branch
  pr/indi-control-f5 = pr/indi-control = ba446c3aa1); the /tmp/indi_pr_control binary is stale (pre-F5).
- Guard blocks indi_project/docker/run.sh for agents: they used /tmp wrappers on image px4-indi-sim (S436).
- Previous freeze D-FREEZE-8bd32ce9 (results/p82f3_freeze/README.md): pr/indi-control 8bd32ce9b5, binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 7dd93a74...0f06; /tmp wiped at reboot: rebuild if missing.
- Use /usr/bin/python3 (PATH python3 venv lacks pyulog).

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
