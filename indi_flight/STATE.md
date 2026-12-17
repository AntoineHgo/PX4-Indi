# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S506, written before the push; DONE follows the push)
- Firmware: INDI rate + acceleration loops as one PX4 mode module `mc_indi_control` (pr/indi-control 03b1f01046 =
  freeze 84a820713c + F-10 neutral clean-up, D-F10N), simulator hooks on pr/indi-sim a3764f9dab; stock modules zero diff.
- Verdicts on the final freeze (GATE_STATUS v4.*): G2 rate 15/15 and yaw step PASSED; accel/att xy 6/7 (PM 44.96 < 45)
  and roll/pitch step 0/6 NOT PASSED; G3 NOT PASSED (items 2, 5 INDI-only, 0 LOC); G4 PASSED; G5 NOT PASSED (N4 8/9,
  first-status latency); G6 NOT PASSED (needs G3, outlook not flown); G7 PASSED; G1 PASSED (v1); G8 report v4
  (report/pdf_v4/indi_report_v4.pdf, 96 pp) with every NOT PASSED row written up with data and cause.
- Open on the owner: push of both PR branches (Q69 follow-up). Then create DONE.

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
0. Q69 B done S506 (D-F10N, PLAN P12.F10N). WAITING OWNER on the push (Q69 follow-up): when pushed (or when told to
   push: `git push origin pr/indi-control pr/indi-sim`, fast-forward), create DONE. Below: done history for paths.
W. P12 (D-OWNER-Q66): PR #3 fixes C1-C9 per design/PR3_FIX_PLAN.md on pr/indi-control (worktree
   /tmp/indi_pr_control), coder briefs F-10. Order: C1 (spec D-PR3-C1) -> C1K -> C2 (spec D-PR3-C2) -> C2K -> P12.M pre-test + G2
   rate margins (one re-tune allowed, D-OWNER-Q66 q2) -> C3-C9 -> freeze -> re-fly -> report v4. Freeze ba446c3a and
   all flight results are invalidated by C1. No GitHub replies, thread resolving or push. PID vstep oddity: A-82.
   Report v3: report/pdf_v3/indi_report_v3.pdf (figures: report/v3/FIXES_FIGS_S480.md).
   Left in v3 as stated Unverified: MINOR 10 (08 chatter/logging-gap numbers), K=8.5 "highest gain" claim, 8 Hz peak.
   GATE_STATUS v3.* rows S477 (19 passed / 2 not passed / 1 not tested; GATES "G5 and N re-fly on freeze ba446c3a").
1. PR #2, #3 open: triage owner comments per design/pr_review/TRIAGE.tsv when they come.

## Tasks in flight
- S505: report v4 DONE (PDF committed, 96 pp, incl. G7 row). v4.G7 PASSED on 84a820713c (results/p12_g7/). WAITING
  OWNER on Q69 (push pr/indi-control 84a820713c + pr/indi-sim a3764f9dab to the fork PRs, then final summary + DONE;
  option B = F-10 neutral clean-up of 6 MINOR + 3 NIT first). On answer A: push (if asked), final summary at top of
  STATE, create DONE. PR #2/#3 no new comments since 12-15.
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
  Freeze D-FREEZE-84a82071 (pr/indi-control 84a820713c, binary 688d81b6). v4.G3 NOT PASSED (GATE_STATUS).
  R3F chain (D-R3P-PART3) DONE S500: raw build/r3f_688d/{g2g4,g5,r6}, status results/p12_refly/r3f/*_status.txt.
  S500 scored (r3f/SCORES_*.md): G2.ACCEL NOT PASSED (D-V4-G2ACCEL), G4 + STEP_YAW PASSED, R1 33/33; GATE_STATUS v4.*.
  S501: v4.G2.RATE PASSED 15/15 (rule-C re-fly, REFLY_PITCH400_S1.md); GATES section "G2/G4/G5 re-fly on freeze
  84a82071" written. v4.G5 NOT PASSED S504 (Q68 B, inconclusive cause). A-84: close or keep as stated limit at next edit.
  Report v4 tasks 8-9 DONE except the G5/N4 text (see S503 line above).
  scipy needs PYTHONPATH=/tmp/f1_pydeps:...; PYTHONUSERBASE=/tmp/c8n_userbase.
  pr/indi-sim a3764f9dab unpushed; /tmp/indi_q67_test worktree + branch q67-wraptest left.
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
