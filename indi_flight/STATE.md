# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary
- Deliverable: INDI as PX4 flight mode `mc_indi_control`, stock stack zero diff; PRs #2 `pr/indi-sim`, #3
  `pr/indi-control` on owner's fork. Report v2 PDF (pre-tuning); v3 after G3 verdict (Q60 B). Sim only, one 5-inch quad.
- GATE_STATUS.tsv = v1 verdicts (history). History: JOURNAL.md (S429 summary, P8, P9.4-P9.7 in S455 line).

## Status
- Freeze D-FREEZE-ba446c3a (pr/indi-control ba446c3aa1, unpushed); D-FREEZE-8bd32ce9 (set F) is history for re-fly.
- F-10 for every coder brief. Commit trailer: AGENTS.md wins, `Assisted-by:` only. Directive 2026-12-05 rules A/B/C:
  record each use as D-AUTO-<rule>-<row> plus a digest line. DONE stays absent until report v3 is done.

## Next actions (open work only)
S. P9.8.S (G3 verdict): INDI half scored (results/p98_refly/SCORES_INDI.md; item 2 34 fails vs 19 in P6 = G3 open
   point). Blocker: PID half still flying (route check 109 stands, S455: no cut). When status_pid.txt ends in DONE:
   score it `g3p6_final_score.sh --src build/g3p6/p98_pid` (PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra; pid_loop inline
   scorer fails, harmless), then compare item 2 on the same draws (MISSION rule: PID reference before cause search;
   one-session cause bound for INDI-only fails). rc 1 on INDI 75/76/143 = INDI entry refused by the rate guard (stock POSCTL |omega| up to 6 rad/s,
   A-76): check PID half on those draws, then decide counting (verdict-deciding -> owner question if no precedent). Watch A-57, A-72.
   Unexamined: draw 120 167 deg tilt in a stock window (ITEM1.md).
R. P9.8.R: after the G3 verdict re-fly all 8bd32ce9 rows (~80 flights, list results/p98_refly/ROWS_8BD32CE9.md) +
   G2.STEP_RP 6+3 for v3 numbers. Stagger CPU jobs (shared host).
V. P9.9 report v3 (Q60 B): outline report/v3/OUTLINE.md (NEW-TEXT ch 4, 5, 10, A); deferred to after the G3 verdict:
   A-75, F-fix MINORs, A-4/A-6/A-34/A-35; A-74 only a v3 limit sentence. Keep build/p84b, build/p85 raw logs until v3.
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- Scratch build/g3p6/rs_one* (guard blocks rm). INDI raw build/g3p6/p98_b150.
- P9.8.P PID on draws 0-149 (D-P98P-PID150): results/p98_refly/pid_loop.sh started S445, waits for status.txt DONE, then
  ~7 h; status results/p98_refly/status_pid.txt (dirty while it runs), raw build/g3p6/p98_pid, log
  build/g3p6/p98_pid_loop.log; resume in README. Draw 113/150 at 07:47Z S458 (ETA ~09:30Z UTC); status_pid.txt dirty
  while it flies.
- Route check S463 (12 sessions without a DONE leaf): the blocker was CPU wall-clock only; PID half ended DONE 09:28Z,
  P9.8.P marked DONE (status_pid.txt). Next leaf P9.8.S is unblocked. Cut: R and V wait on the G3 verdict.
- PID scoring running DETACHED (setsid nohup, pid 3503836 started 2026-12-13 10:55 local = 09:55Z, ~20 min like INDI;
  S464 waited on it; a first agent-child run died with its agent):
  `g3p6_final_score.sh --force --src build/g3p6/p98_pid pid60 build/g3p6/p98_pid_score
  indi_flight/results/p98_refly/SCORE_SUMMARY_PID.md`, log build/g3p6/p98_pid_score.log. Next session: if
  `pgrep -f g3p6_final_score` is empty and SCORE_SUMMARY_PID.md exists, one haiku agent writes
  results/p98_refly/SCORES_PID.md (layout of SCORES_INDI.md: per-item fails both keys, item 2 INDI-only/PID-only/shared
  on the same draws, PID on 75/76/143) and commits both; then the G3 verdict (rules A/C, Q62 item 4 A). Never run
  long scorers as agent child jobs: setsid nohup.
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
