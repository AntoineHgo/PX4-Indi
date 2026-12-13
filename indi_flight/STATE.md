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
- Current freeze D-FREEZE-ba446c3a (S439, G3 fixes); previous D-FREEZE-8bd32ce9 (set F) is history for the re-fly rule.
- Owner rule F-10: brief every coder with F-10. Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Q59 answered A (vel-step log diagnosis first). Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only)
Q62 answered (D-OWNER-Q62), Q60 B, Q61 Part 1 A: PLAN P9.4-P9.9. DONE stays absent until report v3 is done.
A. P9.4 done: G2.ACCEL z PASSED 4/4 on the Q61 amendment (D-P94-G2ACCELZ-VERDICT).
B. P9.5 DONE, P9.7 freeze DONE: D-FREEZE-ba446c3a (pr/indi-control ba446c3aa1 unpushed, F1 F2 M1 F5 F5b keyed; stated
   limits F3 2 Hz mode D-P95-F3, F4 weak-motor onset D-P95-F4; results/p97_freeze/README.md, anomaly disposition there).
C. P9.6 DONE (old-log re-score, both keys agree on new rules). pytest needs PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra
   PYTEST_DISABLE_PLUGIN_AUTOLOAD=1. Unverified for K2: early-exit, INDI attitude-mode draws, nav change before hold end.
D. P9.8 re-fly on 3d97667b: G3 B150 in full (master seed 20261207) + PID60 + PID item-4 draws >= 60; position-mode
   rows re-flown, others per three-part rule (D-FREEZE-ba446c3a). Pre-test done, INDI B150 flying (Tasks). Scoring early-exit draws
   needs the wrappers (g3p6_post.sh calls g3_checks.py directly, see results/p95_f1/PROBE.md). Watch A-57 (false stale
   trip), A-72 closing test at B150 scoring. Then P9.9 report v3 (Q60 B). Keep build/p84b, build/p85 raw logs until v3.
   Unexamined: draw 120 167 deg tilt in a stock window (ITEM1.md). A-75 (STEP_RP jerk) open, no fix asked.
E. Route check 100 (S443) cut: deferred until after the G3 verdict: A-75, F-fix MINORs, A-4/A-6/A-34/A-35 (park);
   A-74 only a v3 limit sentence; A-57/A-72 checked at scoring only. P9.8.R: first list the position-mode rows and the
   three-part status: DONE S444 (results/p98_refly/ROWS_8BD32CE9.md + "Driver check (S444)"): F5 xy integral is on the
   path of every row (all fly nav_state 23 through IndiPositionLoop), part (1) fails -> RE-FLY ALL: G2.RATE 15,
   G2.STEP_YAW 3, G2.ATT/ACCEL xy 7, G2.ACCEL z 4, G4 18, G5.2/5.3M/5.3H/5.5 33 (~80 flights) + G2.STEP_RP 6+3 for v3
   numbers (row stays NOT PASSED). Fly after P9.8.I/P; stagger with the PID flights (shared host). P9.9 skeleton may be drafted from
   P8 + P9.1-P9.4 numbers while the CPU jobs run (outline S445: report/v3/OUTLINE.md, NEW-TEXT chapters 4, 5, 10, A).
   Stagger CPU jobs (RS and re-fly share the host).
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.
G. S454: INDI summary DONE (SCORE_SUMMARY_INDI.md: item 1 0 fail/147, item 2 34, item 3 1, item 4 9, item 5 15; 28
   early-exit; 75/76/143 unscored). Route check: 109 (S453) stands, no new agent: next leaf P9.8.S blocked only by the
   PID half (draw 66/150 at 05:40Z, ETA ~10:00Z UTC); no cut. SCORES_INDI.md DONE (new/old fails: item 1 0/4, 2 34/19,
   3 1/0, 4 9/19, 5 15/21; item 2: 20 new, 14 both, 3 fixed). Next: rc 1 cause on 75/76/143 (re-fly them if harness);
   item-2 rise is the G3 open point (one-session cause bound; PID reference on the same draws first, MISSION rule).
F. S450: P9.8.I DONE (status.txt DONE, 150 draws; rc 1 on 75, 76, 143: check at scoring). P9.8.S ACTIVE: score the
   INDI half RUNNING (S450, pid 2570660, nice 19): `g3p6_final_score.sh --src build/g3p6/p98_b150 b150
   build/g3p6/p98_score_indi indi_flight/results/p98_refly/SCORE_SUMMARY_INDI.md`, log build/g3p6/p98_score_indi.log
   (resumable: valid jsons skipped). Next session: if the summary exists, a sonnet/medium agent writes
   results/p98_refly/SCORES_INDI.md (items 1-5 per key, failing draws vs P6 B150); else, start it. PID half when
   status_pid.txt ends in DONE (ETA ~10:30Z UTC, draw 22/150 at 03:39Z UTC). Route check 109 (S453): blocker is CPU
   time only; a session with no summary and a live scorer ends at once, no agent (design/route_check_109.md).
   S452: pid_loop inline post-scorer fails on every run (no scipy in its PYTHONPATH; plain ulg kept): harmless, score the
   PID half with g3p6_final_score.sh --src build/g3p6/p98_pid under PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra.

## Tasks in flight
- P9.8 pre-test DONE S440 (results/p98_pretest/README.md: draws 0/58/13 fly, 58 item 1 now PASS; f5 mount needed).
- P9.6 DONE S444 (results/p96_g3_amend/RS_SUMMARY.md). Score the re-fly with `g3p6_final_score.sh --src build/g3p6/p98_b150`
  (PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra; script default dir is gone). Scratch build/g3p6/rs_one* (guard blocks rm).
- P9.8 split S443 into leaves P9.8.I (INDI fly, ACTIVE) / .P (PID60 + item-4 >= 60) / .S (score, verdict) / .R (8bd32ce9 rows).
- P9.8.I DONE S450 (status.txt committed; raw build/g3p6/p98_b150).
- P9.8.P PID on draws 0-149 (D-P98P-PID150): results/p98_refly/pid_loop.sh started S445, waits for status.txt DONE, then
  ~7 h; status results/p98_refly/status_pid.txt (dirty while it runs), raw build/g3p6/p98_pid, log
  build/g3p6/p98_pid_loop.log; resume in README. PID draws 0-20 rc 0 (S450); status_pid.txt stays dirty while it flies.
  P9.8.S (score INDI) may start once status.txt is DONE, while PID flies.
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
