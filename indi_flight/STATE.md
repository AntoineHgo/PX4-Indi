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
Owner directive 2026-12-12 (QUESTIONS.md, PLAN P9) complete to its stop point: item 1 verdict (P9.1 NOT PASSED,
A-75 open), item 2 recorded, G3 checkpoint Q62 asked S431 (classes in results/p93_g3_classify/ITEM1.md, ITEM25.md,
ITEM4.md). DONE and WAIT_OWNER created S431. Q61 Part 1 (G2.ACCEL z) still open: do not touch z.
A. On the Q62 answer: plan P9.4+ leaves in PLAN.tsv (fixes F1-F5 as answered, amendments T1-T3, item 4 option, new
   freeze, G3 B150 re-fly + PID60 + PID on item-4 draws >= 60, re-fly rule per row). No G3 amendment or firmware first.
   Unexamined: draw 120 167 deg tilt in a stock window (ITEM1.md).
0. Q60 (report v3 scope): on the owner's answer, plan the v3 leaves in PLAN.tsv (sources: VERDICTS.md, COMPARISON.md,
   design/tuning/TUNING_RESULTS.md, PID_TUNING_RESULTS.md). Keep build/p84b and build/p85 raw logs until v3 figures.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- Freeze D-FREEZE-8bd32ce9 (results/p82f3_freeze/README.md): pr/indi-control 8bd32ce9b5, binary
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
