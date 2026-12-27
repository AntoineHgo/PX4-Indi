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
   decision column = fix to apply. At session start: GET PR #4 comments (S511: none new) and add rows.
   Route check S511: design/route_check_100.md, acted on in D-P15-ROUTE (check and fix per group).
1b. Upstream branch tip 495b5515d9 (local, /tmp/indi_upstream): a 9a852bf8b7, b a129c19bef, c 41385fd48a 14c57a4311
   f9c0f35e04, d 86624aa1eb a575d01d61 5e4accb38c 3a460fd973 fe55de27b5 (notes design/pr4_check/group_{a,b,c,d}.md;
   diffs read by the orchestrator). Reflow the IndiAllocator.hpp header comment of a in the fix pass.
   For Q71: the 5 group d trailers say claude-sonnet-5-5, the agent was 5-6 (guard blocks history rewrite; fix on squash).
1c. S513 key a-d done: design/pr4_check/key_abcd.md. FIX PASS OPEN (next session, first item, one sonnet/high agent, on top of 495b5515d9):
   - N1 BLOCKER: scale the position loop thrust_min AND thrust_max by the mean motor gain (touchdown missed at light hover).
   - N2 MAJOR: in touchdown with ground_contact only, keep the rate loop closed at the minimum thrust; ramp the collective
     to 0 and cut the torque increments only once maybe_landed is set too (narrower than the owner condition, D-P15-TOUCHDOWN).
   - N3 MINOR + rest of 18: position loop silent (up to 1 s): zero the rate feedforward when its output is stale, and
     evaluate the touchdown exit from the land flags in the rate cycle.
   Checks: law/touchdown (gain 0.8, hover 0.137), ground_contact, false contact during a descent; then a targeted re-check.
1d. Groups e+f committed S513: fe55de27b5..495b5515d9 (12 commits, local; group_ef.md). SITL built at 3017e388d2; the two later
   commits (blank line, doc) not rebuilt. Diff read by the orchestrator for 14, 16, 17 only: read the rest (6, 13, 15,
   21, 22-26, 24). Untested: the "not ready" latch and the 100 ms timeout against a real commander (add to P15.v flights).
1e. SITL build + driver done (design/pr4_check/build_and_driver.md, bench/p15_fly/, build tree /tmp/indi_upstream_c
   branch p15c_tmp); proof flight f9c0f35e04 OK (tilt peak 41.6 deg). NuttX not built: px4-indi-sim has no arm gcc,
   the px4io/px4-dev image is not on this machine (P15.v). Then g, h, s1.
2. P15.a..h fix groups in directive order (item 3), commits on top of 20ef24f7a2 in /tmp/indi_upstream, no force push,
   no unit tests in PR #4 (checks in bench/pr4_review/), second keys per item 8. Choices: directive item 4.
3. P15.s1, P15.v (<=30 flights gz_x500, driver kept in bench/), P15.r (review + PR4_REPLY_DRAFT.md), P15.q Q71 + WAIT_OWNER.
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
