# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

Q66 and Q65 closed S482 (answers in DECISIONS D-OWNER-Q66 and JOURNAL S482). Still in force from Q66: no GitHub
replies, no thread resolving, no push.
Moved to the archive in S518, all done: directives 2026-12-13, 2026-12-14 (x2), 2026-12-17, and Q62, Q70.

Q71 closed S519 (owner 2026-12-27: 1 A, 2 A, 3 A, 4 A; D-OWNER-Q71; full text and the directive 2026-12-26 in the archive). In force from it:
- PR #4 only: replies may be posted once origin/pr/indi-control-upstream is at ba46c98254 (GET first, the owner may have posted
  them). The branch push and the PR description edit are the owner's (the guard refuses both; do not work around it, do not ask again).
- Not allowed: resolving threads, force push, a push of `pr/indi-control` or `pr/indi-sim`. No squash now. PR #4 has no unit tests, #3 keeps its tests.

## Q72 (S525, 2026-12-27): close the v5 round, or work on G3 item 5? CLOSED S529 (steps 1-7 done, result in Q73)
Result on freeze 4d47c8d3 (the PR #4 fixes on `pr/indi-control`): G1, G2 rate / acceleration / attitude / yaw step, G4, G5, G7 passed.
Not passed: G2 roll/pitch step (0/6, overshoot 14-24 % vs 5 %), G3, and G6 because it requires G3.
G3: no loss of control (0 of 147), no sustained oscillation (0 of 119; 9 on the v4 freeze). It fails on item 5 only: 6 draws that PID passes still have
0.303-0.430 m of position error against 0.30 m, 5 to 10 s after a plant fault. The cause is not known. Four of the seven failing draws are the
corner with a motor time constant 3 times nominal and 5 ms added delay.
The horizontal acceleration margin passes at the limit (45.31 deg vs 45; a pre-test flight gave 44.75), so a re-fly could fail it.
Report: report/pdf_v5/indi_report_v5.pdf (98 pages).
1. Next step:
   - **A (recommended): close as it is**, like Q69 B. I create DONE; G3, G6 and the roll/pitch step stay NOT PASSED with their data.
   - B: one session of cause search on item 5 (existing logs, at most 3 probe flights). A fix would need a new freeze and a re-fly of the gates
     it touches; if no cause is shown, close as in A.
2. Push: `pr/indi-control` 7e34cc404b (PR #3) and `pr/indi-sim` 2602241f76 (PR #2) are local. May I push them (fast-forward only)? `pr/indi-control-upstream`
   93c73f3c55 (PR #4, two docs/comment commits) is yours to push.
3. Raw logs of the first G3 batch, not used for the verdict (build/p16_refly/g3, 5.1 GB): may I delete them? The scores stay. I keep them until you answer.
Meanwhile: nothing runs, the supervisor waits (WAIT_OWNER).

**Answer (owner, 2026-12-28, recorded by the owner session):** 1 B, widened: look at the causes of the G2 roll/pitch step AND of G3 item 5. 2 yes. 3 yes.
- Item 2 done: `pr/indi-control` 7e34cc404b, `pr/indi-sim` 2602241f76, `pr/indi-control-upstream` 93c73f3c55 pushed (fast-forward).
- Item 3 done: the 150 `.ulg`/`.ulg.zst` of build/p16_refly/g3 deleted; run json, checks and params kept.
- Item 1: cause search done by the owner session on existing logs, no flight, no code change. Scripts: build/q72_causes/ (untracked). Single key.

**Correction to Q72 and report v5 (G3 item 5).** 0.303-0.430 m is the PEAK in the first 5 s after the fault (part A, `max_quiet_err`), not the error
5-10 s after it. In the 5-10 s window all 7 draws pass (part B, 0.05-0.12 m). Same wrong sentence in GATES S525 and
report/pdf_v5 chapters 00, 07, 08, 10. "The vehicle can still be more than 0.30 m off after 5 s" (ch. 08) is wrong.

**Not the cause: roll/pitch authority.** 8 step flights on 4d47c8d3 (and 16 older) and the 7 G3 draws: roll_pitch_scale 1.000, 0 saturated samples,
motor command max 0.15 (step) and 0.29 (G3). Step overshoot is the same before and after the allocator change; G3 weak-motor peaks got better
(12 draws with scale < 0.85: median 0.427 -> 0.307 m from 84a82071).

**G2.STEP_RP: two causes.**
(a) Test: the truth position/acceleration is the model origin, 65 mm below the centre of gravity (quad5in_base pose z 0.065), so it contains angular
    acceleration x lever arm. Fit on 8 flights: 66-69 mm, residual 7x smaller. At the centre of gravity the jerk-4 overshoot is 4.7-5.0 % (3 flights) and
    8.8-9.7 % (3 flights) instead of 14-15 and 23-24 %.
(b) Firmware: IndiAccelControl::updateJerkDifference holds the last differenced jerk up to kJerkHold = 100 ms after the ramp ends, and differences
    50 Hz setpoints on the 11.25 ms position loop, so the leftover is 3 or 6 m/s^3 depending on the phase. This gives the two overshoot groups (12 of 12
    flights on the last two freezes). Model without the leftover: overshoot 1-2 %, settle 320-340 ms (limits 5 %, 450 ms); not flown.

**G3 item 5: slow rejection of a weak motor.** All 7 fails are among the 10 draws where one motor drops to 0.70-0.76; none elsewhere. The measured-rotor
base sees the lost torque as delivered, so it is corrected only through K (8.5 rad/s) and the learnt motor gain (t90 0.44-0.60 s); tilt peaks at 15-24 deg vs
4-8 deg for PID, position at about 0.9 s. MC_INDI_GAIN_TC 0.1 gave -22 % on an older freeze: not enough for the worst draws. Not related to (a) or (b).

**Owner decision (2026-12-28): A.** Fix the feedforward bug and the measurement point, correct the report, keep G3 as a documented limit.
1. Second key first: an independent check of causes (a) and (b) on the existing logs. If one is not confirmed, stop and ask before changing anything for it.
2. Firmware, `pr/indi-control`: the jerk feedforward must end with the setpoint ramp and must not depend on the phase between the setpoint stream and the
   position loop. Only this change; gains, MC_INDI_GAIN_TC and the weak-motor handling stay. Unit test that fails on the present code, second key.
   Pre-test one jerk-4 step per axis before the freeze: the 1-2 % overshoot is a model value, not a flight result.
3. Scorer, G2.STEP_RP, both keys: truth acceleration at the centre of gravity (offset from the model file, not fitted). Reason (iv), wrong quantity; this
   allows the scorer change despite "no second redefinition" (2026-12-12). Limits unchanged. Record it as post-result in GATES and DECISIONS, and keep the
   original results (0/6, 14-24 %) beside the new ones, also in the report. Check which other rows use the truth acceleration or position at the model origin
   and report the effect; do not change those rows without asking.
4. New freeze, then re-fly by the existing re-fly rule (three-part argument to skip a row). Verdicts stand as flown. If G2.ACCEL xy falls below 45 deg: NOT PASSED,
   no re-tune, tell the owner.
5. G3 stays NOT PASSED on item 5 (and G6 with it): documented limit with the weak-motor cause above, no redesign and no fix. Whether G3 needs a re-fly
   on the new freeze follows from the re-fly rule.
6. Report: correct the item 5 sentence (peak within 5 s, not error after 5 s) in GATES and the report chapters, and add the causes and new results.
7. Carry the firmware fix to `pr/indi-control-upstream` locally. New commits are not covered by the push of 2026-12-28: ask before any push. End with a question
   + WAIT_OWNER, not DONE.

## Q73 (S529, 2026-12-28): Q72 is done; close the round and push? BLOCKING (nothing else is open on the plan)
The jerk feedforward fix and the new step scoring point are in, and every gate row was flown again on the new firmware (`pr/indi-control` ac424d5c20; report:
report/pdf_v5/indi_report_v5.pdf). PASSED: G2 rate, acceleration, attitude and yaw step, G4, G7. NOT PASSED:
- **G2 roll/pitch step:** the overshoot is solved (0.0-1.1 %, limit 5 %; with the old scoring point 6.4-7.7 %, before the fix 14-24 %). The settling time is
  not: 566-631 ms against 450 ms, 0 of 6. The 320-340 ms in Q72 was a model value and did not hold. The cause of the slow settling is not known.
- **G5, which passed last time:** the mode's first status message comes too late after the mode entry in 3 of 9 flights (275, 263 and 254 ms, limit 250 ms). It varies
  from flight to flight (v5 9 of 9 passed, v4 8 of 9). I closed it as you decided in Q68: failed as flown, stated limit, no new search.
- **G3, on item 5 only:** 7 draws that PID passes reach 0.304-0.464 m in the first 5 s after a motor weakens (limit 0.30 m); it was 6 draws last time.
  No loss of control, no sustained oscillation. Four of the 7 are over by 0.011 m or less. The fix changed nothing overall here. G6 fails because it needs G3 and G5.
The horizontal acceleration margin still passes at the limit (45.16 deg against 45). One of its flights was invalid (logger dropout) and was flown again.
1. Next step:
   - **A (recommended): close as it is.** I create DONE; the rows above stay NOT PASSED with their data in the report.
   - B: one session of cause search on the step settling time (existing logs, at most 3 probe flights). A fix means a new freeze and another re-fly of
     every row (about 9 h of flights, 3 to 4 sessions), and G2 acceleration and G5 could turn either way again.
2. Push: may I push one commit to each branch, fast-forward only? `pr/indi-control` 7e34cc404b -> ac424d5c20 (PR #3) and
   `pr/indi-control-upstream` 93c73f3c55 -> 9ae56e5b04 (PR #4). Both hold the same jerk fix; #4 has no unit test. If the guard refuses the second one, it is yours to push.
3. Raw logs of the previous freeze (build/p16_refly, 39 GB): may I delete them? The scores stay. The disk is 70 % full, so there is no hurry.
For information (Q72 item 3): on the v5 flights, scoring G3 item 5 at the centre of gravity too would turn draws 108 and 145 to pass; 46, 47 and 146 would still fail (147, 149 not computed), so
G3 would still not pass. No row was changed. It was not computed on the new flights.
Meanwhile: nothing runs, the supervisor waits (WAIT_OWNER).

**Answer:**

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

