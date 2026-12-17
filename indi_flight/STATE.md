# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Summary
- Deliverable: INDI as PX4 flight mode `mc_indi_control`, stock stack zero diff; PRs #2 `pr/indi-sim`, #3
  `pr/indi-control` on owner's fork. Report v2 PDF (pre-tuning); v3 after G3 verdict (Q60 B). Sim only, one 5-inch quad.
- GATE_STATUS.tsv = v1 verdicts (history). History: JOURNAL.md (S429 summary, P8, P9.4-P9.7 in S455 line).

## Status
- S495: Q67 fix A' in progress (D-OWNER-Q67, D-Q67-IMPL: bridge commit on pr/indi-sim cherry-picked, no rebase).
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
- P12 C1-C7 all DONE and keyed (PLAN.tsv P12.*; evidence results/p12_pr3/*_IMPL.md, *_KEY2.md). PR head 24ca6854a8.
  Test build /tmp/indi_pr_control_build_s482, PYTHONPATH=/tmp/indi_pr_pydeps_s482.
- C8 = two separate commits (never mixed): C8N neutral (items 21, 33, 34, S1 + text-only key minors), C8B behaviour
  minors. Minors routed to C8 (file:line in the key files): C1_KEY2 1g, 5b, 6d, 7 (long lines); C2_KEY2 F2, F5, F7;
  C2F_KEY2 F1 (enter-path clamp), F3; C35_KEY2 M1-M4; C6_KEY2 MINOR-1 (hold unbounded, silent), -2 (reason 8 vs 6/7),
  -5 (request id repeats in lockstep), NITs; C7_KEY2 MINOR-2 (event text "previous values stay"); C7G: RATEMAX is an
  upper bound, C8 runs ALL unit suites.
- C8 DONE S490: C8N 15e226b631, C8B 98c8dd0cef + a967fe5a05, C8D f2a8c2d12f, C8E 6ff1fd6d0c (keyed C8_KEY2.md; C8E
  read by orchestrator). C9 docs 95a591312a = PR head (results/p12_pr3/C8E_C9_IMPL.md). A-83 closed ACCEPT.
  P12.PT DONE S491: PASS 8 steps (PT_S490.md; kill release 0.5 s at 15 m: INDI resumes, -6.1 m, settles 1.1 m low;
  GPS loss: commander Descend pre-empts INDI hold path, unexercised; x500 docs example flies). Binary sha 733fdd59
  (rebuild only in the runner container). P12.FZ DONE S492 (D-FREEZE-95a59131, results/p12_pr3/FREEZE_95a59131.md).
  P12.RF (PLAN.tsv): G2RATE/ACCEL/G4 PASSED S493; STEP DONE S494 (STEP_RP NOT PASSED 0/6, as ba446c3a); G5 DONE S494
  (v4.G5 PASSED: R1 33/33, R6 39/39 re-flown after params-file unit fix, N2 9/9 via rule B D-AUTO-B-N2DUP, A-85).
  G3 (D-OWNER-Q67): FW, K, PB, FZ done S495 -> D-FREEZE-84a82071 (pr/indi-control 84a820713c, binary 688d81b6).
  B150 scored S497 (both keys agree; scipy needs PYTHONPATH=/tmp/f1_pydeps:...): v4.G3 NOT PASSED (items 2: 9,
  5: 11 INDI-only; 0 LOC), GATES "G3 verdict, re-fly on freeze 84a82071". R3P.B scored S497 (R3P_SPOT.md): all pass limits, none within spread,
  G2.RATE cell INVALID -> D-R3P-PART3: re-fly G2/G4 47 + R1 33 + R6 39 on 688d81b6 sequential, chain
  results/p12_refly/r3f/chain.sh (README, chain_status.txt, <row>_status.txt; raw build/r3f_688d; resume = rerun).
  S498: first run died at the S497 session end after 2 flights; relaunched (pid 222908, partial cell 3 moved to
  build/r3f_688d/partial_s498). r3f/*_status.txt stay dirty while it flies. If it dies again at a session end,
  relaunch from a haiku agent and note the cause in ANOMALIES.
  P12.R4 report v4 (D-R4-SCOPE): plan report/v4/PLAN_V4.md section 3 tasks; tree report/pdf_v4 (build.sh, draft
  PDF gitignored until final). Tasks 1-4 done + A_parameters.tex (S498; CHANGES_V4.md lists unverified items;
  summary/intro/limits/appendices still carry v3 G3 numbers). Tasks 5, 6 DONE S499 (FIGS_G3_V4.md: g3_b150
  caption must say item-4 bars are raw, PID without Q35 C guard; APX_HISTORY_V4.md: `[R3F: pending]` placeholders).
  Task 7 DONE S499 (CH6_V4.md; ch 8 and C_traceability still carry v3 ba446c3a step text, fix in task 8/9).
  No ready-now report task left: WAIT_BATCH on the R3F chain (status file g2g4_status.txt; when g2g4 ends the
  chain moves to g5_status.txt/r6, so a 45-min stall wake-up just means re-check and re-mark). After CHAIN DONE: fly STEP_RP 6
  INDI cells on 688d81b6 (D-R4-SCOPE), score R3F + STEP_RP with 95a59131 recipes, then tasks 8-9.
  Then score with the 95a59131 recipes (g2g4/score_scripts, g5, r6 SCORES), GATES v4 rows. Then report v4. pr/indi-sim a3764f9dab unpushed; /tmp/indi_q67_test worktree
  + branch q67-wraptest left (submodule worktree not removable without --force). PYTHONUSERBASE=/tmp/c8n_userbase.
- SITL pre-test after C8 must exercise: C6 shell (entry, kill/re-arm, stop armed, pos loss), 4040 param diff old vs new
  head (C7 MINOR-3), C6 MINOR-4 (10 ms inactive rate seeds entry accel), C6 key (a) kill release with refused re-entry
  in the air (who flies?). Then freeze, re-fly (PR3_FIX_PLAN.md "Re-verification").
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
- margins_models.py does not model the C1 synchronised base (G2.RATE margins moved +4-9 deg PM on 95a59131).
- Unmodelled in margins_models.py: measured path = eta x motor state, yaw structure (A-51), attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72; 017 probe INDI half deferred.
