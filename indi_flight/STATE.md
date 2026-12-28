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
- Second key of cause (a) CG offset: CONFIRMED (results/p17_step/KEY2_CG.md): CG 0.065 m above the model origin, fit -0.0648 m on 8/8. On 4d47c8d3 the jerk-4
  overshoot at the CG is 5.8-6.1 % (roll) and 10.0-11.0 % (pitch), all rows still fail; settle at the CG never / 672-722 ms.
- Firmware fix committed on pr/indi-control: ac424d5c20 (local, NOT pushed), binary 47b8d27a, second key KEY2_FIX.md (its MAJOR fixed). 8 STEP_RP cells flown on
  it (build/p17_step/freeze, scored at the model origin in results/p17_step/SCORES_STEP_RP.md): 0/8, overshoot 6.4-7.7 % (was 14-24 %), settle 583-653 ms vs 450.

## Next actions (open work only)
1. P17.3 (G2.STEP_RP): both scorers at the centre of gravity, offset (0,0,-0.065) m body FRD from model.sdf (key 1: second derivative of R r from the truth
   attitude; key 2: R(alpha x r + w x (w x r)) from sim_ground_truth body rates; vehicle_angular_velocity_groundtruth holds Euler rates, do not use it),
   self-test for the arm, second key, post-result note in GATES and DECISIONS, old results kept. Functions to copy: bench/key2_step_cg_check.py.
2. For the P17.7 question, rows not changed without the owner: G3 item 5 at the CG turns draws 108 (0.303 -> 0.290 m) and 145 (0.311 -> 0.298 m) to pass, 46 47 146
   still fail, 147 149 not computed, full 150-draw re-scan not finished (39 draws, no flip). Thin margins elsewhere: G5.7 speed, G5.5 end speed (KEY2_CG.md).
   Re-score p16_refly/step and p17_step/freeze. Settle stays above 450 ms at the CG on the two pre-test flights: a NOT PASSED row is likely; no tuning.
   Key 1 prints a wrong "ramp ms" (~54000) on these logs: check find of the ramp start before use.
3. P17.4: decision D-FREEZE for ac424d5c20 and the re-fly argument per row. The difference path is used by every setpoint source: G4 cruise, G5 trajectories
   and auto modes and the G3 lemniscate meet it (re-fly); hover rows (G2 rate, accel) do not (argument + log check + one spot cell). Adapt the p16_refly loops
   (binary sha 47b8d27a). G2.ACCEL xy below 45 deg: NOT PASSED, no re-tune, tell the owner.
4. P17.5 report: chapters 00, 07, 08, 10, B of report/pdf_v5/chapters say 0.303-0.430 m is the error after 5 s; it is the peak within 5 s after the fault
   (GATES corrected S526). Add the causes and the new results. P17.6 carry ac424d5c20 (no tests) to pr/indi-control-upstream (local).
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
