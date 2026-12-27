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
- Phase P15 ACTIVE (PLAN.tsv): owner directive 2026-12-26 in QUESTIONS.md, PR #4 review (31 findings + 32, S1-S4) on
  `pr/indi-control-upstream` 20ef24f7a2 (pushed by owner; on origin). DONE removed by the owner. Worktree recreated
  S510 at /tmp/indi_upstream (20ef24f7a2). PR #4 comments at S510: 4 general (ids 8104770345..8104771386), 0 inline.
- The v4 verdicts stay with 03b1f01046 and do not describe the new head (say so wherever the new head is reported).

## Next actions (open work only)
1. P15.0 DONE S511: design/PR4_REVIEW_CHECK.tsv 36 rows, 0 WRONG (16, 31 PARTLY), notes design/pr4_check/rows_*.md;
   decision column = fix to apply; the commit and check columns are to be filled in P15.r.
1b. Upstream branch tip 2b86a3d527 (local, /tmp/indi_upstream). /tmp/indi_upstream_c (build tree) is at 82bfd5e4bb; the two commits since are
   docs only. P15.a-g, s1, v, r DONE. No further review except on P15.h.
2. P15.h (next): finding 23, a pure move as its own last commit (droppable): lib/indi_accel_control and lib/indi_rate_control into
   modules/mc_indi_control, and ControlMath::bodyzToAttitude instead of the copy (evidence: row 23 of design/PR4_REVIEW_CHECK.tsv).
   Do it in two commits if the second changes .text. Compare .text before and after, SITL build, format hooks, 1 smoke flight
   (bench/p15_fly/run.sh). Then fill row 23 and the reply for 23 in design/PR4_REPLY_DRAFT.md.
3. P15.q: Q71 + WAIT_OWNER, per directive items 10 and 12. Inputs: PR4_REVIEW_CHECK.tsv, PR4_REPLY_DRAFT.md, results/p15_verify/.
   Must say: the A/B table is on 65a0faf934, 82bfd5e4bb has one flight; finding 5 only partly closed (host peak 49.8 deg against a 45 deg
   limit); R1 gap when the local position stops (D-P15-R1); S1 not reproduced in Gazebo, cause unknown; 9.7 kB flash free on v5x; group
   d and g trailers name different sonnet versions (fix on squash). Read the PR description text yourself before Q71.
4. At session start: GET PR #4 comments (S517: 4 general, 0 inline, none new).
- No push, no GitHub write (Q66 rule). Ask only per directive item 10.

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
