# Questions to the owner

Closed questions Q1-Q62 and closed owner directives 2026-11-20..2026-12-12 (the parts still in force are kept below): QUESTIONS_ARCHIVE.md (grep, do not read).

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


## Q63 (S472, 2026-12-13): v3 checkpoint (directive 2026-12-13 item 3). BLOCKING report v3 and the G2.RATE verdict.
Context: P9.8.R1-R4 are flown and scored on freeze ba446c3a (SITL 3d97667b), keyed scorers unchanged, no limit changed
(GATES "G2/G4 re-fly on freeze ba446c3a"). Results that go into v3:
- G3: NOT PASSED as flown (S464): items 2 (33 draws), 3 (draw 123), 5 (14) INDI-only; item 1 0 LOC (4 on the old freeze);
  item 4 0 counted (9 draws shared with PID, PID fails 150/150; Q35 C guard, ITEM4_Q35C.md). Draws 75/76/143 refused entry (A-76).
- R1 G5.2, G5.3M, G5.3H, G5.5: 33/33 PASS both keys (A-77: vel-step vx offset 0.12 m/s, under 0.2).
- R2 G2.ACCEL z 4/4, xy 7/7 PASS. R3 G4 PROFILES 18/18, CHATTER 18/18 (cruise stated limit). R4 STEP_YAW 3/3.
- R4 G2.RATE: 14/15 cells PASS (PM 45.2-45.9). roll_400hz_s1 was flown beside a scorer container (my error): PM 44.87/44.89,
  log drop 394 ms; its quiet re-fly gives 45.84/45.86 (S471 flight, invalid holes: 45.19). The other three loaded cells
  rose 0.4-0.5 deg when flown alone. Tuned PID same cell 49.5. D-P98-QUIET-REFLY.
- G2.STEP_RP NOT PASSED (shaped, P9.1, freeze 8bd32ce9). R5 (its re-fly on ba446c3a, 9 flights, reported only) not flown.
Question 1, G2.RATE roll_400hz_s1: A count the quiet flight (G2.RATE PASSED 15/15, loaded value and host-load
  sensitivity ~0.4-1 deg stated as a G1 limit); B count the loaded flight (G2.RATE NOT PASSED, 44.87 < 45).
  Recommendation A: the loaded flight has a shown set-up fault (log drop, CPU contention); the rule was fixed before the
  quiet result was known. Either way v3 says the rate PM sits within 1 deg of the limit by design (K 8.5, D-OWNER-K-RESPONSIVE).
Question 2, R5: A fly it (~10 min CPU, one haiku agent, ~$0.3) so every v3 G2 number is on ba446c3a; B skip, v3 cites the
  8bd32ce9 STEP_RP numbers with the freeze named. Recommendation A.
Question 3, v3 scope and plan (report/v3/OUTLINE.md, results-first): ch 1 summary table (one line per row, limit, INDI,
  PID, verdict), 2 INDI vs tuned PID (P8.4 numbers, freeze 0986b4b7, kept with the era named, not re-flown), 3-5 design
  (ch 4/5 done S470: F1, F2, z fix, F5), 6 G2, 7 G3 (draft S470, re-checked), 8 G4/G5/N, 9 limits (G3 F3/F4, STEP_RP, ACCEL
  PM, A-77, host-load limit), 10 bring-up (done S470), 11 conclusion, appendix history/errata/traceability; docs/en page
  updated for entry bounds and new parameters. Done: P9.9.1. Left: P9.9.2 ch 6-8, P9.9.3 ch 1/9/11/appendix, P9.9.4 one
  sonnet tech review + one fix pass + BLOCKER/MAJOR re-check + PDF (directive item 8 economy).
  Options: A as listed (recommended); B also re-fly the ch 2 comparison on ba446c3a (~60 flights, +1 session).
Cost: A about 3 sessions, $15-18 total; B about 4 sessions, $20-24.
Meanwhile: nothing (v3 is the only work left). Blocked: yes, WAIT_OWNER created.
