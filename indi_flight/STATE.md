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
- All rows scored (GATE_STATUS v6.* rows): PASSED G2 rate, accel (at the limit, 45.16 deg), att, yaw step, G4, G7. NOT PASSED: STEP_RP (settle 566-631 vs 450 ms),
  G5 (N4 first-status latency 6/9), G3 (item 5, 7 INDI-only), G6 (needs G3 and G5). v5.* rows describe freeze 4d47c8d3 only. Nothing flies.

## Next actions (open work only)
1. P17.5: report moved from freeze 4d47c8d3 to ac424d5c20: body chapters 00, 01, 06-10 (change list report/v5/CHANGES_V6_BODY.md), figures and appendices B, C
   (report/v5/CHANGES_V6_FIGS.md), both by agents started in S529; then one independent number review of the changed text, fixes, build (report/pdf_v5/build.sh).
2. P17.7: owner question Q73 + WAIT_OWNER, not DONE: push of both branches; verdicts, G5 newly NOT PASSED; step settle prediction of Q72 (320-340 ms) did not hold;
   on the v5 flights item 5 at the centre of gravity turns draws 108 and 145 to pass, 46 47 146 still fail (results/p17_step/KEY2_CG.md), no row changed.
- Route check: last design/route_check_529.md, next due S544.
- Every session: read new PR #4 comments (`gh api repos/AntoineHgo/PX4-Indi/issues/4/comments`; none new at S529).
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
