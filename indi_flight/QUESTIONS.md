# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

Q66 and Q65 closed S482 (answers in DECISIONS D-OWNER-Q66 and JOURNAL S482). Still in force from Q66: no GitHub
replies, no thread resolving, no push.
Moved to the archive in S518, all done: directives 2026-12-13, 2026-12-14 (x2), 2026-12-17, and Q62, Q70.

## Q71 (S518, 2026-12-27): PR #4 review findings worked through. BLOCKING (WAIT_OWNER).
Branch `pr/indi-control-upstream`, local in /tmp/indi_upstream, **not pushed**: 20ef24f7a2 (on origin) -> ba46c98254, 37 commits on
top, fast-forward. No GitHub write was made. The v4 gate verdicts belong to 03b1f01046 and do **not** describe this head.

**Findings: 36 checked, 34 confirmed, 2 partly right (16, 31), 0 wrong.** Verdict, evidence and commit per finding:
design/PR4_REVIEW_CHECK.tsv. One short reply per finding and the corrected PR description: design/PR4_REPLY_DRAFT.md.
- Fixed in code: 1-4, 6-8, 10-22, 24 and 23 (the move, last commits: 05bb8d05b3 pure move, ba46c98254 stock `bodyzToAttitude`). Fixed in docs, message or board: 9, 25-32, S3, S4.
- Only partly closed: **5** (tilt overshoot: host program peak 55.4 -> 49.8 deg against a 45 deg limit).
- Not explained: **S1**. K = 20 flew well twice in Gazebo; the review's own program still fails at 18 and above. The page now
  names 16 rad/s as the highest value stable there.

**Flights** (gz_x500, no wind, 24 in total; old = 20ef24f7a2, new = 65a0faf934; results/p15_verify/README.md)
| Case | old | new |
|---|---|---|
| Smoke, 3 + 3: overshoot / rise / settle | 9.9 % / 1.15 s / 2.32 s | 9.5 % / 1.15 s / 2.33 s |
| Smoke: end error / hold std z | 0.016 m / 0.008 m | 0.021 m / 0.007 m |
| Touchdown in INDI | never disarmed, INDI/Return flapping (n=1) | landed 0.82 s after contact, disarmed at 2.8 s (n=2) |
| Yaw step 120 deg + 3 m: end error / max tilt | 0.024 m / 38.5 deg | 0.047 m / 39.4 deg |
| Entry at 31 deg tilt | refused | refused |
| One motor's rpm lost | Return after 0.24 s, back to INDI by itself | Return after 0.22 s, INDI only after another mode is selected |
| Setpoints stopped 3 s | stays in INDI, resumes | same |
No loss of control. After 65a0faf934 only three flights were made: on 82bfd5e4bb one touchdown (same as before) and
K = 20 with a yaw step, and one smoke on ba46c98254
(overshoot 10.4 %, rise 1.12 s, end error 0.022 m, rise, overshoot and max tilt slightly outside the 3-flight range; cause not looked for).
The move commit leaves the INDI object code identical; the second one only replaces the copied function by the stock one. Builds: SITL default and INDI, fmu-v5x with the module (10.5 kB of flash left), all on ba46c98254; format hooks pass.

**Not done or not shown**
- 1, 3, 5: the saturating yaw case, the false ground contact and the overshoot were checked with host programs, not flown.
- If `maybe_landed` is also falsely set during a commanded descent, the rate loop still stops.
- Position lost after landing: thrust stays at zero (host program), but if `vehicle_local_position` stops altogether, hover
  thrust can come back on the ground (D-P15-R1).
- A descent slower than 1.1 x `LNDMC_Z_VEL_MAX` is not taken as a touchdown.
- MAVLink/ROS 2 example (9) and DroneCAN hardware (12) not run; no unit tests in the PR (your rule).
- Commits of groups d and g name different sonnet versions in `Assisted-by:` (can be fixed in a squash).

**Defaults taken for you** (directive items 3 to 7): the order a to h; zero base in the allocation (1); ground contact counts only with a
commanded descent, and I made it two stages, minimum thrust first and zero only on `maybe_landed` (2, 3, D-P15-TOUCHDOWN);
`MC_INDI_INC_MAX` removed (6); not ready after a fault until another mode is selected (14); stock `MC_REF_*` read (21); ready
only when every motor is measured, about 100 Hz (8); new commits on top, no rewrite.

**Your choices**
1. Push the branch (fast-forward) and post the replies and the new PR description? **A** both (recommended), **B** push only, **C** neither.
2. Commits: **A** keep the 37 fix commits while you review, squash into the 8 before anything goes upstream (recommended; the squash
   needs a force push, or a new branch, from you), **B** squash now on a new branch, **C** keep them for good.
   The two commits for 23 are last and can be dropped without touching the rest.
3. Carry the fixes over to `pr/indi-control` (#3)? **A** yes (recommended: 1 to 5 are in that code too), **B** no, #4 replaces #3.
4. Re-fly gates? They need the simulation harness and the 5-inch model, which only `pr/indi-control` + `pr/indi-sim` have, so this
   needs 3A. The allocator, touchdown and feedforward changes touch the G2, G3, G4 and G5 rows. **A** G2, G4 and G5 first, then G3
   if they hold (recommended), **B** all four at once, **C** none, v4 stays the last scored version.
   Cost, by the last round (S495 to S504, 10 sessions, report included): about 2 sessions to carry over, 4 for G2/G4/G5, 3 for G3, at
   the present cap of $1.72 each. This is a rough estimate.

Meanwhile: nothing, everything left depends on these answers.

Owner answer:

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

