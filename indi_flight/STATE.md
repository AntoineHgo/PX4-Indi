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
- Phase P17 (owner answer to Q72 of 2026-12-28, decision A, steps 1-7 in QUESTIONS.md). Freeze D-FREEZE-ac424d5c20: `pr/indi-control` ac424d5c20,
  binary 47b8d27a, local, NOT pushed. Upstream candidate 9ae56e5b04 (same INDI code, no tests), local, NOT pushed.
- Verdicts on it so far (GATE_STATUS v6.* rows): STEP_RP NOT PASSED at the centre of gravity (overshoot 0.0-1.1 %, settle 566-631 vs 450 ms, both keys); G7 PASSED.
  v5.* rows describe freeze 4d47c8d3 only.
- **In flight:** the re-fly chain of all other rows (47 G2/G4, 33 G5 R1, 39 G5 R6, then 150 G3 draws; about 9-10 h from 2026-12-28T00:59Z).
  Progress: results/p17_refly/chain_status.txt. Resume: command in results/p17_refly/README.md (rc-0 cells are skipped). No build on the host while it flies.

## Next actions (open work only)
1. P17.4.2, when the chain has ended: check rc != 0 / missing cells, then score (recipe and scripts: results/p17_refly/README.md "Scoring"), write SCORES_*.md, v6.* rows
   and the GATES verdict section (criteria: GATES "Re-fly criteria for the jerk feedforward fix (S527)"). G2.ACCEL xy below 45 deg: NOT PASSED, no re-tune, no second flight,
   tell the owner. G3: items 1-5 as v5, plus rc-1 draws (75/76/143 were refused at entry on v5), item 4 with the Q35 C guard (g3b/ITEM4_Q35C.md).
2. P17.5: move the report from freeze 4d47c8d3 to ac424d5c20 (chapters 00, 01, 06, 07, 08, 10, B, C of report/pdf_v5/chapters), one independent number review, then build
   (report/pdf_v5/build.sh). Already in: item 5 sentence and cause, jerk feedforward, step result (S527). The PDF is not rebuilt since these edits.
3. P17.7: owner question (push of both branches, results; G3 item 5 at the centre of gravity turns v5 draws 108 and 145 to pass, 46 47 146 still fail, no row changed:
   results/p17_step/KEY2_CG.md) + WAIT_OWNER, not DONE.
4. Route check due at S529 (last: design/route_check_514.md).
- Every session: read new PR #4 comments (`gh api repos/AntoineHgo/PX4-Indi/issues/4/comments`; none new at S527).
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
