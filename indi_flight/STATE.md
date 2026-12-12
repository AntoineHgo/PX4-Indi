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
Q62 answered (D-OWNER-Q62), Q60 B, Q61 Part 1 A: PLAN P9.4-P9.9. DONE stays absent until report v3 is done.
A. P9.4 done: G2.ACCEL z PASSED 4/4 on the Q61 amendment (D-P94-G2ACCELZ-VERDICT).
B. P9.5 fixes on pr/indi-control (/tmp/indi_pr_control), F-10 in every brief, set F gains unchanged: F1 done
   (6a129c5d4b, keyed, probe: no LOC on 70/103, results/p95_f1/PROBE.md). F2 coded (8f56fd4240) + F1 MINORs closed
   (5aa6f56fb0), results/p95_f2/README.md; S433 found BLOCKER: tilt/rate bound in the entry gate leaves no output when
   the commander switches a tilted vehicle -> bound moved to readiness while inactive (2ca437a08a). F2 key 2 AGREES WITH
   MINORS (S434, results/p95_f2/F2_KEY2.md). Open from it: MAJOR M1 pre-existing (enterMode can return false after
   the commander switched -> no motor output): S435 FIXED bb1063494f (D-P95-M1), key 2 AGREES WITH MINORS
   (results/p95_m1/M1_KEY2.md; minors deferred). F2 probe: no LOC on 58/140 (results/p95_f2/PROBE.md). F3 probe:
   line only 1.08x lower -> 2 Hz mode is a stated limit (D-P95-F3 outcome). F5 keyed + merged, but probe FAILS item 5
   on 18/100/113 (results/p95_f5/PROBE.md). F5d diagnosis done (results/p95_f5/DIAG.md, D-P95-F5D): integral works,
   clamp 1.0 floors draw 100 at 0.30 m; item 5 fails on the onset peak (part A quiet window starts at the event).
   F5b coded (pr/indi-control ba446c3aa1, results/p95_f5b/README.md). Next: P9.5.F5bk key 2 (sonnet, diff + test
   vs D-P95-F5D) and P9.5.F5bp probe draw 100 (SITL /tmp/indi_pr_control_f5 sha 3d97667b...435a), then F4 (P9.5.F4) on
   onset peaks 13/18/100/113 (stated limit if not removed), freeze P9.7.
   Mode still exits 100 ms after any motor is unusable.
C. P9.6 T1-T3 scorer amendments + B150 re-score from logs; P9.7 freeze; P9.8 re-fly (B150 + PID60 + PID item-4 >= 60,
   three-part rule for 8bd32ce9 rows; scoring early-exit draws needs the wrappers: g3p6_post.sh calls g3_checks.py
   directly, see results/p95_f1/PROBE.md); P9.9 report v3 (Q60 B). Keep build/p84b, build/p85 raw logs until v3 figures.
   Unexamined: draw 120 167 deg tilt in a stock window (ITEM1.md). A-75 (STEP_RP jerk) open, no fix asked.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- S439: F5bk key 2 DONE (AGREES WITH MINORS); F4p probe GAIN_TC 0.2 vs 0.1 draws 46/149 -> results/p95_f4/PROBE.md
  (raw build/g3p6/f4probe); P9.6.K1 T1-T3 spec + key 1 -> results/p96_g3_amend/ (SPEC.md, README_KEY1.md); F5bp probe draw 100
  DONE (floor removed, c232d2500e) -> results/p95_f5b/PROBE.md (raw build/g3p6/f5bprobe).
- pr/indi-control HEAD ba446c3aa1 (F1+F2+M1+F5+F5b, unpushed; worktree /tmp/indi_pr_control_f5 is branch
  pr/indi-control-f5 at the same commit); SITL with F5b: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4 sha
  3d97667b...435a (the /tmp/indi_pr_control binary is stale, pre-F5). Not yet the freeze.
- Guard blocks indi_project/docker/run.sh for agents: they used /tmp wrappers on image px4-indi-sim (S436).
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
