# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S429, 2026-12-11; DONE created per directive 2026-12-08, Q60 on report v3 scope open)
- Directive 2026-12-08 done (PLAN P8 38/38): tuning on freeze D-FREEZE-8bd32ce9 (set F), tuned PID reference,
  comparison set (results/p84b_campaign/COMPARISON.md: INDI horizontal RMS 0.33-0.60 of tuned PID in every
  lemniscate/corner/wind/payload cell; z on par), step-5 gate re-fly (results/p85_verdicts/VERDICTS.md): INDI 9/11 rows
  PASSED; NOT PASSED G2.ACCEL z (invalid cell, as written) and G2.STEP_RP (overshoot ~16 %). Robustness rows (G3, G5.10,
  G5.11) keep their P6 verdicts, not re-flown on the new tuning.
- Deliverable: INDI as its own PX4 flight mode `mc_indi_control`, stock stack at zero diff; PRs #2 `pr/indi-sim`,
  #3 `pr/indi-control` on the owner's fork. Report v2 PDF `report/pdf_v2/indi_report_v2.pdf` (pre-tuning); v3 waits Q60.
- All evidence is Gazebo simulation of one 5-inch ~600 g quad; no hardware flight. Bring-up checklist: report ch 09.
- GATE_STATUS.tsv holds the v1 verdicts (history); not edited for P6/P8 (owner directive 2026-12-03).

## Status
- Freeze D-FREEZE-0986b4b7 LIFTED for tuning (directive 2026-12-08 step 2, D-OWNER-Q58). New freeze at the end of P8.2.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Q59 answered A (vel-step log diagnosis first). Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only)
Owner directive 2026-12-12 (QUESTIONS.md, PLAN P9): DONE removed; DONE again only when item 1 has its verdict, item 2
recorded (done S430), and the G3 checkpoint question is asked. Q61 Part 1 (G2.ACCEL z) still open: do not touch z.
A. P9.1 STEP_RP shaped: verdict DONE S430, NOT PASSED (overshoot 15-25 % jerk 4, both keys; A-75 open, verdict-neutral).
   Mention A-75 (overshoot rises with jerk, opposite to prediction) in the G3 checkpoint question.
B. P9.3 G3 classification from existing logs (results/p6_g3_b150/), no flight; order item 1, 2+5, 4; group draws by
   factors; classes T/F/L; then one owner question + WAIT_OWNER. No amendment, no firmware before the answer.
   Item 1 DONE S430 (results/p93_g3_classify/ITEM1.md: 4/4 F, M1 stale-rpm model path, M2 re-entry gain reset;
   draw 120 167 deg tilt in stock window unexamined). Items 2+5 DONE S430 (ITEM25.md: item 2 A 6 F 2 Hz mode, B 10
   F + key grid-phase T, C 3 T(iv) stock windows; item 5 5-1 13 F weak-motor peak, 5-2 3 F no xy integral, 5-3 5 T(iv)
   q_d not published). Next: item 4 (ITEM4.md, haiku/sonnet medium; PID fails it on all 60), then the checkpoint
   question (classes, amendments, fixes, re-fly plan; include A-75) + WAIT_OWNER, then DONE per directive.
0. Q60 (report v3 scope): on the owner's answer, plan the v3 leaves in PLAN.tsv (sources: VERDICTS.md, COMPARISON.md,
   design/tuning/TUNING_RESULTS.md, PID_TUNING_RESULTS.md). Keep build/p84b and build/p85 raw logs until v3 figures.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- None. Freeze D-FREEZE-8bd32ce9 (results/p82f3_freeze/README.md): pr/indi-control 8bd32ce9b5, binary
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
