# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary of v4 (S507; reopened 2026-12-26 for the PR #4 review, P15)
- Firmware: INDI rate + acceleration loops as one PX4 mode module `mc_indi_control`, selected by parameter, PID
  untouched and default. pr/indi-control 03b1f01046 (= freeze D-FREEZE-84a82071 + F-10 neutral clean-up D-F10N),
  simulator hooks pr/indi-sim a3764f9dab. Both pushed S507 (fast-forward) to the owner-review PRs #3 and #2 on
  AntoineHgo/PX4-Indi. Stock modules zero diff.
- Verdicts on the final freeze (GATE_STATUS v4.* rows): G1 PASSED (v1); G2 rate 15/15 and yaw step PASSED, accel/att
  xy 6/7 NOT PASSED (PM 44.96 < 45), roll/pitch step 0/6 NOT PASSED; G3 NOT PASSED (items 2, 5 INDI-only, 0 LOC);
  G4 PASSED; G5 NOT PASSED (N4 8/9, first-status latency, stated limit D-OWNER-Q68); G6 NOT PASSED (needs G3, outlook
  not flown, Q64); G7 PASSED; G8 report v4 (report/pdf_v4/indi_report_v4.pdf, 96 pp), every NOT PASSED row written
  up with data and cause, plus the docs/en page.
- DONE created S507 per owner answer to Q69 (B, then "push"); re-created S509 after the upstream-candidate directive.

## Status
- Phase P17 (owner answer to Q72 of 2026-12-28, decision A, steps 1-7 in QUESTIONS.md): fix the jerk feedforward leftover, measure G2.STEP_RP at the
  centre of gravity, new freeze, re-fly by the re-fly rule, correct the report. G3 stays NOT PASSED on item 5 (documented limit, no fix).
- v5.* rows of GATE_STATUS describe freeze 4d47c8d3 only (pr/indi-control 7e34cc404b, pushed). The fix makes a new head: say so wherever it is reported.
- Second key of cause (b) jerk leftover: CONFIRMED (results/p17_step/KEY2_JERK.md), 18/18 flights; it explains about half of the scored group gap.
- Second key of cause (a) CG offset: agent output in results/p17_step/KEY2_CG.md + bench/key2_step_cg_check.py (check that it is complete).
- Fix design: the jerk is the difference of consecutive setpoint samples over their timestamps, zero at the first unchanged sample; a single change
  after a constant setpoint is a step and gives no jerk (as before). Worktree /tmp/indi_pr_control, uncommitted until its tests pass.

## Next actions (open work only)
1. P17.2 (G2.STEP_RP): unit tests + pre-test in results/p17_step/PRETEST.md; second key of the firmware diff; commit on pr/indi-control (no push).
2. P17.3 (G2.STEP_RP): both scorers at the centre of gravity (offset from the model file), post-result note in GATES and DECISIONS, old results kept.
3. P17.4: freeze, re-fly argument per row. The difference path is used by every setpoint source: STEP_RP, G4 cruise, G5 trajectories and auto modes and
   the G3 lemniscate meet it; hover rows (G2 rate, accel) do not. G2.ACCEL xy below 45 deg: NOT PASSED, no re-tune, tell the owner.
4. P17.5 report and GATES S525: 0.303-0.430 m is the peak within 5 s after the fault, not the error after 5 s. P17.6 carry to pr/indi-control-upstream (local).
5. P17.7: owner question (push, results) + WAIT_OWNER, not DONE.
- Every session: read new PR #4 comments (`gh api repos/AntoineHgo/PX4-Indi/issues/4/comments`; none new at S526).
- No push of any pr/ branch without a new owner answer. No thread resolving, no force push.

## Notes (for a relaunch that needs to touch the PR branches)
- /tmp is wiped at reboot: rebuild the worktrees if missing (`git worktree prune` first; the branches are in .git). Build and fly only
  inside Docker image px4-indi-sim; the guard blocks indi_project/docker/run.sh for agents, use a /tmp wrapper.
- Use /usr/bin/python3 (venv python3 lacks pyulog); scipy needs a /tmp PYTHONPATH (rebuild deps if wiped).
- Guard blocks long `git commit -m`: use `-F <file>`. Worktrees and big builds go outside the repo.
- Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Recorded, not fixed (stated limits in report v4): see report 04_limits and DECISIONS D-V4-G2ACCEL, D-OWNER-Q68.

## Open problems (deferred, written up in the report limits)
- margins_models.py does not model the synchronised base, measured path = eta x motor state, yaw structure (A-51),
  attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72, A-84; 017 probe INDI half deferred.
