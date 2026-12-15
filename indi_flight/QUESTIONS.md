# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

## Q66 (S481, 2026-12-15): PR #3 review checked, fix plan. BLOCKING (all code on PR branches, every gate re-fly).
Check (design/PR3_REVIEW_CHECK.tsv, head c797ef03d4 = freeze ba446c3a + docs): 39 items (35 inline + 4 summary
bullets): **31 CONFIRMED, 8 PARTLY, 0 WRONG**. No unit test or SITL probe run (code tracing only). PARTLY, with evidence:
- 0 (BLOCKER base state): mechanism true (base = raw u_meas, IndiControlCycle.cpp:244; only torque_increment read,
  :296; t_f/H/ERPM_DLY/ACT_BLD inert). "Unstable" not shown: estimate |(1-H)M| <~0.5 -> peaking, not divergence.
- 7: native accel path never called (true); filters ARE redesigned at every entry (McIndiControl.cpp:342), only a
  rate change while active is missed.
- 8: bound 526 right; typical 150-280 calls (500 needs dt <= 0.5 ms); one-shot per entry.
- 20: rate config never validated (true); position config is validated, so the doc text is half true.
- 24: reboot_required missing (true); "long repeats short" overstated. 26: G1 descriptions give default origin only.
- 33: header missing (true); float32[4] appears 3 times, not 4. S2: Euler/exp mismatch true; G2 1/omega not traced.
Caveats on your fixes: 11 "never publish an invalid allocation" alone freezes outputs (mixer has no timeout) -> plan
keeps the last valid latched allocation; 9 deferring setpoint_config must also cover re-entry after kill release.
Fix plan (design/PR3_FIX_PLAN.md): 9 commit groups. Law/defaults (invalidate freeze ba446c3a, all flight results):
C1 base sync + fault hold + one discretisation; C2 allocator latch/priority/collective/ceiling/xy margin; C3 landed;
C4 stale-rpm model; C5 position-rate accel; C7 defaults (x500 G1/G2, 5-inch into 4040, stock limits). C6 shell (G5
paths). C8 cleanup, C9 docs neutral. Re-test: tests + second key per law group, 3-flight pre-test, G2 rate margins
right after C1+C2, new freeze, re-fly G2, G4, G5, G3 B150 (PID cells reused), report v4. Cost ~12-13 sessions (~$60).
Questions:
1. Approve the plan as written? Options: A as written (recommended); B C6-C9 only first (no law change, freeze kept).
2. If set F gains fail G2 after C1 (base sync changes plant lag): A allow one re-tune of K/attitude P on 4040 by the
   G2 procedure, recorded, all rows re-flown (recommended); B gains stay frozen, failures stated as limits.
3. Report: A v4 replaces v3 after the re-fly (recommended); B v3 stays, v4 appendix only.
Meanwhile: nothing (blocked). WAIT_OWNER created.

## Q65 (S480, 2026-12-15): figures checkpoint (directive 2026-12-14 item 7). NOT blocking (no gate verdict).
12 new figures in report v3 (report/pdf_v3/indi_report_v3.pdf, 87 pp), all on freeze ba446c3a, INDI vs PID:
- F01 lemniscate x/y/z error vs time, mean + seed band (G3 draws).
- F02 per-axis RMS error, paired boxplot + per-draw dots.
- F03 error distribution (ECDF) pooled: typical case vs tails.
- F05 accuracy vs actuator effort scatter (motor command std vs RMS).
- F07 RMS error with vs without motor fault.
- F08 lemniscate nominal / wind / payload, horizontal RMS bars.
- F09 mean xyz trajectory over seeds, nominal vs gusty, both stacks.
- F10 hover 18 m/s gust (along y): excursion and recovery, mean + band.
- F11 velocity step 0 -> 2 m/s: rise and overshoot (ch 08 limits).
- F13 roll/pitch acceleration step overlay with the overshoot limit (INDI).
- F14 motor-command chatter vs vibration level, hover and cruise (INDI).
- F15 per-draw INDI RMS vs PID RMS with y = x: where the INDI advantage vanishes.
Dropped: F04 (no wind dependence), F06 (references differ), F12/F16 (need extra PID flights). Review: 0 BLOCKER, 3 MAJOR
fixed and re-checked (report/v3/FIXES_FIGS_S480.md). Seed counts on each caption. DONE not created: the PR #3 directive
below runs next, as ordered.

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
- Entries S334-S421 (seen by the owner 2026-12-13, when approving this trim): QUESTIONS_ARCHIVE.md, "Moved (2026-12-13 trim)".
- Per D-OWNER-Q62 (F4), P6.G3 item 5 group 5-1: GAIN_TC 0.1 lowers the onset peak 22 % but A still fails (0.94-1.01 m) ->
  stated limit, default 0.2 kept (say if you prefer 0.1 as default); D-P95-F4.
- Per D-OWNER-Q62 T2 (orchestrator reading, please mark), G3 item 5 INDI: q_d dropped from B and from the A band; truth tilt
  gated as settledness |tilt - window mean| <= 3 deg on B (steady wind lean passes); results/p96_g3_amend/SPEC.md T2.
- Per D-OWNER-Q62 (verdict stands as flown), P9.8.S G3 re-fly on freeze ba446c3a: NOT PASSED. Item 1 0 LOC (F1/F2
  fixed the 4 v1 LOC); items 2 (33 draws), 3 (INDI 123) and 5 (14) INDI-only; item 4 9 draws shared with PID (PID
  150/150 fail), Q35 C guard still to apply. GATES "G3 verdict, re-fly on freeze ba446c3a (S464)"; results/p98_refly/.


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

