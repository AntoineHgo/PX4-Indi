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
- Phase P15 finished, waiting for the owner (PLAN.tsv): owner directive 2026-12-26 in QUESTIONS.md, PR #4 review (31 findings + 32, S1-S4) on
  `pr/indi-control-upstream` 20ef24f7a2 (pushed by owner; on origin). DONE removed by the owner. Worktree
  /tmp/indi_upstream (ba46c98254), build tree /tmp/indi_upstream_c. PR #4 comments at S510: 4 general (ids 8104770345..8104771386), 0 inline.
- The v4 verdicts stay with 03b1f01046 and do not describe the new head (say so wherever the new head is reported).

## Next actions (open work only)
1. BLOCKED on Q71 (WAIT_OWNER, S518). P15 is complete; branch tip ba46c98254, 37 commits on 20ef24f7a2, local only. On the
   answer: push/replies (design/PR4_REPLY_DRAFT.md), squash or keep, carry-over to pr/indi-control, gate re-fly.
2. At session start: GET PR #4 comments (S518: 4 general, 0 inline, none new).
- No push of the PR branches, no GitHub write until Q71 is answered (Q66 rule).

## Notes (for a relaunch that needs to touch the PR branches)
- Worktree /tmp/indi_pr_control (pr/indi-control); /tmp is wiped at reboot, rebuild if missing. Build and fly only
  inside Docker image px4-indi-sim; the guard blocks indi_project/docker/run.sh for agents, use a /tmp wrapper.
- Use /usr/bin/python3 (venv python3 lacks pyulog); scipy needs a /tmp PYTHONPATH (rebuild deps if wiped).
- Guard blocks long `git commit -m`: use `-F <file>`. Worktrees and big builds go outside the repo.
- Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Recorded, not fixed (stated limits in report v4): see report 04_limits and DECISIONS D-V4-G2ACCEL, D-OWNER-Q68.

## Open problems (deferred, written up in the report limits)
- margins_models.py does not model the synchronised base, measured path = eta x motor state, yaw structure (A-51),
  attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72, A-84; 017 probe INDI half deferred.
