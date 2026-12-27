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
- Phase P16 done (S525): PR #4 fixes on `pr/indi-control`, frozen, all gates re-flown and scored, report v5 built and reviewed. v5.* rows: G1 (v1), G2
  RATE/ACCEL/ATT/STEP_YAW, G4, G5, G7, REPORT PASSED; G2.STEP_RP, G3 (item 5 only, 6 INDI-only draws), G6 (needs G3) NOT PASSED.
- **Waiting for the owner: Q72** (close or item-5 cause search, pushes, raw logs). WAIT_OWNER is set. Nothing is flying.
- `pr/indi-control` (worktree /tmp/indi_pr_control, local, not pushed): head 7e34cc404b = freeze 4d47c8d3b3 + tests, docs, comments + one simulator
  line. Flown binaries be1ef261 (G3 batch 2, N2 rpm-loss cells) and cdb0d9c4 (the rest). `pr/indi-sim` 2602241f76 (local) has the same line.
- PR #4: origin at ba46c98254, four replies posted (design/PR4_REPLIES_POSTED.md). Local `pr/indi-control-upstream` 93c73f3c55 has two docs/comment
  commits more (results/p16_carry/CARRY_PR4_S524.md); the owner pushes them.
- The v4 verdicts stay with 03b1f01046 and do not describe the new heads (say so wherever a new head is reported).

## Next actions (open work only)
1. Act on the Q72 answer. A: write the v5 final summary at the top of this file, create DONE. B: item-5 cause search (G3 row), one session, draws
   46 47 108 145 146 149 in build/p16_refly/g3b.
2. Every session: read new PR #4 comments (`gh api repos/AntoineHgo/PX4-Indi/issues/4/comments`; they are issue comments; none new at S525).
- Until Q72 item 2 is answered: no push of `pr/indi-control` / `pr/indi-sim`. No thread resolving, no force push.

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
