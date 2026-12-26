# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

Q66 and Q65 closed S482 (answers in DECISIONS D-OWNER-Q66 and JOURNAL S482). Still in force from Q66: no GitHub
replies, no thread resolving, no push.

## Owner directive (2026-12-26): work on the PR #4 review findings (act on it at the next launch)
Why: PR #4 (`pr/indi-control-upstream` 20ef24f7a2 -> fork `main` 923020339e) got a review on 2026-12-26: 31 numbered
findings (2 BLOCKER, 7 MAJOR, 22 MINOR) in four general comments. The owner asked: "Setup the orchestrator of
indi_flight project to take into account the comments in the PR and work on it." The owner's session wrote the items
below; those marked (default) are its choices, not the owner's words: follow them, and list them in Q71.

Sources: design/PR4_REVIEW_2026-12-26.md (text as posted, links inside; same as
`gh api repos/AntoineHgo/PX4-Indi/issues/4/comments`), and bench/pr4_review/ (programs behind the numbers, README maps
them to the findings). Six more items:
- **32**: the owner's own unsubmitted draft comment on `msg/IndiControlStatus.msg` line 2, "No white space between
  variable and comment". The uORB standard wants one space there, not tab alignment (docs/en/uorb/uorb_documentation.md).
- **S1** K = 20 with echoed rpm at 250 Hz ends in a saturated descent in the review's simulation, cause unknown.
  **S2** the PR description overstates what INDI flew. **S3** gyro notch delay not documented in `MC_INDI_ERPM_DLY`.
  **S4** no entry in docs/en/releases/main.md. (All in the first comment.)
- New comments on PR #4: read them at the start of each session (GET only) and add them to the table of item 2.

1. **Scope.** This is the go-ahead to change firmware, message, docs and board on `pr/indi-control-upstream`; it lifts
   "ask first" in STATE and the freeze rule for that branch only. Leave `pr/indi-control`, `pr/indi-sim`, PRs #2/#3 and
   the base 923020339e alone. No new features, no change of the default gains. The v4 verdicts stay with 03b1f01046
   and do not describe the new head: write that wherever the new head is reported.
2. **Check first, then fix, no checkpoint in between.** Verify each finding against the code (CONFIRMED, PARTLY or
   WRONG, with file:line and a program or SITL probe where cheap) in design/PR4_REVIEW_CHECK.tsv: finding, severity,
   verdict, evidence, decision, commit, check. The review can be wrong; 2, 7, 13 to 16 were only read, not run. Do not
   fix a WRONG finding, say why.
3. **Order (default).** (a) 1 + 4; (b) 2 + 3 + 30; (c) 5, 18, 19, 20; (d) 7, 8, 10, 11, 12; (e) 6, 13 to 17;
   (f) 21, 22, 24 to 26, 32; (g) docs and board 9, 27 to 29, 31, S3, S4; (h) 23 last, a pure move in its own commit
   so that it can be dropped.
4. **Choices (default)** where a comment leaves one, or meets an older decision:
   - 1: the zero base replaces the base of D-PR3-C1 and D-PR3-C2F in the allocation. The unsaturated command must
     stay the same (`law/unsaturated_sync`), and the latch cases of D-PR3-C2 must still pass.
   - 2 + 3: the owner decision of 2026-12-14 (zero the increments while landed or in ground contact) is narrowed, not dropped:
     `ground_contact` counts only together with the mode's own evidence of a commanded descent; `landed` alone still
     cuts. The collective may go to 0 only on that same condition, as a ramp, and comes back at once if contact is
     lost or a climb is commanded. A false trigger here cuts thrust in flight, so test that case explicitly.
   - 6: remove the parameter. 14: stay "not ready" until the user selects another mode. 21: read the stock `MC_REF_*`.
   - 8: base readiness on "in use as measured", and document the minimum rate and the drivers without `actuator_function`.
   - S1: reproduce in Gazebo first, then at most one session on the cause. No structural fix found: state the highest
     K shown to work and correct the tuning advice in indi.md.
5. **Commits.** Recreate the worktree in /tmp (all /tmp worktrees are gone: `git worktree prune`, then `git worktree
   add`). Add new commits on top of 20ef24f7a2, one per group or finding, each one building; do not rewrite the 8
   existing commits (the branch is on origin, a force push is blocked). Conventional commits, `Assisted-by:` trailer only,
   `make format`, docs/en only, navigation terminology and .github/instructions as AGENTS.md says.
6. **No unit tests in PR #4** (owner, 2026-12-19). Each behaviour fix still needs a check that fails before and passes
   after: extend bench/pr4_review/ or run the tests of `pr/indi-control` against the branch locally.
7. **Verification**, in the px4-indi-sim Docker image, at most about 30 flights on `gz_x500` (default), 20ef24f7a2
   against the new head: the smoke of results/p14_upstream/SMOKE_AB.md (3 repeats each, no LOC, metrics within the old
   head's spread or explained); a large yaw step with a roll disturbance (1); touchdown and stay on the ground in INDI, no
   Return, no climb, disarm (2, 3); a cruise entry above the tilt limit (5); rpm loss (14, 28); K = 20 (S1). Also build
   the default SITL board and one NuttX board with the module, and run upstream's format hooks. The old driver
   /tmp/p14fly is gone: keep the new one in bench/. A scenario that cannot be flown is reported as not flown.
8. **Reviews.** One second key each for groups (a), (b), (c) and for 7 and 10 in (d); at the end one technical reviewer on
   20ef24f7a2..HEAD, one fix pass, a targeted re-check of BLOCKER/MAJOR only.
9. **Progress.** Add phase P15 to PLAN.tsv (check table, groups a to h, S1, verification, final review, Q71), with
   `commit:SHA@pr/indi-control-upstream` and `file:` evidence.
10. **Ask only** (blocking question + WAIT_OWNER) if a fix needs a gain change or a new feature, contradicts another
    owner decision not named in item 4, or makes the smoke clearly worse. Carry on with the other groups first.
11. **No push and no GitHub write** (rule from Q66): no reply, no thread resolving, no edit of the PR description.
    Leave the owner's draft review alone. Prepare the texts in design/PR4_REPLY_DRAFT.md: one short reply per finding
    (fixed in which commit, or why not) and the corrected PR description (S2).
12. **End.** Q71 (blocking): finding table with verdict and commit, before/after table of the flights, what was not
    done, every default taken from items 3 to 7, and the owner's choices: push the branch (fast-forward) and post the
    replies; keep the fix commits or squash into the 8; carry the fixes over to `pr/indi-control` (#3); re-fly gates
    on the new head, with a cost estimate. Then WAIT_OWNER, not DONE.

## Q70 (S509, 2026-12-17): upstream candidate branch ready (directive 2026-12-17 item 6). NOT blocking.
Branch `pr/indi-control-upstream`, local only in /tmp/indi_upstream (not pushed), tip a680ce5def on upstream/main 923020339e:
f5f970d4aa..a680ce5def preceded by a0a8946c60. Commits: fix(gz_bridge) esc_status counter; fix(gz_bridge) esc_rpm in rpm (new,
D-AUTO-C-P14-ESCRPM); feat(msg) IndiControlStatus + enum; feat(indi_rate_control); feat(indi_accel_control); feat(mc_indi_control);
feat(boards) px4_sitl_indi; docs(indi) (with your Q70 A sentence on MAN_OVERRIDE_SPD). Backup of the previous tip: branch p14u_backup_f3ca58fc02.
Forced changes vs 03b1f01046 (results/p14_upstream/EQUIV.md): gz_bridge counter fix rebased without the harness members; 30 param members
renamed for upstream's param-names hook (neutral); stick override now applies (your answer A). Found by the smoke: stock gz_bridge writes
rad/s into esc_rpm ([rpm]); on 03b1f01046 the conversion was inside the dropped sim-harness commit; INDI saw rotor speed 9.55x low (2 Hz
collective oscillation, z std 0.068 m). Fixed as its own commit under rule C (precedent: the counter fix you kept).
Checks: SITL build OK, unit tests 281/281 and hooks pass (before the rpm commit; the rpm commit only touches gz_bridge, rebuilt, astyle clean).
Smoke A/B gz_x500 (results/p14_upstream/SMOKE_AB.md), 3 repeats each, no LOC, 0 takeover messages:
| metric | A 03b1f01046 | A with B setup | B a680ce5def |
| step overshoot % | 5.4 | 9.4 | 8.5 |  rise 90 % s | 1.04 | 1.16 | 1.18 |  settle 5 % s | 2.49 | 2.32 | 2.24 |  hold z std m | 0.007 | 0.010 | 0.008 |
B is outside A's (narrow) repeat spread on most metrics; matching A's estimator/sim params to B (GNSS delay 110 -> 0, GNSS_CHECK,
IMU_GYRO_FFT_SNR) moves A to B, so the gap is the setup, not the rebase (0.9 pp overshoot left, not separated). PID on B flies normally.
Your next choices: (1) push pr/indi-control-upstream to origin; (2) open a draft upstream PR; (3) split the two gz_bridge fixes into their
own upstream PR first (recommended: they are stock bugs, independent of INDI). Meanwhile: DONE created, nothing else pending.


Owner 2026-12-18 (via Remote Control): "push the branch". Done from the owner's Remote Control session: pr/indi-control-upstream a680ce5def pushed to origin as a new branch (no force, no PR opened).

## Owner directive (2026-12-17): standalone upstream candidate of the control PR (act on it at the next launch)
Why: the owner wants a version of `pr/indi-control` that PX4 reviewers could take: on current upstream `main`, with
no dependency on `pr/indi-sim`, in a few logical commits. Packaging only: no new feature, no tuning, no gate
re-score. The v4 verdicts stay attached to 03b1f01046; this is not a new freeze.

1. **Base.** Create the new branch `pr/indi-control-upstream` from `upstream/main` at 923020339e (fetched
   2026-12-17; do not move to a newer base without asking). Work in a worktree outside the repo (/tmp). Leave
   `pr/indi-control`, `pr/indi-sim` and PRs #2/#3 untouched.
2. **Standalone content.** Take what `pr/indi-sim...pr/indi-control` (03b1f01046) adds, minus the sim harness:
   - keep: `msg/IndiControlStatus.msg` and its msg/CMakeLists line, `src/lib/indi_rate_control`,
     `src/lib/indi_accel_control`, `src/modules/mc_indi_control` (params, Kconfig, unit tests), events enums,
     `rc.mc_apps` start, `logged_topics.cpp`, `test.px4board` line, docs/en (page, index, SUMMARY);
   - keep the `gz_bridge` esc_status counter fix (2504b1d44a) as its own first commit, `fix(gz_bridge): ...`: it is a
     stock bug fix the measured-rotor path needs in SITL;
   - board: `indi.px4board` comes from the sim PR. Follow the upstream RAPTOR precedent
     (`boards/px4/sitl/raptor.px4board`): a `boards/px4/sitl/indi.px4board` that is the upstream SITL board plus
     `CONFIG_MODULES_MC_INDI_CONTROL=y`, with no sim-harness options (no scenario player);
   - drop: everything else from `pr/indi-sim` (scenario player, SimGroundTruth / SimScheduleApplied, gz_bridge fault
     and schedule params, server.config, the 4040 airframe and its MC_INDI_* lines, the rcS hook). Any docs text that
     points to 4040, the scenario player or sim-only params is rewritten for `gz_x500` with the module defaults
     (already x500 since f9875a4e85).
3. **Commits.** About 5-8 conventional commits, ordered so each one builds, e.g. gz_bridge fix; msg + events;
   indi_rate_control lib + tests; indi_accel_control lib + tests; mc_indi_control module + params + startup +
   logging + tests; board; docs. No fix-up history. One consistent trailer on every commit:
   `Assisted-by: Claude Code (claude-opus-5-5)` (AGENTS.md: no Co-Authored-By naming an AI).
4. **Equivalence check (required).** `git diff 03b1f01046 pr/indi-control-upstream` restricted to the kept paths
   must be empty except for changes the rebase forces (upstream API, build or style changes since 2026-11-13). List
   each forced change with its reason. **If a forced change alters behaviour** (upstream changed the semantics of a
   topic, a parameter or a library the module uses), stop: write Q70 with the options and create WAIT_OWNER.
5. **Verification, in the px4-indi-sim Docker image:** build the INDI SITL board and the unit tests (all pass);
   run upstream main's format/style check on the changed files (upstream moved its file checks to pre-commit hooks
   on 2026-12-17, #30030: use whatever main now provides); then a small SITL smoke A/B on `gz_x500`, same few cells
   on 03b1f01046 and on the new branch (INDI: arm, takeoff, hover, one position step, land; PID once as a sanity
   check), no LOC, metrics within seed spread. Keep it bounded (about 10 flights), with one reviewer pass at most.
6. **No push, no PR, no GitHub write** (Q66 rule still holds). At the end write Q70 (non-blocking): branch tip,
   commit list, forced changes, smoke A/B table, and the owner's next choices (push the branch to origin, open a
   draft upstream PR, split the gz_bridge fix into its own PR). Then create DONE.


## Owner directive (2026-12-14, later): PR #3 review, act on it after P10 (act on it at the next launch)
Why: the owner reviewed PR #3 (`pr/indi-control` at c797ef03d4) and posted it on GitHub: 35 inline comments plus a
summary (2 BLOCKER, 15 MAJOR, 14 MINOR, 6 NIT): https://github.com/AntoineHgo/PX4-Indi/pull/3#pullrequestreview-6340432546
Full text (path, line, body of each comment, plus the summary): design/PR3_REVIEW_2026-12-14.json. Read that file;
`gh api repos/AntoineHgo/PX4-Indi/pulls/3/comments` gives the same comments.
1. **Order.** Finish the figures directive below through P10.7 (Q65) as planned. Then do NOT create DONE: start
   this directive. This directive lifts "do not rework PR branches" from STATE for the review work only.
2. **Owner decisions already made** (they are in the comments; do not ask again):
   - Base state: filter each motor's measured state through the same delay and H filter as a_f, and use that as the
     base. This is the BLOCKER.
   - Allocator: use the stock priority roll/pitch > thrust > yaw, and let the collective drop below the measured
     value. Clamp the base into [0, gain] (the latch BLOCKER). Add a thrust ceiling (reuse MPC_THR_MAX) and an xy
     margin.
   - Takeover: send setpoint_config only after enterMode() succeeds, and check the entry bounds in enterMode().
   - Configuration: latch the geometry and gains at entry. Never publish an invalid allocation.
   - Refuse `stop` while armed and active.
   - Landed: publish vehicle_thrust_setpoint while active, and zero the increments while landed or in ground
     contact.
   - Not-ready reporting: through the arming_check_reply events, with an events enum.
   - Parameters: G1/G2 defaults for x500, with the 5-inch values moved into the 4040 airframe. Reuse the stock
     vehicle limits, MPC_THR_MIN/MAX and hover_thrust_estimate. Keep the MC_INDI_* gains, including separate
     attitude P.
   - Docs: remove the parameter tables. Keep the px4_sitl_indi board and document the exact x500 parameters.
   - Stale-rpm bridge: use the allocator's actuator model.
   - Remove the dead API.
   - indi_control_status stays in the debug log profile.
   - Re-entry gains: no change.
3. **Check first.** Verify every comment and every summary item against the code on the current `pr/indi-control`
   head, by tracing the code (no rubber-stamping). Classify each as CONFIRMED, PARTLY or WRONG, with evidence
   (file:line, and a unit test or a SITL probe where cheap). Record the result in design/PR3_REVIEW_CHECK.tsv.
4. **Plan.** Group the confirmed fixes into commits on `pr/indi-control`, and say for each group which ones change
   the control law or the defaults: the base-state sync, the allocator priority and collective, the landed
   handling, and the defaults all invalidate freeze ba446c3a and the flight results. For each group give the
   re-verification it needs: unit tests, the SITL pre-test, and which gates to re-fly. Estimate the cost against
   USAGE_TARGETS.
5. **Checkpoint.** Ask Q66 (blocking): the classification summary, every WRONG or PARTLY comment with its
   evidence, the fix plan, the re-test plan and the cost. Then create WAIT_OWNER and stop. Write no code on the PR
   branches before the owner answers.
6. Do not reply on GitHub, resolve threads or push. Review economy as in the PDF directive item 8.

## Owner directive (2026-12-14): more figures in report v3 (act on it at the next launch)
Why: the report has too few figures to show the results. The owner is waiting for PR reviews; use that time for this.
1. **Goal.** Add about 15 new figures that present the results clearly. Each figure must answer a question a reader
   has about INDI vs PID; no filler figures.
2. **Figures wanted (examples, not a closed list):**
   - xyz trajectories over several seeds, INDI and PID on the same axes or side by side: the mean position over time
     and the spread across seeds (e.g. a band of +/- 1 std or min-max), for each axis.
   - nominal vs disturbed runs of the same scenario (e.g. no wind vs gust), for both stacks, so the reader sees how
     much each stack degrades.
   - more RMS comparisons: tracking error per axis and per scenario, INDI vs PID, with the seed spread shown.
   - anything else that makes a gate result easier to understand (e.g. error distributions, attitude/rate tracking).
3. **Data.** Reuse existing logs where they fit. You may run new simulations to get what is missing. Fly on the
   final freeze ba446c3a (firmware and parameters unchanged, no tuning). Use the same scenarios, wind models and
   seeds as the gates where possible, with enough seeds to show variability (state the count on each figure).
   New flights are for figures only: they do not change any gate verdict. If a new flight contradicts a reported
   result, record it in ANOMALIES and ask the owner; do not edit the verdict.
4. **Report.** Put the figures into the v3 report where they belong (results chapters), each with a caption that
   says what is plotted, the stack, the scenario, the seed count and the take-away in one sentence. Rebuild the
   PDF. Keep the figure scripts under bench/ with a self-test, as for the earlier v3 figures.
5. **Review economy** (same as the PDF directive item 8): one technical review of the new figures, one fix pass,
   targeted re-check of BLOCKER/MAJOR only.
6. **Budget.** Follow USAGE_TARGETS. If the simulation runs needed look larger than about 2 sessions, say so in a
   short non-blocking note here and keep going with the most useful figures first.
7. **When done.** Short Q65 checkpoint listing the new figures (one line each), then create DONE.

## Owner directive (2026-12-13): owner approval before writing report v3 (act on it at the next launch)
P9.9 (report v3) is gated on an explicit owner approval. Until that approval is written here:
1. Do not write report v3: no chapter text, figures, tables or PDF under report/v3/ (report/v3/OUTLINE.md stays as is).
2. Carry on with P9.8.R as planned (score R1, then R2-R4, R5 optional), plus anything else that is not v3 writing.
3. When P9.8.R is done (or when v3 writing is the only work left), ask a blocking checkpoint question: the results
   that go into v3 (G3 verdict, R1-R5 outcomes), the proposed v3 scope and chapter plan, and the estimated cost.
   Then create indi_flight/WAIT_OWNER and stop. Start v3 only after the owner answers that question.

## Owner directive (2026-12-05): more orchestrator autonomy on recurring issue types (act on it at the next launch)
Why: P6 asks about twice as many questions per session as v1, mostly of the same few kinds (both stacks fail the
same limit; a v1 scorer that does not fit the INDI mode). Those kinds now have standing answers. This directive
amends MISSION.md "Questions to the owner" (the PID sentence and "any change to a gate after its first test")
where they differ. Record each use as DECISIONS `D-AUTO-<rule>-<row>`, citing this directive.
1. **Rule A, shared failure.** When a gate row fails a limit and the PID reference, same scenario, seed, injector and
   binary, also fails that limit on the same cell, do not ask. Keep the limit, close the row NOT PASSED, and put the
   PID value next to the INDI value (F-5 unchanged: PID is never a pass condition, and the limit is never relaxed).
   Before closing: the INDI numbers are second-keyed, and the PID cell is flown and scored with the same scorer. No
   cause search beyond what the scope rule (owner note 2026-11-21) allows. The report says "fails in both stacks".
   Exception, still ask: INDI is clearly worse than PID (more than 2x the PID margin to the limit) on a safety row
   (G5.9, G5.11, N1-N5).
2. **Rule B, scorer conformance.** You may change a scorer without asking when the change only (i) makes it apply
   the GATES text it claims to implement (the scorer is stricter or looser than the text), or (ii) fits a v1 scorer
   to the INDI mode: it adds nav_state 23 or the INDI status fields, or it replaces a stock topic the mode does not
   publish with an equivalent metric that is already defined and keyed elsewhere in GATES (e.g. the N1 truth-tilt
   jump), or (iii) skips a validity condition for the edges or cells where it cannot hold by construction, with
   those edges reported. Guardrails: limits and pass thresholds unchanged; second key reviews the diff plus a
   synthetic self-test; re-score existing logs first, re-fly only if needed; GATES gets a dated "Scorer
   conformance" note per change. Anything else that changes what a row measures still goes to the owner.
3. **Rule C, precedent.** When a new issue is the same kind as one the owner already answered (same mechanism, same
   kind of option chosen), apply that answer and cite it (e.g. "per D-OWNER-Q43"). If you are unsure it is the
   same kind, ask, and say which precedent you considered and why it may not apply.
4. **Still ask** (unchanged): firmware changes after the freeze (including a parameter value), new firmware
   features, limit changes, dropping a row or factor, a step back of more than about 3 sessions, and options
   that turn a FAIL or INVALID into a PASS other than through rule B.
5. **Owner digest.** Under the heading "## Decided under the 2026-12-05 directive" in this file, keep one line per
   use: rule, row, verdict, DECISIONS id. Non-blocking: the owner reads it at their own pace and may overturn an
   entry, and the row then reopens. Move the lines to JOURNAL.md once the owner has marked them seen.
Item 6 (Q51-Q54) and the Q49/Q50 closures: QUESTIONS_ARCHIVE.md, "Moved (2026-12-13 trim)".


## Decided under the 2026-12-05 directive
- Rule C, P14 upstream branch: stock gz_bridge esc_rpm in rad/s -> own fix commit (precedent: counter fix, directive 2026-12-17 item 2). D-AUTO-C-P14-ESCRPM.
- Rule C, v4.G2.RATE pitch_400hz_s1 (R3F, freeze 84a82071): key-1 INVALID from a 102 ms logger dropout -> re-fly the cell and count it, per D-OWNER-Q63 q1. D-AUTO-C-G2RATE-P400S1.

## Standing rules from the owner directive 2026-12-08 (steps 0-5 done, P8 38/38; full text in QUESTIONS_ARCHIVE.md)
A row may be amended only because: (i) the limit sits at the noise/measurement level; (ii) the stock PID fails it in
the same conditions; (iii) it cannot be run validly as built; (iv) it measures the wrong quantity. Decide from the
reason before re-scoring, same criterion for both stacks, record in GATES "Owner amendment 2026-12-08 <row>" and
DECISIONS, keep the original criterion and result next to the new ones. A tuning shortfall is fixed by tuning, not by
loosening. Candidates already known: G5.2 xy settle band 2 % of 3 m = 6 cm (reasons i, ii; align with z rule Q10 B:
max(2 %, 0.10 m)); STEP_RP steady gap if step 1c shows reason iv.

## Owner directive (2026-12-12): redefine G2.STEP_RP, remove G5.11; G3 investigation with targeted fixes (act on it at the next launch)
Supersedes Q61 Part 2 (STEP_RP). Q61 Part 1 (G2.ACCEL z) stays open. Q60 (report v3) stays open; v3 waits for this. [Both answered 2026-12-12: Q61 Part 1 A, Q60 B.]
Set F gains stay frozen (no retune). Items 1-2 change tests only, no firmware.

Honesty rule for item 1: the definition is chosen AFTER the results are known. Record it as "Owner amendment
2026-12-12 G2.STEP_RP (post-result)" in GATES and DECISIONS, with the original criterion and its result kept beside the
new one; the report says so in the row's text. The verdict comes from new flights on freeze 8bd32ce9, not from the
prediction below. If the row fails its new definition, it is NOT PASSED: no second redefinition.
### 3. G3: investigate first, then classify, then fix or amend
(Investigation, classification and checkpoint done: P9.3, Q62. Still in force for the P9.8 re-fly:)
- Re-fly rule: a row already passed on freeze 8bd32ce9 is not re-flown only if it is shown unaffected: (1) a written
  argument from the diff that the changed code is not on the row's path (e.g. guarded by a condition the row never
  meets), (2) verified on the row's existing logs (the condition never triggers there, or replay outputs identical
  where replay exists), and (3) one spot re-fly cell of the row on the new freeze within the seed spread of the old
  value. Any row lacking one of the three is re-flown.
- G3 itself is re-flown on the final freeze (same 150 draws, master seed 20261207, PID60 kept as reference): it was
  never flown on set F, so tuning alone requires it.

## Q62 (S431, 2026-12-12): G3 checkpoint (directive 2026-12-12 item 3). BLOCKING G3 (amendments, fixes, re-fly).
Owner answer 2026-12-12 (Q62 closed, coding unblocked): recommended set **plus F4**, item 4 **A**.
- Fixes: **F1** yes (stale-rpm: stop using the measured path for that motor at once, no wait for the commander exit).
  **F2** yes (re-entry shortly after an exit keeps last motor gains and rate trim; entry refused above a tilt/rate bound).
  **F3** one bounded investigation session to trace the 2 Hz roll/pitch mode, then a structural fix with no K change, or
  a stated limit if none is found (report the finding; no further owner question unless the fix needs a gain change).
  **F4** yes: motor-gain learning-rate change for 5-1. Owner aware it may not be enough (ITEM25 points mainly to the
  frozen rate gain K): measure its effect on the 5-1 draws; if 5-1 still fails, it is a stated limit, K stays frozen.
  **F5** yes (slow xy offset estimate in the position loop); all position-mode rows re-flown as stated.
  Set F gains unchanged in every fix. Each fix: break-checked unit tests, second key, then one new freeze for all.
- Amendments: **T1**, **T2**, **T3** yes, same criterion both stacks, recorded in GATES/DECISIONS with the original
  criterion and result beside the new one; re-score from logs.
- Item 4: **A**, no amendment; fly the PID reference on the counted item-4 draws >= 60 in the re-fly and apply the Q35 C
  guard as written; GNSS-delay sensitivity stated as a limit and a bring-up item.
- Re-fly as proposed: G3 B150 in full (master seed 20261207) + PID60 + PID on the item-4 draws >= 60; directive re-fly rule
  (three-part argument) for rows passed on 8bd32ce9. Owner aware G3 may stay NOT PASSED (5-1, 2 Hz mode): the verdict
  stands as flown, no further redefinition.
- Then report v3 (Q60 B).
Context table and proposal (S431): QUESTIONS_ARCHIVE.md, "Moved (2026-12-13 trim)".

