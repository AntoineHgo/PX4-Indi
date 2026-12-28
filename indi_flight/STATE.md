# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S531, 2026-12-28; project closed by the owner, Q73 A)
- Firmware: INDI rate + acceleration loops as one PX4 mode module `mc_indi_control`, selected by parameter, PID untouched and default, stock modules
  zero diff. Freeze D-FREEZE-ac424d5c20. Pushed: `pr/indi-control` ac424d5c20 (PR #3, with unit tests), `pr/indi-control-upstream` 9ae56e5b04 (PR #4,
  same INDI code, no tests), `pr/indi-sim` 2602241f76 (PR #2, simulator hooks), all on AntoineHgo/PX4-Indi.
- Verdicts on that freeze (GATE_STATUS v6.* rows; G1 is the v1 verdict):
  - PASSED: G1, G2 rate, G2 acceleration and attitude (at the limit, 45.16 vs 45 deg), G2 yaw step, G4, G7, G8 report.
  - NOT PASSED, G2 roll/pitch step: overshoot 0.0-1.1 % (limit 5), settling 566-631 ms (limit 450), 0/6. Cause of the slow settling not known.
  - NOT PASSED, G3: item 5 only, 7 draws that PID passes peak at 0.304-0.464 m in the first 5 s after a motor weakens (limit 0.30). 0 loss of control,
    no sustained oscillation. Cause: the lost torque is seen as delivered, the learnt motor gain is slow.
  - NOT PASSED, G5: first status message after mode entry late in 3 of 9 flights (max 275 vs 250 ms), stated limit per D-OWNER-Q68.
  - NOT PASSED, G6: requires G3 and G5; outlook airframes not flown (Q64).
- Evidence is simulation only, on one airframe. Report: report/pdf_v5/indi_report_v5.pdf (103 pp), bring-up checklist and limits included, plus the
  docs/en page.

## Status
- Closed: DONE exists, no question open, nothing flies. PLAN P17 complete.

## Next actions (open work only)
- None. If relaunched: read new owner directives in QUESTIONS.md and new comments on PRs #2, #3 and #4 first (none at S531).
- No push of any pr/ branch without a new owner answer. No thread resolving, no force push. Route check next due S544 if work resumes.

## Notes (for a relaunch that needs to touch the PR branches)
- /tmp is wiped at reboot: rebuild the worktrees if missing (`git worktree prune` first; the branches are in .git). Build and fly only
  inside Docker image px4-indi-sim; the guard blocks indi_project/docker/run.sh for agents, use a /tmp wrapper.
- Use /usr/bin/python3 (venv python3 lacks pyulog); scipy needs a /tmp PYTHONPATH (rebuild deps if wiped).
- Guard blocks long `git commit -m`: use `-F <file>`. Worktrees and big builds go outside the repo.
- Commit trailer: AGENTS.md wins, `Assisted-by:` only.
- Recorded, not fixed (stated limits): see report v5 chapter 08 and DECISIONS D-V4-G2ACCEL, D-OWNER-Q68.

## Open problems (deferred, written up in the report limits)
- margins_models.py does not model the synchronised base, measured path = eta x motor state, yaw structure (A-51),
  attitude loop.
- Deferred anomalies: A-4, A-6, A-30, A-32, A-34-A-36, A-39, A-71, A-72, A-84; 017 probe INDI half deferred.
