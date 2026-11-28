# Questions to the owner

No open question (S50). Q1-Q4 closed, archived in JOURNAL.md.

N1 closed S61 (moved to JOURNAL.md; open items C2, C3 carried in STATE.md).

N2 closed S69 (summary in JOURNAL.md).

Q5 closed S70 (no owner objection to addendum 6; summary in JOURNAL.md).

Q6 closed S120 (owner answer B, conditions (i)-(v) in DECISIONS.md D-IDENT; full text in JOURNAL.md).

Owner directive 2026-11-20 (F-7/F-8/F-9) closed S134: acted on (DECISIONS D-F7-GROUND, GATES 5b, STATE
next actions); text in JOURNAL.md.

Q7 closed S140 (owner answer A: G5.7 validity at the 4 edges leaving posctl; written into GATES 5b; text in JOURNAL.md).

Q8-Q15 and the owner note of 2026-11-21 closed S175 (answers acted on: GATES.md "Owner amendments S175",
DECISIONS D-OWNER-Q8-Q15 and D-JFF-KEEP; full text in JOURNAL.md S175).

Q16 closed S178 (owner answer A: G2 PASSED once the freeze-7 outer cells and 2 rate/att spot-check cells pass;
3 rate x-check groups reported as evidence limit, A-51 open; full text in JOURNAL.md S178).

Q17 and Q18 closed S180 (owner answers A; GATES "Owner amendments S180", D-OWNER-Q17-Q18; text in JOURNAL.md).

## Owner note (2026-11-21, after Q17): stay inside INDI scope
1. Scope line. A behaviour that the PID reference shows too (same scenario and seed, same signature in the gate
   metric) is a PX4 fact, not INDI work: report both stacks' values and, if it blocks a gate row, write the owner
   question. Do not chase or fix stock PX4 code (EKF2, mc_pos_control, land detector, commander) or simulator
   plumbing beyond the injectors that the gate factor tables require. No new hook without a gate row that consumes it.
2. G3 tel_frozen hook. Keep it, since the G3 factor table and C5 list frozen telemetry, but build the simplest injector
   (one session, two keys). If it does not fly after that session, stop and write an owner question proposing to drop
   the frozen factor from G3 instead of continuing the plumbing.
3. G4 chatter keys. Before any F2 firmware work, reconcile key 1 (88.5 Hz) and key 2 (33.5 Hz) on the same
   cruise_typ_s1 lemniscate window (results/g55_gain_probe_s179). F2 targets only a line that both keys agree on.
   One sonnet task, existing scripts.
4. G4 item 3 in the XY_P 1.2 probe (altitude_mean 0.29 m, limit 0.1). Look up the freeze-7 value and fly the PID
   reference before any cause search (point 1 applies).

S180: points 3 and 4 acted on (results/g55_gain_probe_s179/RECONCILE_S180.md: keys agree on 33.5 and 89.25 Hz;
cruise item 3 offset equals PID, not a G4 row). Points 1-2 stand as rules (point 2 in STATE next action 4).

Q19 closed S183 (owner answer A with PID guard; GATES "Owner amendment S183", D-OWNER-Q19; text in JOURNAL.md S183).

Q20, Q21, Q22 closed S187 (owner answers acted on: GATES "Owner amendments S187", DECISIONS D-OWNER-Q20-Q22; full
text in JOURNAL.md S187).

Q23 closed S191 (owner answer B: full revert of aa4fd2654a, D-JFF-KEEP overturned for it; DECISIONS
D-OWNER-Q23; full text in JOURNAL.md S191).

Q24 and Q25 closed S197 (owner answers B and B: GATES "Owner amendments S197", D-OWNER-Q24, D-OWNER-Q25,
design/airframe_requirements.md; full text in JOURNAL.md S197).

Q26 closed S207 (owner answer: check first, C not chosen; items 1-4 done, results and recommendation in Q27;
full text in JOURNAL.md S207).

Q27 closed S208 (owner answer: identify ACT_TC first, no box change now; acted on in GATES "Owner amendments S208",
DECISIONS D-OWNER-Q27; full text in JOURNAL.md S208).

Q28 closed S211 (owner answer A, box r [0.88, 1.02] x tau_mean; GATES "Owner amendment S211", DECISIONS
D-OWNER-Q28; full text in JOURNAL.md S211).

Q29 closed S211 (owner answer A + both cuts: G3 300 fail-fast, G6 item 7 corners only; GATES "Owner amendment
S211b", DECISIONS D-OWNER-Q29; full text in JOURNAL.md S211).

Q30 closed S214 (owner answer B with review changes; GATES "Owner amendment S214", DECISIONS D-OWNER-Q30;
full text in JOURNAL.md S214).

Q31 closed S218 (owner answer B + escalation route, binary 903eae63; GATES "Owner amendment S218", DECISIONS
D-OWNER-Q31; full text in JOURNAL.md S218).

Q32 closed S226 (owner answer A bounded + item 2 sub-question yes; GATES "Owner amendment S225", DECISIONS
D-OWNER-Q32; full text in JOURNAL.md S226).

Q33 closed S228 (owner answer B with amendments, event hover; GATES "Owner amendment Q33", DECISIONS
D-OWNER-Q33; full text in JOURNAL.md S228).

Q34 and Q35 closed S243 (owner answers: Q34 "A and B" for item 5; Q35 A, G3 final NOT PASSED, C yes with guard;
GATES "Owner amendment S243", DECISIONS D-OWNER-Q34-Q35; full text in JOURNAL.md S243).


Q36 closed S258 (owner answer B: R1 enforced in INDI firmware, D-OWNER-Q36, commit e6af4b6b0d; full text in
JOURNAL.md S258).

Q37 closed S259 (owner answer B: W_MAX 0 refusal, tests 6-7, firmware-only branch re-checked, report/docs/GATES
updated; DECISIONS D-OWNER-Q37; full text in JOURNAL.md S259).

## Owner directive (2026-11-28): rewrite the report as a professional PDF (open, acted on at next launch)
G1-G8 verdicts stand; this is presentation work on G8 only. No new flights, no firmware change, no new results.
1. Deliverable: one PDF, `indi_flight/report/pdf/indi_report.pdf`, built from sources committed next to it
   (one build command, written in its README). Modern, professional layout (e.g. LaTeX/lualatex with a clean
   template, title page, table of contents, numbered sections/figures/tables/equations, consistent colours, headers).
   Any tool may be used (LaTeX, TikZ/pgfplots, matplotlib, Python venvs inside the repo; draw.io desktop AppImage
   in `indi_flight/tools/` if it runs headless, otherwise TikZ with the same quality). Diagram sources are committed.
2. Content: block diagrams (draw.io or TikZ) for both loops and the overall architecture; equations typeset in
   LaTeX (the INDI laws, filters, measured torque, outer-loop law, margins); proper tables (booktabs style); graphs
   produced by scripts in `bench/` from committed results (step responses, margins/Bode, validation campaigns, limits).
3. Readability first: a reader who knows control but not this project must follow it. Simple wording, short sentences,
   a clear reasoning line (problem -> idea -> design -> analysis -> validation -> limits -> bring-up). Restructure
   freely, along a PhD-thesis-like outline: abstract, introduction and goals, background (INDI principle, PX4 control
   chain), inner-loop design, outer-loop design, analysis, validation method and results, limits, hardware bring-up,
   conclusion and future work, appendices.
4. No development trail in the main text: no code line citations (`M:1118`, `M:380-384`), no file names
   (`SetpointExtrapolation.hpp`), no decision ids (`D-F7-GROUND`), no session numbers or Q-numbers. Name things by
   what they do; use PX4 parameter and uORB names only where a user needs them. Traceability (code map, decision ids,
   history and errata) goes to one appendix at the end. Keep every figure and number traceable to the existing
   chapters and results; do not change a verdict or a value.
5. The existing markdown chapters stay as the technical source; do not delete them.
6. Done when the PDF builds from a clean checkout, a fresh-eyes review agent (no project context) reports it
   readable and finds no development-trail references in the main text, and you have checked every page visually
   (rendered images). Then recreate `DONE`.
7. Addendum (owner, 2026-11-28 09:45; applies to work already done under this directive too). Review agents verify
   at three levels, each by an agent that did not write the part it reviews:
   a. Every section, as it is written: technical correctness against the markdown chapters, committed results and
      firmware (each number, equation, sign convention, unit, parameter value and verdict checked at its source),
      plus clarity and the no-development-trail rule.
   b. Every chapter, once complete: reasoning flows, no gaps or contradictions with other chapters, figures/tables/
      equations correct, referenced and explained in the text.
   c. The final PDF: one fresh-eyes reader with no project context (readability, logic), and one technical reviewer
      for the whole document (consistency of numbers, notation and cross-references across chapters, layout on
      every rendered page).
   Fix every finding, or record why it is rejected, then re-review the fixed parts. Commit the review reports under
   `report/pdf/reviews/`. `DONE` only once all three levels report no open finding.
8. Addendum (owner, 2026-11-28, overrides the re-review loop of item 7): fewer review agents. 18 review/fix reports
   exist and v1 is still not finished; the goal now is to finish it. Remaining work for v1, and nothing more:
   a. One 7c whole-document technical reviewer (the one already planned). It also covers the re-checks of earlier
      fixes; no separate re-review agents for chapters already reviewed.
   b. One fix pass on its findings. Re-review only BLOCKER/MAJOR fixes, and only by a single short targeted check
      (one agent, the fixed passages only). MINOR fixes and rejections are recorded in the fix report, not re-reviewed.
   c. The page check (rendered images), then commit the PDF and reviews and move to v2.
   No further review rounds after (b) unless a BLOCKER remains. The same economy applies to v2: one cross-check
   agent against v1, one fix pass, the page check and the skeptical-expert reread.

## Owner directive (2026-11-28, evening): owner code review on a PR, then retest, then v2 (act on it now; before v2)
v1 is complete (S269). Before starting v2, the owner reviews the actual implementation on a pull request. Progress
is tracked in `indi_flight/PHASES.tsv` (phase, status, note; status one of TODO, ACTIVE, WAITING OWNER, DONE,
SKIPPED): update the row whenever a phase starts, waits or ends, in the same commit as the work. The supervisor
counts a PHASES.tsv change as progress (like GATE_STATUS.tsv), and the owner's dashboard shows it.
1. **P2 PR open.** Bring `indi-fw-pr` up to date with every firmware change on `feat/indi-flight` (firmware only, F-10,
   G7 rules: rebased on `main`, `make format` clean). Push it with `git push origin indi-fw-pr`. Open exactly one PR,
   on the owner's fork only, never on PX4: `gh pr create --repo AntoineHgo/PX4-Indi --base main --head indi-fw-pr
   --title ... --body-file ...` (the guard allows this form only). The body is a reviewer's map, not a report:
   what each module/library does, the data flow (rate loop, outer loop, sim hooks), the files in reading order, the
   parameters and uORB messages added, how to build and fly it in SITL, the known limits (G3/G6, one line each with
   the report section). No AI footer (AGENTS.md). Write the PR number in STATE.md and in the P2 row.
2. **P3 owner review.** Then add a question "Q38 PR #N ready for owner review" to this file (what to look at first),
   create `WAIT_OWNER` and end the session. The owner comments on the PR (inline and general), then removes WAIT_OWNER.
3. **P4 triage and changes.** Read every comment: `gh api repos/AntoineHgo/PX4-Indi/pulls/N/comments --paginate`,
   `.../pulls/N/reviews`, `.../issues/N/comments`. Record each one in `indi_flight/design/pr_review/TRIAGE.tsv`
   (`comment_id  kind  file:line  decision  status  commit  note`; decision ACCEPT, REJECT or QUESTION; status OPEN or
   DONE): one row per comment, written before any change. Accept by default; a REJECT carries a technical
   justification (measured data, design decision id, or upstream convention), not convenience. Implement on
   `feat/indi-flight` under the usual rules (two keys for control-law and simulator changes, tests break-checked),
   port to `indi-fw-pr`, push both. Reply to each comment with the commit or the justification:
   `gh api -X POST repos/AntoineHgo/PX4-Indi/pulls/N/comments/<id>/replies -f body=...`, or for general comments
   `gh pr comment N --repo AntoineHgo/PX4-Indi --body-file ...`. A change to firmware lifts FREEZE-10 for the files it
   touches; record which gates' evidence the changed code underpins. QUESTION rows go to the owner in one batch
   question, not one by one. Several review rounds may follow: repeat P3-P4 while the owner asks for it.
4. **P5 retest plan.** Once TRIAGE.tsv has no OPEN row, write `design/pr_review/RETEST_PLAN.md`: for each change, the
   gates and tests it can affect, and a proposed retest. Offer the owner options in one question with costs
   (sessions, flight hours): e.g. (A) targeted reruns of the affected tests only; (B) a new campaign with milder,
   simpler scenarios (normal flight envelope: moderate wind and gusts, no stacked saturation + weak-motor draws),
   sized for a clear verdict; (C) rerun of the full G3 campaign. Say which you recommend and why. WAIT_OWNER.
5. **P6 retest.** Run the plan the owner chose; update GATES.md / GATE_STATUS.tsv only where the new evidence
   supports it (new verdicts are allowed; old ones are superseded in writing, not erased).
6. **P7 report v2.** Then the queued v2 directive below, amended: v2 reports the code as it stands after the PR review
   and the results of P6 (new results are allowed where P6 produced them; every number traceable to v1 or to the P6
   results). v2 has a short section on what the owner review changed.
Economy for all of this: as in addendum 8 and MISSION "Agents". One agent per task, lightest model and effort that
does it reliably.

## Q38 (2026-11-28, S270): PR #1 ready for owner review (BLOCKING P3/P4)
PR #1 on AntoineHgo/PX4-Indi (`indi-fw-pr` fcd212f228 -> `main`, firmware only, G7 re-checked S259). The body
(design/pr_review/PR_BODY.md) is a reviewer's map: modules, data flow, files in reading order, parameters, uORB
messages, SITL use, limits. Suggested first reads: `src/lib/indi_rate_control` (rate law, blend),
`mc_indi_rate_control/IndiMeasuredTorque` and `IndiErpmArmingCheck` (measured torque, arming refusal), then
`src/lib/indi_accel_control` and `McIndiPosControl.cpp` (outer law, take-off/landing, modes), then `rc.mc_apps`.
Note: the 4040_gz_quad5in airframe does not set MC_INDI_EN / MC_INDI_POS_EN; PID is the SITL default.
Meanwhile: nothing (v2 waits for P6). WAIT_OWNER created. Comment on the PR, then remove WAIT_OWNER; P4 triage next.

## Owner directive (2026-11-28, queued): results-first rewrite of the PDF report (act on it only after the directive above is met)
Sequencing (superseded by the PR-review directive above: v2 starts after its P6): when the professional-PDF directive above is met (all three review levels closed, every page checked),
commit that PDF and its reviews, then do NOT create `DONE`: start this directive instead. This replaces step 6
"Then recreate `DONE`" of the directive above. G1-G8 verdicts stand; no new flights, no firmware change, no new results.
**Amended (owner, 2026-11-28 evening):** the PR-review directive above now comes first; v2 starts after its P6 and
includes the review changes and P6 results (see its item 6). "No new flights, no firmware change" no longer applies.
Deliverable: a second PDF, `indi_flight/report/pdf_v2/indi_report_v2.pdf`, built from sources committed next to it
(one build command in its README; reuse the v1 preamble, diagrams and figure scripts). Do not modify the v1 PDF or
its sources: v1 is the fact reference for v2. Done when v2 builds from a clean checkout, an agent that did not write
it has checked every number, verdict and caveat in v2 against v1 and reports no inflation or drift, every page has
been checked visually (rendered images), and the skeptical-expert reread below is done. Then recreate `DONE`.

Owner prompt (verbatim):

You previously wrote a report on indi_flight project. It is accurate and honest, but its emphasis does not fit its
purpose: it gives most of its space to what did not work, and the real results of the project end up buried. Please
write a new version of the report with a different and more positive emphasis. The facts stay the same.
Audience and purpose: automatic and control engineer, px4 developer. They need to understand what the project
delivered and what value it produced, then what is still open. Keep the structure you already have from previous
report, it seems good (minor adjustment can be made).
Content rules:
- Failures, dead ends and unfinished work go in section "Limits" only, unless a brief mention is needed to understand
  a success.
- The executive summary must state the overall scope of success in one factual sentence (e.g. "X of Y objectives were
  met; see section "Limits"").
- Do not inflate. Keep every number and claim exactly as supported by the original report. If a caveat changes the
  meaning of a success, put it next to that success.
- Section "Limits" must be complete and concrete: each limitation, its likely cause and its impact, in a neutral,
  forward-looking tone.
- If the new emphasis would make any statement misleading, flag it instead of smoothing it over.
Style:
- Write like a senior engineer writing for colleagues: direct, specific, mostly prose. Use bullet lists only for
  genuinely list-like content.
- Be concrete. Back claims with numbers and units, test conditions and component names. Write in active voice (for instance "the
  position controller now holds ±5 cm in 15 km/h wind", not "significant improvements were achieved in positioning").
  Delete any sentence that would be true of any project.
- Don't explain fundamentals; define project-specific terms on first use.
- Sober formatting: no emojis, little bold, few em dashes. Avoid stock phrasing ("it is worth noting", "robust",
  "seamless", "leverage", "delve", "not only X but also Y") and closing paragraphs that restate the section. Hedge
  only where there is real uncertainty.
- Maximum 100 pages excluding appendices and bibliography. This is a ceiling, not a target: shorter is better if
  nothing of substance is lost.

Before returning it, reread the report as a skeptical domain expert would: cut sentences that carry no information
and replace vague claims with the specific fact behind them.
