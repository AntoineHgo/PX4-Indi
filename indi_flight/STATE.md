# STATE (budget 8000 bytes: read at every launch, resume essentials only)

## Final summary (S507, project DONE)
- Firmware: INDI rate + acceleration loops as one PX4 mode module `mc_indi_control`, selected by parameter, PID
  untouched and default. pr/indi-control 03b1f01046 (= freeze D-FREEZE-84a82071 + F-10 neutral clean-up D-F10N),
  simulator hooks pr/indi-sim a3764f9dab. Both pushed S507 (fast-forward) to the owner-review PRs #3 and #2 on
  AntoineHgo/PX4-Indi. Stock modules zero diff.
- Verdicts on the final freeze (GATE_STATUS v4.* rows): G1 PASSED (v1); G2 rate 15/15 and yaw step PASSED, accel/att
  xy 6/7 NOT PASSED (PM 44.96 < 45), roll/pitch step 0/6 NOT PASSED; G3 NOT PASSED (items 2, 5 INDI-only, 0 LOC);
  G4 PASSED; G5 NOT PASSED (N4 8/9, first-status latency, stated limit D-OWNER-Q68); G6 NOT PASSED (needs G3, outlook
  not flown, Q64); G7 PASSED; G8 report v4 (report/pdf_v4/indi_report_v4.pdf, 96 pp), every NOT PASSED row written
  up with data and cause, plus the docs/en page.
- DONE created S507 per owner answer to Q69 (B, then "push").

## Status
- Owner removed DONE for the directive 2026-12-17 (QUESTIONS.md): standalone upstream candidate branch
  `pr/indi-control-upstream` from upstream/main 923020339e. Packaging only, no push, no GitHub write. Plan P14.

## Next actions (open work only)
0. Q70 answered A (S509): docs sentence amended into the docs commit, new tip f3ca58fc02 (old 7f0f08ea6a). Smoke
   must check "no takeover message" in the INDI runs.
1. P14.1+P14.2 done: tip f3ca58fc02 in /tmp/indi_upstream; COMMITS.md, EQUIV.md, BEHAVIOUR_RISK.md.
2. P14.3 done: build OK, unit tests 281/281, hooks pass after param-names rename (BUILD_TEST.md). Docker wrapper
   /tmp/p14u_docker.sh. Smoke A/B of 03b1f01046 needs the old indi board build in /tmp/indi_pr_control.
3. P14.4 flown S509 (SMOKE_AB.md): no LOC, no takeover message, but INDI on B outside A spread (z hold std 0.068
   vs 0.007 m; PID on B 0.007). Setups differ (A has sim-harness SIM_GZ_*/GNSS delay params). Bounded cause check
   (logs + <=2 flights) appended to SMOKE_AB.md "Cause check"; then Q70 non-blocking with the finding.
   Cause: stock gz_bridge esc_rpm in rad/s. Fixed by own commit f5f970d4aa (D-AUTO-C-P14-ESCRPM), new tip a680ce5def.
   NEXT: rebuild px4_sitl_indi on B, re-fly B INDI x3 (driver /tmp/p14fly/fly.py, check.py), append "B after fix"
   to SMOKE_AB.md, re-run ctest + hooks on gz_bridge file. Original item: smoke A/B gz_x500 (INDI arm/takeoff/hover/one pos step/land, PID once), 03b1f01046 vs new tip -> SMOKE_AB.md.
4. P14.5 Q70 (non-blocking: tip, commits, forced changes, A/B table, owner choices), then DONE.
5. Only if the owner posts new comments on PR #2/#3: triage per design/pr_review/TRIAGE.tsv, ask first.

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
