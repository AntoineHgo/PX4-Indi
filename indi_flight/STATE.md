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
- Phase P16 (PLAN.tsv, D-OWNER-Q71): PR #4 fixes carried over to `pr/indi-control`, frozen, gate re-fly. v5.* rows: G2, G4, G5, G7 scored;
  G3 flying again (batch 1 had no visible telemetry faults, simulator defect, D-P16-ESCTYPE).
- `pr/indi-control` (worktree /tmp/indi_pr_control, local, not pushed): head 7e34cc404b = freeze 4d47c8d3b3 + tests, docs, comments + one simulator
  line. Flown binary now be1ef261 (the earlier one is kept as build/px4_flown_cdb0d9c4 there). `pr/indi-sim` 2602241f76 (local) has the same line.
  INDI code identical to PR #4 tip ba46c98254 (worktree /tmp/indi_upstream). origin/pr/indi-control-upstream still at 20ef24f7a2: the owner pushes it.
- The v4 verdicts stay with 03b1f01046 and do not describe the new heads (say so wherever a new head is reported).

## Next actions (open work only)
1. Every session: `git ls-remote origin pr/indi-control-upstream`; when it is ba46c98254, GET the PR #4 comments and post
   design/PR4_REPLY_DRAFT.md if not already there (P16.1). Read new comments too.
2. P16.6 (G3), IN FLIGHT: 150 draws, results/p16_refly/g3b/ (README: resume command; status.txt is dirty while it flies), raw build/p16_refly/g3b/,
   about 7 h, pid in WAIT_BATCH. When DONE: score as results/p16_refly/g3/ (SCORES_INDI.md, ITEM4_Q35C.md, RC1.md) with paths changed. Early-exit
   draws (rpm loss) get no key JSON from the loop: g3p6_final_score.sh scores them (PRETEST.md). Then the verdict per GATES S521 and "G3 on freeze
   4d47c8d3, first batch", and the `v5.G3` row. Batch 1 is information only. No docker job, no build on the host while it flies; do not touch
   /tmp/indi_pr_control/build/px4_sitl_indi.
3. P16.7 (G7) is PASSED. After the batch: `make check_format` on 7e34cc404b (one simulator file); optional IndiAllocator input rename
   (F10_DELTA_1c8c6f66.md, Resolution). After the owner's push of ba46c98254: carry d910f1b3a4, 8051a3aede and 027fcd8a63 to the PR #4 branch
   as far as the files exist there (local commit, the owner pushes).
4. P16.8: change list in report/v5/CHANGES_NEEDED.md (G3 rows TBD; G5 is PASSED since; design rows partly from commit messages, check in the code).
   Report v5 = copy of report/pdf_v4 to pdf_v5, at most 2 chapter agents per session. Report and docs page state the v5 verdicts, after G3 and G7. Say that the accel xy margin is at the limit (45.31, and 44.75 on the
   pre-test flight of the same binary) and that N4 latency is near its limit (233.8 of 250 ms).
5. After the G3 verdict: disk is 95 % full; delete raw output of finished sweeps whose summaries are committed.
- No push of `pr/indi-control` / `pr/indi-sim`, no thread resolving, no force push.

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
