# Questions archive (closed history, moved from QUESTIONS.md in S402; not read at launch)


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

Q38 closed S271 (owner answer 2026-12-02: refactor plan accepted, O-11/F-6/F-7/G7 amended; full text in JOURNAL.md
S271).

## Owner directive (2026-12-02, late): INDI as its own flight mode, mc_nn_control / mc_raptor model (act on it now)
This supersedes the Q38 answer and the refactor plan of PR comment 7355967856 (TRIAGE rows s1-s5). Reason: the
refactor put INDI code into stock `mc_pos_control` (`#ifdef` blocks, changed scheduling) and heavily changed stock
`control_allocator`; the owner wants neither. Decision: drop "INDI in all modes". INDI becomes one self-contained module,
`mc_indi_control`, with its own flight mode, integrated like upstream `mc_nn_control` and `mc_raptor`. Every stock module
is at zero diff against `main`. Phase P4 is now this rebuild; update PHASES.tsv accordingly.

1. **Stop.** Do not start commit 4 of the refactor. Leave the refactor commits on `feat/indi-flight` as history (no
   revert needed there): the new firmware is built on new branches from `main` (item 2). `feat/indi-flight` keeps the
   project files, the old architecture and the sim tooling.
2. **Branches and PRs (stacked).** Develop in git worktrees (as `indi-fw-pr`), never on `main`:
   - `pr/indi-sim` from `main`: simulation support only (gz rpm/eRPM telemetry, and the test tooling the new campaigns
     need: injectors, `SimGroundTruth`, `sim_scenario_player` and its `rcS` hook), one concern per commit. Drop what no
     new campaign uses. Do not change `server.config` for every gz user unless a campaign needs it; justify it if kept.
   - `pr/indi-control` from `pr/indi-sim`: the two INDI libraries, `mc_indi_control`, its messages, the `rc.mc_apps`
     start line, the `px4_sitl_indi` board variant, logging and the docs page.
   - PRs on the fork: `gh pr create --repo AntoineHgo/PX4-Indi --base main --head pr/indi-sim` and
     `--base pr/indi-sim --head pr/indi-control`. If the two prove too interconnected to review apart (say why in the
     design note), use a single `pr/indi-control` from `main` and one PR `--base main`. The guard allows exactly these.
   - Campaigns run on `pr/indi-control` (which contains the sim branch). When the new PR is open, close PR #1 with
     `gh pr close 1 --repo AntoineHgo/PX4-Indi` after one general comment on PR #1 that summarises this directive and
     links the new PR(s). Its open comments are answered by that summary.
3. **Module `mc_indi_control`** (`src/modules/mc_indi_control`, Kconfig `MODULES_MC_INDI_CONTROL`, started from
   `rc.mc_apps` by `MC_INDI_EN` *alongside* the stock stack, as `MC_RAPTOR_ENABLE`; the stock controllers always start,
   no controller selection, no autotune guard). One module because one owner must hold the mode registration, the
   activation edge and the only `actuator_motors` publication; inside it, one class per loop, each pure logic without
   uORB and with its own test file:
   - `McIndiControl` (module shell: mode registration, activation and entry, uORB in/out, scheduling);
   - `IndiPositionLoop` (position/velocity P-D + acceleration INDI from `src/lib/indi_accel_control` -> attitude and
     collective thrust);
   - `IndiRateLoop` (attitude P + rate INDI from `src/lib/indi_rate_control` -> torque increment);
   - `IndiAllocator` (item 5).
   One work item on the gyro; the position loop runs on each `vehicle_local_position` update. Stock libraries
   (`AttitudeControl`, `PositionControl`, control allocation, `ActuatorEffectivenessMultirotor`) may be linked only if
   unchanged. Gains: the module's own `MC_INDI_*` parameters, so INDI tuning never changes PID behaviour (decide the
   exact list in the design note; reading shared vehicle configuration such as `CA_ROTOR*` is fine).
4. **Mode integration.** Register the mode "INDI" and an arming check through the external-component API; with the
   mode id publish `setpoint_config` with `TYPE_DIRECT_ACTUATORS` (stock controllers and `control_allocator` off while
   the mode is active), as `mc_nn_control`. Separate mode, no replacement of Offboard. Run the chain only while
   `nav_state` equals the mode id. Mode requirements in the arming-check reply: local position, angular velocity,
   attitude, fresh rpm on every motor, valid quad X geometry. Missing rpm blocks *entering the mode*, not arming.
   Commander failsafes leave the mode and give the stock stack back.
5. **Dedicated allocator** (`IndiAllocator`, inside the module; `control_allocator` untouched). Incremental allocation
   du = B+ * dtau around the measured motor state (rpm, u = (omega / w_max)^2); B from `CA_ROTOR*` through the linked,
   unchanged effectiveness and pseudo-inverse code. Saturation priority roll/pitch > yaw > thrust, with per-motor
   limits. Measured torque and collective thrust come from the same B (one model for allocation and feedback). Reuse the
   pure logic of `MeasuredRotorControl` (frozen and stale rpm detection) by moving it into the module. Quad X only in
   this version.
6. **Flight envelope.** Activation in flight only: take-off and landing use the stock modes. Setpoint source:
   `trajectory_setpoint`; without a fresh one (200 ms), hold the position and yaw captured at mode entry. Entry is
   bumpless: every INDI state starts from the measured state, no attitude or thrust step beyond the G5 transient limit.
7. **Mission rules amended** (MISSION.md is not edited; this directive wins where they differ): F-1 no PID fallback ->
   the stock modes are the fallback, by mode switch. F-6 and F-7 removed (no replacement of `mc_pos_control`, no
   take-off or landing in INDI). O-11 and G7: zero diff for every stock module, including `mc_pos_control`,
   `PositionControl`, `control_allocator` and the control-allocation library. Gate amendments that follow (rows of
   G2-G6 that assumed take-off, landing, all modes or the old modules) go to the owner as **one** question with the
   design note, before any flight. Old verdicts stand as history.
8. **Removed from the new branches** (they stay on `feat/indi-flight` only): `mc_indi_rate_control`,
   `mc_indi_pos_control`, the helpers that served the old integration (rate setpoint watchdog, torque-stamp tracker,
   `indi_rate_feedforward` topic, setpoint source tracking, feed-forward gate), the sysid excitation (`*_INJ_*`,
   `*_PINJ_*`), the refactor's `IndiAccelStage`, and the 4040 airframe unless a campaign needs it (then on `pr/indi-sim`).
9. **Packaging**, as `mc_raptor`: board variant `px4_sitl_indi` (`sitl/default.px4board` unchanged), status topics in the
   debug logging profile, `docs/en` page with the experimental badge, conventional commits, `make format` clean.
10. **Order.** (a) Design note `design/pr_review/MODE_DESIGN.md`: module and class structure, allocator, mode entry and
    exit, parameter list, what is reused, what is removed, branch split decision, gate amendment proposal; (b) second-key
    review of it; (c) one owner question with the gate amendments (WAIT_OWNER); (d) after the answer, `pr/indi-sim`,
    then `pr/indi-control` in small commits (two keys for control-law and allocator commits, tests break-checked);
    (e) PRs opened, PR #1 closed; (f) P5 retest plan to the owner as before.
11. **Parallel agents (owner, standing rule).** At most `max_parallel_agents` subagents (key in `USAGE_TARGETS`, 2 today)
    run at the same time, background ones included; read the key at the start of every session. Queue further
    independent tasks until one finishes instead of launching them together, and do not merge them into one oversized
    brief to get around the limit.
12. **Report v2** (amends item 6 of the PR-review directive and the queued v2 directive): v2 describes the mode-based
    system and its new validation; it may differ entirely from v1, which stays as history. The rule that every number is
    traceable to v1 is dropped; every number must be traceable to the new results. Keep a short section on why the
    architecture changed.
13. **Check against `main` (owner, 2026-12-02, after S276).** The new branches start from `main`. Verify every stock API,
    parameter and file the design or code uses against `main`, not `feat/indi-flight`: the refactor commits there added
    things `main` does not have (e.g. `PositionControl::setVelocityIntegratorEnabled()`, `CA_ROTOR_W_MAX`,
    `CA_RPM_FRZ_T`). Re-check the MODE_DESIGN.md evidence on this basis (the key-2 review cited both as existing). To run
    `PositionControl` without its velocity integrator, use the stock API on `main` (e.g. a zero I gain in
    `setVelocityGains()`).
14. **Gains and defaults (owner, PR comment 6 carried over).** Drop `MC_INDI_ID_OK` (it silently halves the gains). Ship
    conservative `MC_INDI_K_*` defaults instead. The `MC_INDI_G1_*` / `MC_INDI_G2_Y` defaults are those of the simulated
    5-inch quad: say so in the parameter descriptions, and document in the `docs/en` page how a user identifies
    `G1`/`G2` for their own airframe.

## Owner directive (2026-12-03): progress is tracked in PLAN.tsv (act on it at the start of the next session)
The gate rows and PHASES.tsv no longer describe the work: the v1 verdicts are history and P4 is weeks of coding in one
row whose note was rewritten every session. The owner replaces them with a plan tree whose evidence is checked.
1. **PLAN.tsv replaces PHASES.tsv.** Format and evidence kinds: header of `indi_flight/plan.py`. The owner seeded it
   (P1-P7, P4 from item 10 of the directive above). First task: run `python3 indi_flight/plan.py`, adjust the P4.d1 and
   P4.d2 leaves to the real commit plan of `MODE_DESIGN.md` (one leaf = one commit or concern finishable in a session or
   two), `git rm indi_flight/PHASES.tsv`, and replace the PHASES references in STATE.md by PLAN ids.
2. **DONE needs evidence that plan.py verifies** (`commit:SHA@BRANCH`, `file:`, `q:`, `pr:`, `gate:`). A DONE leaf
   whose evidence fails is shown to the owner as such. The note column is context, not a session log: do not rewrite
   it each session.
3. **Supervisor progress = new verified DONE/FAILED leaves** (or a GATE_STATUS.tsv change); two sessions without one
   trigger the route check. Leaf granularity follows the commit plan: do not split or add leaves to show progress.
4. **Second keys** cite the 10-character short sha of each keyed commit in the key-2 note (file name containing
   `key2`/`KEY2`, under `design/` or `results/`). The dashboard counts keyed commits per `pr/*` branch from those notes.
5. **From P5 (rows as leaves).** When the owner approves the retest plan, add one P6 leaf per KEEP/AMEND/new row of
   `MODE_GATE_AMENDMENTS.md`, ids `P6.G<n>.<row>` (`P6.G5.N1`..`N5` for the new rows), DONE for a pass and FAILED for a
   fail, evidence = the scores file. GATE_STATUS.tsv stays the v1 history (gate_g8.sh and the v1 report cite it): do
   not write new verdicts there.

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

Q39 closed S278 (owner answer A, N3 hold at the stale point, G5.8 stock behaviour recorded; GATES "Owner amendment
Q39", DECISIONS D-OWNER-Q39; full text in JOURNAL.md S278).

Q40 closed S292 (owner answer B with wind 0-8 m/s, gust <= 12 m/s (first written 0-10 / 15, reduced by the owner the same day); Q40b (a); PRs #2, #3 open, PR #1 closed;
DECISIONS D-OWNER-Q40; full text in JOURNAL.md S292).

Q41-Q45 closed S302 (owner answers: Q41 A + detector outlook; Q42 B amended, artefact check first; Q43 and Q44 B with
guardrails, one shared shaped setpoint; Q45 B amended, kill/disarm handling + restart as entry; DECISIONS
D-OWNER-Q41..Q45, GATES "Owner amendment Q41-Q45"; full text in JOURNAL.md S302).

Q46 and Q47 closed S309 (owner answers: Q46 B, acceleration feed-forward in the shaped setpoint; Q47 C, telemetry_status
at full rate in the G5.8 driver; DECISIONS D-OWNER-Q46, D-OWNER-Q47; full text in JOURNAL.md S309).

Q48 closed S310 (owner answer A: G5.8 link reference = gcs_connection_lost rise, PASS 3/3; GATES "Owner amendment
Q48", DECISIONS D-OWNER-Q48; full text in JOURNAL.md S310).

## Owner directive (2026-12-05, evening): G2.RATE roll/pitch tuning pass, then a new freeze; G4 chatter probe (act on it at the next launch)
Why: roll/pitch PM misses 45 deg by only 0.2-1.7 deg while GM keeps 1.8-3.5 dB spare and DM is 8x its limit, so a
small, physically-grounded change is likely enough. Lead found by the owner's check: every P6 INDI flight ran
MC_INDI_ACT_TC 0.05 (the un-identified default; build/g2_rate_s330/roll_800_s1/z.ulg) while the quad5in motors are
0.033 s. D-ACTC-RULE / D-OWNER-Q28 set ACT_TC = identified tau; the v1 airframe file had 0.033, the P6 4040 file on
pr/indi-control does not set it (same class of omission as MC_INDI_THR_HOV, Q50). The rate lead scales with ACT_TC,
so the lead is 1.5x the designed value, and Q26 already failed at ACT_TC x1.5 (results/q26_actc_s207).
1. **Firmware freeze lifted for the INDI rate/attitude tuning only** (airframe 4040 parameter defaults; no code
   change, no new parameter). A new freeze is declared when roll/pitch G2.RATE pass both keys; record the binary.
2. **Step 1, the omission (amended after the owner's full parameter audit, same evening).** The P6 refactor removed
   MC_INDI_ID_OK and halved the K defaults, "INDI values in the INDI airframe" (DECISIONS, P6 refactor entry), but
   4040 never got them, and run_scenario.py's `setdefault("MC_INDI_ID_OK", "1")` is a no-op on the P6 build. So
   every P6 INDI flight ran the un-identified set. Flown P6 vs v1 (build/g2_rate_s330/roll_800_s1/z.ulg vs
   results/g3_pretest_s227/run_000 and g2_outer_freeze_s163):
   | param | P6 flown | v1 flown / identified | note |
   |---|---|---|---|
   | MC_INDI_ACT_TC | 0.05 | 0.033 | D-ACTC-RULE |
   | MC_INDI_K_R / K_P / K_Y | 10 / 10 / 10 | 20 / 20 / 20 (ID_OK 1) | halved, un-identified |
   | MC_INDI_ROLL_P / PITCH_P | 6.5 / 6.5 | 8.0 / 8.0 (v1 flew stock MC_ROLL_P/PITCH_P of 4040) | stock default, not 4040's |
   | MC_INDI_YAW_P | 2.8 | 3.0 (stock MC_YAW_P of 4040) | stock default, not 4040's |
   | MC_INDI_W_MAX | 2700, only from bench/params/quad5in_indi_g1.params | 2700 in the v1 4040 file | shipped 4040 has 0: flown != shipped |
   Fine as is: G1/G2_Y (firmware defaults = quad5in values), THR_HOV/THR_MIN, Z gains, speed/tilt limits (= stock),
   XY_P/XY_VP (v1 values), LEAD, DELAY, ERPM_DLY, ACT_BLD, YAW_WT, YAW_CUT.
   Action (CORRECTED 13:10 by the owner after reading the S335 grid; supersedes the "restore all five" text and any
   cross-session message saying "stop the grid"): the S335 step-2 grid stands and continues within its budget. It
   shows PM rises as K falls (ACT_TC 0.033: K 10 -> 44.1, K 8.5 -> 46.2, K 7 -> ~49 deg), so v1's K 20 is NOT to be
   restored for G2. Instead:
   a) W_MAX: set MC_INDI_W_MAX 2700 in 4040 (shipped = flown). ACT_TC 0.033 already done (715240e744).
   b) K is a trade-off, not an omission any more: K 7 is a 1.1 Hz rate bandwidth (v1 flew 20). OWNER CHOICE
      (2026-12-05, after the S335 grid): **prefer responsiveness.** Do not declare the freeze on G2.RATE alone.
      - Pick the HIGHEST K that meets the gate limit PM >= 45 deg (not the 46 deg pre-test target) on the full
        roll/pitch cell set, both keys. K 8.5 gave 46.2 at 800 Hz: fly 8.5 at 400/267 Hz and pitch first (about 4
        flights); use 7 only if 8.5 misses 45 somewhere.
      - Before the freeze, fly that K on one G2.STEP_RP pre-test and one G5.2 seed (old K 10 = reference).
      - If tracking passes: freeze there. If tracking fails at that K but passes at a higher K: freeze at the lowest
        K that passes tracking, close G2.RATE roll/pitch NOT PASSED with its PM and the PID values (rule A), and record
        the K 7 / 8.5 PM points as information. Responsiveness wins; do not ask.
      - Only if tracking fails at every K up to 20: write an owner question with the table.
      - Record the choice as D-OWNER-K-RESPONSIVE. Supersedes the "freeze after item 4a" step of D-OWNER-ACTC-TUNE.
   c) Attitude P: keep 6.5 / 6.5 / 2.8 (do not change them in the grid). Record in the report that they are the stock
      defaults, not 4040's stock tuning (8.0 / 3.0), and that v1 flew 8.0 / 3.0 through the stock attitude loop.
3. **Step 2, only if step 1 is not enough.** Bounded tuning grid, at most about 12 pre-test flights on roll_800_s1:
   MC_INDI_LEAD, MC_INDI_K_R/K_P, MC_INDI_ROLL_P/PITCH_P, each within +-30 % of its shipped value, one or two at a
   time. Target PM >= 46 deg (1 deg headroom) with GM >= 6 dB on all three rates. Stop after the budget and write a
   question with the best point found; do not widen the grid on your own. No change to gyro filters or limits.
4. **Re-fly.** G2.RATE roll/pitch full cell set (800/400/267 Hz, 2 seeds) on the new config, both keys; PID cells
   are not re-flown (unchanged). Then, by the Q50 precedent (rule C), re-fly every DONE P6 INDI row on the frozen
   config. Pause the remaining Q50 re-fly now and fold it into this one re-fly, so rows are flown once on the final
   config. G4.PROFILES is in the list (the lead feeds motor noise: R20/R4 must still pass).
5. **G4.CHATTER, Q52 switched to option D** (overrides item 6 of the morning directive for Q52 only). Reopen the
   cruise rows: on the new frozen config, re-score cruise chatter as written, plus one bounded probe flight with the
   setpoint stream at a different rate (e.g. 50 Hz instead of ~33 Hz), INDI and PID same seed. If the line moves to
   the new rate, report it as the setpoint stream passed through (cause shown on a log); the verdict stays as
   written (NOT PASSED if still flagged), with the PID value. No firmware change from this probe.
6. Digest lines for items 2-5; the D-AUTO-A-G2RATE entry is superseded if roll/pitch pass.
6b. **Item 4 also covers FAILED rows flown on the old config** (owner, 2026-12-05): re-fly P6.G2.ACCEL z (3 seeds,
   same scorer as keyed S335) and P6.G5.2 on the frozen config; the accel loop sits on the rate loop, so K and ACT_TC
   change its margins. Then decide G2.ACCEL xy and G2.ATT from those cells. Every gate verdict in v2 must come from
   the frozen config; rows not re-flown are listed with the reason (G3.WIND_PID: PID only; G5.10: skipped).
7. **Stop this from recurring.** bench/g7_defaults_diff.py (the v1 G7(c) check) still reads the removed v1 module
   yamls, so it never ran on P6. Point it at mc_indi_control_params.yaml and the P6 4040 file, and extend it to compare
   the initial parameters of a flown log against the shipped airframe (flown != shipped is a class (ii) mismatch).
   Run it on the first log of the new frozen config before the re-fly starts, and on the final evidence set. Also
   drop the dead MC_INDI_ID_OK setdefault in run_scenario.py and stop injecting W_MAX from the bench file once 4040
   sets it (no bench-only value may hide a shipped default).

Q55 closed S340 (owner answer: STEP_RP A, freeze at K 8.5; DECISIONS D-FREEZE-K85; full text in JOURNAL.md S340).

Q56 and Q57 closed S347 (owner answers 2026-12-06: Q56 B, entry demand rate-limited, stopping distance reported; Q57
literature first, then B as fallback; one unfreeze, one re-fly, new freeze, then B150; DECISIONS D-OWNER-Q56 / D-OWNER-Q57,
D-Q56-ENTRY; full text in JOURNAL.md S347).

## Owner amendment (2026-12-06): Q57 point 4, G3 item-2 step (act on it at the next launch)
Replaces point 4 of OWNER ANSWER Q57 ("not part of this answer"). Inside the same unfreeze window, no firmware change.
Cause analysis: results/p6_g3_pre/OSC016_017_CAUSE.md.
a) 017 probe: re-fly draw 017 with wind off, and once with vibration injection off, INDI and PID same seed (about 2-4
   flights, at most one session). Goal: find the source of the common 1.5 Hz input (sim plant, vibration injection, or
   stock EKF/pos loop) and check whether INDI still amplifies it (~x5.5).
b) If the input vanishes without vibration: report 017 as a test set-up effect; the verdict stays as scored (no scorer
   change). If it persists and INDI amplifies it: no 1.5 Hz notch tuned to one draw, and no measurement_cutoff_hz cut on
   its own (adds lag to a loop already short of margin). Check on the probe logs whether the cause is the
   acceleration-loop margin (G2.ATT xy FAILED, PM 30.5-34 deg), then write an owner question with that evidence before
   any firmware change.
c) 016 stays counted as an item 2 failure per D-AUTO-C-G3ITEM2; the report gives the cause (sharper lemniscate tracking
   from jerk -> body-rate feed-forward, energy below 2 Hz at the band edge, not an oscillation). No interior-peak guard
   in the detector (it would also hide 017). A tracking-error detector with a ~1 Hz band edge is a later GATES change,
   not P6.

## Owner directive (2026-12-06 evening): REFLY2 G5.8 link and G4 chatter verdicts (closed S379: item 1 G5.8 link PASS 3/3 both keys per D-OWNER-Q48, SCORES_G5B.md; item 2 D-OWNER-G4CHATTER)
Applies to the P6.REFLY2 scores (results/p6_refly2/SCORES_G5B.md, SCORES_G4.md). No firmware change, no re-fly.
1. **G5.8 link loss: re-score under D-OWNER-Q48.** The REFLY2 G5B scoring used the Q47 C reference (last logged
   hb_gcs sample + 3 s), which Q48 superseded on 2026-12-04. The row reference is the gcs_connection_lost flag rise.
   On linkq1-3 the exit is 0.010 s after the flag on key 2, i.e. PASS 3/3; confirm with key 1 on the same reference
   (or state why key 1 cannot use it), and keep the old-reference values (1.014 / 1.013 s) beside it as in S310.
   Record it as an application of D-OWNER-Q48, not as a new decision; update SCORES_G5B.md and the G5B leaf/row
   status accordingly. Check that no other REFLY2 or P6 row still uses a reference an owner answer has replaced.
2. **G4 cruise chatter: accepted as a harness artefact.** The 33.3 Hz line is the ~33 Hz trajectory setpoint stream
   passed through by INDI (S346 probe: at a 50 Hz stream the 33.3 Hz line disappears, a 50 Hz component appears, and
   no window is flagged). This overrides item 6 of the 2026-12-05 morning directive and item 5 of the evening directive
   for this row: G4.CHATTER cruise is PASSED with a stated limit (harness setpoint rate), hover PASS 9/9 as scored.
   P6.G4.CHATTER and P6.REFLY2.G4 are closed PASS on that basis (G4.PROFILES PASS 18/18). Write D-OWNER-G4CHATTER
   in DECISIONS (supersedes D-AUTO-A-G4CHATTER), a GATES note, and one digest line. The report (v2) states plainly:
   strict detector flags 9/9 cruise cells at 33.3 Hz (RMS ~8e-4 vs 5e-4); line follows the setpoint stream (cause shown
   on a log); stock PID shows the same line at 5.0e-4 (not sustained); outlook: setpoint interpolation/filtering in
   the mode for low-rate offboard streams. No firmware change in this freeze.

## Moved S432 (2026-12-12): Q60, Q61 (closed)
## Q60 (S429, 2026-12-11): report v3 scope (directive 2026-12-08, last step). Blocking only the report; DONE created. CLOSED 2026-12-12.
Owner answer 2026-12-12 (all parts, Q60 closed):
- Main question: **B**, results-first rewrite around the INDI vs PID comparison (~5 sessions). Same review economy as
  v2 (one tech reviewer, one fix pass, targeted re-check of BLOCKER/MAJOR only). Written after the G3 re-fly verdict
  (Q62) and the Q61 Part 1 re-score, so v3 carries the final verdicts; no DONE between the G3 verdict and v3.
- Side question 1: no unfreeze (owner decision 2026-12-12, recorded under Q61). STEP_RP handled by the 2026-12-12
  directive item 1 (shaped step).
- Side question 2: superseded by the 2026-12-12 directive item 3 (G3 investigated, fixed, re-flown on the final
  freeze) and Q62. G5.11 removed by the same directive (no re-fly).
Context: directive steps 0-5 are done (PLAN P8 37/37). Tuning: model-based gains, training/held-out, +-20 % sensitivity
(design/tuning/TUNING_RESULTS.md), freeze 8bd32ce9 (set F). Tuned PID with the same method (design/tuning/
PID_TUNING_RESULTS.md). Comparison (results/p84b_campaign/COMPARISON.md): INDI horizontal RMS 0.33-0.60 of tuned PID in
every lemniscate, corner, wind and payload cell (seed ranges never overlap), gap holds with wind; PID matches INDI in z
(inside seed spread); vel step INDI settles 0.96 vs 4.8 s but dips 12 vs 4.5 cm in z. Gates re-flown on the new tuning
(results/p85_verdicts/VERDICTS.md): INDI 9/11 rows PASSED (G2.ACCEL xy and G5.2 now pass; were NOT PASSED in v2);
NOT PASSED: G2.ACCEL z (one cell invalid on the cross-check, PID also has one invalid z cell), G2.STEP_RP (overshoot
~16 %, was 4-5.5 %: a regression of set F's faster attitude loop). Robustness rows (G3, G5.10, G5.11) not re-flown.
Options:
A (recommended) v3 = v2 PDF plus one chapter "Tuning against a tuned PID" (method, held-out, sensitivity, comparison
  set with its figures, step-5 gate table), verdict tables switched to the P8.5 rows with P6 beside them, robustness rows
  marked "not re-flown on the new tuning", STEP_RP regression and XY_VP 2.88 (digest S421) as stated limits. Same review
  economy as v2 (one tech reviewer, one fix pass, targeted re-check). About 2-3 sessions.
B) results-first rewrite around the INDI vs PID comparison (more pages, ~5 sessions).
C) no PDF: a short addendum (~10 pages) next to v2.
Side questions (answer if you want them): (1) unfreeze to fix STEP_RP overshoot (attitude/rate-ff retune, then re-fly
G2 + G5 rows)? I recommend no, report it as a limit. (2) Re-fly G3/G5.11 on the new tuning? I recommend not before v3.
Meanwhile: nothing; DONE is created as the directive says. Blocked: report v3 only.

## Q61 (2026-12-12): test design of the two NOT PASSED rows, G2.ACCEL z and G2.STEP_RP. No unfreeze.
CLOSED 2026-12-12. Owner answer 2026-12-12: Part 1 (G2.ACCEL z) **A**; Part 2 superseded by the 2026-12-12 directive item 1.
Owner decision 2026-12-12: no unfreeze; freeze D-FREEZE-8bd32ce9 (set F) stays (answers Q60 side question 1: no).
Both parts are test decisions only, re-scored from the existing build/p85 logs (plus one flight in 1B). Each is decided
before any re-score, same rule for INDI and PID (directive 2026-12-08 test-change rules). Q60 still open (answered later 2026-12-12: B).

### Part 1: G2.ACCEL z (results/p85_g2/SCORES.md, D-AUTO-C-P85ACCELZ)
Owner answer 2026-12-12: **A**. Scorer amended to the GATES text (PM within 10 deg, GM within 3 dB; a per-bin breach is
reported and explained in ANOMALIES.md before the cell counts, not INVALID). Re-score the P8.5 z logs of both stacks
(P6 z cells as history), no flight; code review as second key; record "Owner amendment Q61 G2.ACCEL z" in GATES with
the original criterion and result beside the new one. Not blocked by G3: may be done before the Q62 work.
Facts: 3/4 cells PASS, z s2 INVALID on the cross-check only (worst 2.34 dB vs 1.5 dB tolerance, bins <= 3 Hz); its
margins PM 60.75 deg, GM 16.17 dB, DM 238.5 ms would pass; all 4 cells PM 59.5-61.6 deg, GM 16.2 dB. The cross-check
compares measured -c/a with the analytic position/velocity law F from the logged gains: it tests the estimator's
structure assumption, not stability. The 1.5 dB / 10 deg per-bin tolerance is a scorer constant
(bench/g2_accel_cell.py XCHK_MAG_DB, XCHK_PHASE_DEG), not in GATES. GATES G2 "Cross-check with the linear model" says:
PM within 10 deg and GM within 3 dB, or the difference explained in ANOMALIES.md before the result is used (explain or
block, not invalid). Tuned PID: 2/3 z cells valid, s3 INVALID on the same check (phase 12.3 vs 10 deg), so reason (ii) holds.
Options:
A (recommended) amend the scorer to the GATES text (reason iii/iv): cross-check on PM within 10 deg and GM within 3 dB;
  a per-bin breach is reported and must be explained in ANOMALIES.md before the cell counts, not made INVALID. Re-score
  the P8.5 z logs of both stacks (and, as history, the P6 z cells), no flight; code review as the row's second key.
  Record as "Owner amendment Q61 G2.ACCEL z" in GATES with the original criterion and result beside the new one.
B) keep the 1.5 dB tolerance; s2 counts as invalid (GATES: invalid = re-fly); fly one new seed (s4) on the freeze
  binary, same cell; the row is decided on the valid cells. One flight.
C) no change: G2.ACCEL z stays NOT PASSED as written, stated in the report.

### Part 2: G2.STEP_RP (results/p85_g2/SCORES.md, D-P85-STEPRP-NOAMEND)
SUPERSEDED 2026-12-12 by the owner directive below (item 1); kept for the record.
Facts: 0/6, overshoot 15.8-17.0 % (limit 5 %), never settles inside +-2 % of a_sp (limit 450 ms), steady gap
5.8-6.9 %, both keys agree. The 1.5 s open hold reaches ~4 m/s; drag rises like a ramp and leaves a steady error
larger than the 2 % band, so settle cannot pass even with no overshoot. The limits come from the stock PID attitude
step (412 ms x 1.1) on a different test; no PID reference exists on this test (no driver), so reason (ii) cannot be
checked. The overshoot is real: P6 (att P 6.5) 4-5.5 %, set F (att P 9) ~16 %; attitude-loop PM at att P 9-10 is
44-46 deg (model only), and by the second-order rule of thumb PM ~45-50 deg goes with ~16-25 % overshoot, <= 5 % needs
~65-70 deg (approximation, not measured on this loop). It is the cost of the responsive tuning (D-OWNER-K-RESPONSIVE).
Note: Q55 (owner) chose scoring against the setpoint, not a final value, and called a drag-gap fail "a real INDI
finding, not a test defect". Option A below reverses that part of Q55.
Options:
A (recommended) amend the settle only (reason iv): 2 % settle measured against the final value (mean of the last 0.5 s
  of the hold); overshoot stays against a_sp, limits unchanged; the steady gap is reported beside it as the Q55 drag
  finding. Re-score the 6 P8.5 logs with both keys, no flight. Verdict stays NOT PASSED on overshoot; the report states
  the ~16 % overshoot on a raw (unshaped) acceleration step as a limit of set F, with the PM/overshoot trade-off.
B) no amendment: STEP_RP NOT PASSED as written (overshoot, settle, gap), same stated limit of set F.
Meanwhile: nothing; DONE stays. Blocked: these two rows' final text in report v3 only.
