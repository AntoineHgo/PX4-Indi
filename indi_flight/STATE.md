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
- Q59 answered A (vel-step log diagnosis first). Owner directive 2026-12-05 rules A/B/C apply: record each use as D-AUTO-<rule>-<row> plus one digest line.

## Next actions (open work only)
0. P8.4 comparison set (directive 2026-12-08 step 4, PLAN P8.4.a-d), then P8.5 gate rows on the new freeze
   (G2 margins and steps, G4 profiles, G5.2, G5.3, G5.5, both stacks), then owner question on report v3 scope.
   Robustness work paused. Archive files (*_ARCHIVE.md): grep only.
1. P8.3 tuned PID DONE (bench/params/quad5in_pid_tuned.params, PID_TUNING_RESULTS.md, ZRETUNE.md). PID hover
   z_rms 0.056 single seed: report as single-seed, reopen if step 4 hover shows it.
2. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- P8.4.a DONE (results/p84a_pretest, 2ab5860f45): both stacks fly H1 and H3 wind, scorer ok, 33 Hz stream both.
  INDI h_rms 0.19/0.23 vs tuned PID 0.41/0.55 m; INDI H1 z_rms 0.071 vs PID 0.024 (A-74).
- P8.4.b/c DONE S426 (results/p84b_campaign/README.md, SUMMARY.md, summary.png; 53/53 runs, 6e21057862). S426 route
  check request covered by route check 101 (S425, same trigger; blocker was campaign CPU only). Per-run sha not
  recorded in run.json (binary hashes to frozen sha; README states it). Raw .ulg in build/p84b/ (delete after P8.4.d).
- P8.4 DONE (COMPARISON.md b87b5d3681). Keep build/p84b raw logs until report v3 scope (step 4a time plots).
- P8.5 (PLAN P8.5.a-f, plan results/p85_plan/PLAN_P85.md + RUNS.txt, D-P85-NOREUSE: no reuse of off-binary cells).
  P8.5.a DONE S426 (PRETEST.md, 83dd8e85b8). Detached build/p85/loop.sh over RUNS.txt (126 runs, started ~02:40
  2026-12-11, ~2 min/run; skips runs whose .ulg exists; log build/p85/loop.log; run.json["p85"] stamps sha/params).
  Resume: if `pgrep -f build/p85/loop.sh` empty and runs missing, restart (setsid nohup); then score leaves b-e with
  the keyed scorers named in PLAN_P85.md (G4 scoring needs scipy: via indi_project/docker/run.sh).
  Untested until their first loop run: PID G5.3H/G5.3M/G5.5/G4 blocks, INDI G2 accel/step and G5.3H (P6 drivers).
  Pre-test facts: PID G5.2 s1 FAIL x settle 6.0 s; PID p84b lem6 G5.5 h 0.503 vs 0.5 (PID is reference only, F-5).
  Before re-scoring G5.2/STEP_RP: decide the known amendment candidates (directive "Rules for changing a test").
  S428: P8.5.b DONE (results/p85_g2/SCORES.md: RATE 15/15, xy 7/7, z 3/4 + s2 INVALID xcheck 2.34 vs 1.5 dB,
  STEP_RP 0/6 overshoot 16 %, YAW 3/3). P8.5.c DONE (G4 18/18 both rows, cruise chatter stated limit). P8.5.d DONE (INDI G5.2/3M/3H/5 all pass both keys;
  G5.2 band change in both keys, D-AMEND-G52-XYBAND) results/p85_g5_indi). Next: P8.5.e PID scoring once loop.log shows all PID runs, then P8.5.f.
  S429 decided for P8.5.f: STEP_RP no amendment, NOT PASSED on overshoot (D-P85-STEPRP-NOAMEND, regression 5 -> 16 %
  goes in the v3-scope owner question); G2.ACCEL z NOT PASSED as written (D-AUTO-C-P85ACCELZ, add digest line).
  P8.5.e outputs: results/p85_g2_pid/SCORES.md (rate 400/800, accel xy/z) and results/p85_g5_pid/SCORES.md.
- Freeze D-FREEZE-8bd32ce9 (results/p82f3_freeze/README.md): pr/indi-control 8bd32ce9b5, binary
  /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 7dd93a74...0f06 (gain set F via 4040 defaults). Every P8.4/
  P8.5 run.json or README states this sha. /tmp is wiped at reboot: rebuild from pr/indi-control if missing.
- Digest line in QUESTIONS.md (S421): owner may prefer XY_VP 2.88 (D-FREEZE-F); then P8.5 re-flies on it.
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
