# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

Q66 and Q65 closed S482 (answers in DECISIONS D-OWNER-Q66 and JOURNAL S482). Still in force from Q66: no GitHub
replies, no thread resolving, no push.
Moved to the archive in S518, all done: directives 2026-12-13, 2026-12-14 (x2), 2026-12-17, and Q62, Q70.

Q71 closed S519 (owner 2026-12-27: 1 A, 2 A, 3 A, 4 A; D-OWNER-Q71; full text and the directive 2026-12-26 in the archive). In force from it:
- PR #4 only: replies may be posted once origin/pr/indi-control-upstream is at ba46c98254 (GET first, the owner may have posted
  them). The branch push and the PR description edit are the owner's (the guard refuses both; do not work around it, do not ask again).
- Not allowed: resolving threads, force push, a push of `pr/indi-control` or `pr/indi-sim`. No squash now. PR #4 has no unit tests, #3 keeps its tests.

Q72 closed S529, Q73 closed S531 (owner 2026-12-28: close as it is, push yes, delete raw logs yes; D-OWNER-Q73; full text in the archive).
No question is open. The pushes of 2026-12-28 cover `pr/indi-control` ac424d5c20 and `pr/indi-control-upstream` 9ae56e5b04 only: later commits need a new answer.

## Owner note (2026-12-27): disk cleaning approved by the owner, and PR #4 branch pushed
- `origin/pr/indi-control-upstream` is at ba46c98254 (pushed 2026-12-27 from the owner session).
- A script of the owner session cleans raw logs after the G3 batch g3b ends (it pauses while a px4-indi-* container runs). List: build/CLEANUP_2026-12-27.tsv.
  - Deleted: `.ulg` of build/figsrc_q67_b150 (unpacked copy of build/q67_b150, each file compared first), build/p6_*, build/g2_*,
    indi_flight/results/p6_* and the v2 folders of build/g3p6 (b150, pid60, pid_ref, pidref, pre, probe007, probe017, a70_probe, telloss_probe).
  - Compressed to `.ulg.zst` (unpack with `zstd -d` before scoring): build/p8*, build/p91*, build/p98_g2g4, build/p98_r5_step_rp, build/p98_r6_g5b,
    build/g3p6/p98_b150, p98_pre and f*probe.
  - Not touched: build/g3p6/p98_pid (PID reference), b150_samples, build/p98_g5, build/p10_figflights, build/p12_*, r3*, q67_*, p15_*, p16_*, indi_project.
- This replaces the disk item in STATE.md ("After the G3 verdict: disk is 95 % full") for these folders.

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
- Rule C, v6.G2.ACCEL y_amp1.0_s2: INVALID from a logger dropout -> one re-fly, counted (PM 46.27), per D-OWNER-Q63 q1. D-AUTO-C-G2ACCEL-Y1S2.
- Rule C, v6.G5 N4 first-status latency 6/9 (max 275 vs 250 ms) -> NOT PASSED as flown, stated limit, no new search, per D-OWNER-Q68. D-AUTO-C-N4-V6.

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

