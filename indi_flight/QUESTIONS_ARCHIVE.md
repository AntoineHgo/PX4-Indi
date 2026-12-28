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

## Moved (2026-12-13 trim): closed parts of QUESTIONS.md, verbatim, original line numbers in brackets

[QUESTIONS.md lines 42-48]
6. **Open questions now.** Settle Q51 (rule B (i), option A), Q52 (rule A, option A: NOT PASSED in cruise with the
   PID 33.3 Hz value; no probe), Q53 (rule B (ii)+(iii), option A) and Q54 (rule A, option A: key-2 margin script
   first, yaw re-flown at higher amplitude) under this directive, and close them as usual. Q49 and Q50 stay open
   for the owner.

Q49 and Q50 closed S334 (owner answers A and A; DECISIONS D-OWNER-Q49, D-OWNER-Q50; full text in JOURNAL.md S334).
Q51-Q54 closed S334 (settled by the owner directive 2026-12-05 item 6; DECISIONS D-AUTO-*; full text in JOURNAL.md S334).

[QUESTIONS.md lines 51-95]
- Rule B (i), P6.G2.ACCEL z: coherence rule applied as written (b4e8fe22d1, keyed); re-score: margins unchanged,
  s1/s3 still invalid on the cross-check, NOT PASSED as written; D-AUTO-B-G2ACCELZ (Q51).
- Rule A (item 6), P6.G4.CHATTER cruise: NOT PASSED, PID line at floor not sustained; D-AUTO-A-G4CHATTER (Q52).
- Rule B (ii)+(iii), P6.G5.7: N1 tilt jump for INDI edges, PASS 4/4 both keys; D-AUTO-B-G57 (Q53).
- Rule A, P6.G2.RATE roll/pitch: NOT PASSED (PM 43.3-44.8 both keys; PID 40.8/42.1), yaw re-fly pending; D-AUTO-A-G2RATE (Q54).
  SUPERSEDED S335 (evening item 6): roll/pitch PASS 10/10 on the new freeze, results/p6_g2_rate_s335.
- Evening directive item 2, ACT_TC 0.033 (fix): PM 44.1/44.2, not enough; D-OWNER-ACTC-TUNE.
- Evening directive item 3, grid: K_R=K_P 7.0 (-30 %) PM 48.8-49.4 deg in 6 flights; full set PASS 10/10 (PM 48.6-49.5), freeze declared; D-OWNER-ACTC-TUNE.
- Rule B (i), P6.G2.RATE yaw: loop break at Ue = (1 + j w G2/G1) U (A-69), key 1 done, key 2 pending; D-AUTO-B-G2RATEYAW.
- Evening item 2b (owner 13:10), K: highest K with PM >= 45 is 8.5 (10/10 both keys); K 7 freeze suspended; G5.2 s1 passes, STEP_RP fails at every K (drag) -> Q55; D-OWNER-K-RESPONSIVE.
- Rule B (i), P6.G2.RATE yaw Ue break: key 2 AGREES (S337, dea7c7f6c7); D-AUTO-B-G2RATEYAW.
- Rule C (per D-AUTO-B-G2ACCELZ), P6.G2.RATE coherence: incoherent crossover lines dropped, yaw 5/5 valid, margins
  unchanged (old config, re-fly decides); key 2 AGREES 17/17; roll/pitch validity rests on the band-edge clause
  min(2, excited lines) (flat 2 invalidates all 10 by construction): please mark; D-AUTO-C-G2RATECOH. [owner: seen, accepted 2026-12-05]
- Rule B (i), P6.G2.RATE hole windows: hole_report.py numpy-2 uint8 crash fixed (e7ab756da0), key 2 AGREES
  (287c4808d9); no limit or logic change; D-AUTO-B-HOLEREPORT.
- Rule B (ii), P6.G2.STEP_YAW: setpoint source trajectory_setpoint (9ce4a7dab7), key 2 AGREES; PASS 3/3; D-AUTO-B-G2STEPYAW.
- Rule B (iii), P6.G3 early-exit runs (rpm loss -> stock): wrapper g3_checks_early_exit.py, item 1 over fault..exit+5 s,
  items 2-5 NOT REACHED, other runs byte-identical; key 2 found MAJOR (drop from ground row), fixed 1877c78f19, key 2
  of the fix AGREES (S346, CHECKER_EXIT_FIX_KEY2.md, 2 MINOR); D-AUTO-B-G3EXIT.
- Rule C (per D-OWNER-Q34-Q35, v1 draw 3), P6.G3 pre 016/017 item 2: INDI-only 2 Hz band-edge flags (016 lemniscate
  content, 017 real 1.5 Hz hold cycle ~6.5 deg/s vs limit 5) counted as item 2 failures, no test change; D-AUTO-C-G3ITEM2.
- Evening directive item 5, P6.G4.CHATTER cruise 50 Hz probe (S346, results/p6_g4_chatter50_s346): INDI 33.3 Hz line
  falls 5.8e-4 -> 8e-5 at a 50 Hz stream, 50 Hz component appears (2.7e-4, not flagged): setpoint stream passed through
  (one seed, jittered 50 Hz grid). Verdict stays NOT PASSED as written (PID 33 Hz line 4.96e-4); D-AUTO-A-G4CHATTER.

- Rule C, P6.REFLY2.G4 key agreement (S369): judged as S337 (both keys on limits, no relative tolerance), 18/18
  both keys; chatter cruise NOT PASSED as S337. D-AUTO-C-G4AGREE.
- Rule A, P6.REFLY2.G5A G5.2 s1: NOT PASSED 2/3, x settle INDI 4.06 s vs PID 4.30 s (limit 4 s), both keys;
  D-AUTO-A-G52.
- Owner directive 2026-12-06 evening item 2, P6.G4.CHATTER + P6.REFLY2.G4: cruise PASSED with stated limit (harness
  setpoint rate); D-OWNER-G4CHATTER supersedes D-AUTO-A-G4CHATTER.
- Owner directive 2026-12-06 evening item 1, P6.REFLY2.G5B G5.8 link: PASS 3/3 both keys on the Q48 flag reference
  (exit 0.010 s; old ref 1/3 kept); application of D-OWNER-Q48. S337 SCORES_G5_N.md lines 64/123 still word the row
  on Q47 C (PLAN P6.G5.8 already Q48 PASS): wording only.
- Rule B (iii), P6.G3.B150 early-exit draws, key 2 (S394): independent key-2 wrapper e6267c639b, review AGREES; keys agree
  16/16; drop/excursion cut at RTL start as GATES item 1 (whole window would flip 11 draws, reported); D-AUTO-B-G3EXIT.
- Rule B (i), P6.G3 item 2: key 1 re-scored with --skip-nav-change as GATES Q27 item 6 states (post step omitted it;
  11/14 key disagreements); D-AUTO-B-G3NAVSKIP.
- Rule C (per S199 counting), P6.G3 item 2 near-limit key disagreement (INDI 10 34 74, PID 21 so far): counted as
  failures; D-AUTO-C-G3ITEM2KEYS.
- Rule C (per S378 G2.RATE hole basis, orchestrator's own: please mark), P6.G5.N4 REFLY2 holes: only indi_control_status
  gaps (not a GATES topic), GATES topics < 0.1 %; N4 stays PASS; D-AUTO-C-N4HOLES.
- P6.G3.B150 final: NOT PASSED (items 1, 2, 4, 5; INDI-only on draws 0-59 except item 4), PID60 reported;
  results/p6_g3_b150/SCORES_P6_G3.md. P6.G5.2 leaf corrected to FAILED (REFLY2 2/3, D-AUTO-A-G52).

[QUESTIONS.md lines 105-189]
## Owner directive (2026-12-08): trim the working set, then a principled INDI tuning against a well-tuned PID (act on it at the next launch)
Why: report v2 shows the INDI inner loop works (angular acceleration estimate matches truth; xy acceleration follows
its setpoint closely on the lemniscate, results/tracking_nominal/outer_lemniscate_accel.png), but the vehicle-level
results do not show it: lemniscate horizontal RMS 0.17 m (max 0.36 m) with the path outside the reference, z lagging,
xy acceleration-loop PM 31 deg. The gap is in the outer loop and the thrust path, not in INDI itself. Goal: a very good,
not overfitted, INDI tuning that shows what INDI brings over a correctly tuned PID. Robustness work (G3 campaign, EKF
reset, saturation step, faults) is paused: no new flights or analysis on it in this directive, verdicts stay as they are.

### Step 0: trim the working set (before any flight)
Every session re-reads its context; JOURNAL.md (404 kB), DECISIONS.md (199 kB), GATES.md (109 kB), QUESTIONS.md
(48 kB), ANOMALIES_CLOSED.md are mostly closed history.
a) Move closed history to archive files (JOURNAL_ARCHIVE.md, DECISIONS_ARCHIVE.md, QUESTIONS_ARCHIVE.md, ...): keep in
   the live files only what this directive and the open rows need (active decisions, current freeze, open questions,
   current GATES rows and amendments). Leave a one-line pointer per archived block. Move, do not delete; git keeps all.
b) DECISIONS.md: keep the decisions still in force as a short index (id, one line, pointer); superseded ones go to the
   archive.
c) Sessions must not read archive files unless a row needs a specific entry (grep, not full read). State this in
   README/STATE.
d) Results: no deletion. Optionally list result folders no longer referenced by PLAN.tsv or the v2 report in
   results/UNREFERENCED.md for the owner; do not remove them.
e) One commit, then check that the next session starts with a smaller context (report the size before/after).

### Step 1: diagnose from the logs already flown (no flight)
Use bench/plot_tracking.py and results/tracking_nominal/ (commit them). Write a short note with figures:
a) **xy tracking budget on the lemniscate.** The achieved acceleration tracks the acceleration setpoint, yet the path
   overshoots outward (x 5.1 vs 5.0 m, y 2.7 vs 2.5 m). So the setpoint itself is too large/late. Split the
   acceleration setpoint into trajectory feed-forward and position/velocity feedback, plot both: is the feed-forward
   used in full and on time (POS_DLY, POS_LPF, POS_TB, the 33 Hz offboard stream), and does feedback do most of the work?
   Check whether the outward overshoot is closed-loop peaking (lemniscate at ~0.27 Hz is near the 0.4 Hz crossover with
   PM 31 deg).
b) **z / thrust path.** z acceleration lags its setpoint by about 0.25 s on the lemniscate, and the velocity step
   shows a 4 cm altitude dip at each tilt transient (vz -0.18 m/s). Find where the collective/tilt coupling loses
   time (thrust increment from filtered specific force, tilt compensation, ACT_TC, z gains).
c) **Roll/pitch acceleration step (STEP_RP).** During the 1.5 s hold the roll setpoint rises from 15 to 22 deg as the
   controller adds tilt against drag. Check whether the 8-9 % "steady gap" is a definition mismatch (specific force vs
   kinematic acceleration under growing drag) rather than a controller defect.
d) **Yaw.** Inner step log shows a constant ~1.3 deg yaw offset (setpoint 91.1, truth 89.8). Say whether it is
   estimate vs truth or a controller steady-state error.
e) **PID reference.** State how the stock PID used as reference is tuned today (stock 4040 values, not tuned for
   quad5in?) and its margins on the same break points where they exist.
f) **STOP after step 1.** Commit the note and its figures, write an owner question (WAIT_OWNER) summarising the
   diagnosis and the proposed tuning plan for steps 2-4 (gains to change, flight budget), and wait. Do not start
   step 2 before the owner answers. Do not create `DONE` here.

### Step 2: tuning method (the core of this directive; only after the owner answers the step 1 question)
Firmware freeze lifted for tuning and for fixes found in step 1 (small, unit-tested changes; stock code still
untouched). One new freeze at the end.
a) **Design from the model, then verify.** With INDI the xy acceleration loop is close to unity with a delay; use this
   to set the outer gains analytically (velocity and position bandwidth from the measured acceleration-loop bandwidth
   and delay, bandwidth separation about 3-5x between loops, target PM >= 45 deg and GM >= 6 dB at each break point).
   Then confirm the margins by the existing break-point measurement. Same for z. Record the design calculation.
b) **Feed-forward first, feedback second.** Get the trajectory feed-forward exact and on time before raising feedback
   gains; feedback should only correct residuals.
c) **No overfitting.** Tune on a training set, judge on a held-out set:
   - training: velocity step 2 m/s, lemniscate 10x5 m at one speed, hover, seeds 1-2;
   - held-out (never used to choose gains): lemniscate at a second speed and size, a different path (e.g. circle or
     square with corners), seed 3, light wind (e.g. 3 m/s steady + light turbulence);
   - sensitivity: each final gain +-20 % must degrade the held-out scores smoothly (no cliff), and hold margins;
   - prefer round, physically explained values; no gain chosen for one seed or one manoeuvre.
d) **Budget.** About 30 tuning flights for INDI; stop and write an owner question with the best point and the
   table if targets are not met.

### Step 3: a correctly tuned PID reference
The comparison is only meaningful against a PID tuned with the same care.
a) Tune the stock PID stack for quad5in with the same method and budget (rate loop via mc_autotune_attitude_control
   or the same margin targets, then velocity/position loops with the same bandwidth-separation rule), same
   feed-forward available (stock offboard accepts acceleration feed-forward), same setpoint stream, same targets
   (PM >= 45 deg, GM >= 6 dB). Stock code unchanged: parameters only, in a separate PID params file.
b) Record the PID tuning in the same format as INDI's, so a reader sees both had equal effort.
c) Keep the old stock-default PID results as a second reference only.

### Step 4: comparison set (the showcase)
Same manoeuvres, same seeds, same setpoint stream, INDI vs tuned PID, both on their final tuning:
a) nominal tracking at increasing aggressiveness (lemniscate at 3 speeds up to about 40 deg tilt, velocity steps, a
   path with corners): position, velocity, attitude and acceleration vs setpoint, error vs time;
b) disturbance rejection, the classic INDI benefit, kept nominal (not the fault campaign): steady wind and gusts at a
   few levels, a step wind gust in hover, a payload mass change (e.g. +20 %) without re-tuning;
c) one summary figure: tracking RMS / max error vs aggressiveness and vs wind level, both stacks.
Report the result whatever it is: if tuned PID matches INDI somewhere, say so.

### Step 5: gates touched by tuning
Re-fly and re-score the rows the tuning changes (G2 margins and steps, G4 profiles, G5.2, G5.3, G5.5) on the new
freeze, both stacks. Test changes follow the amendment rules below. Rows of the paused robustness work keep their
current verdicts, marked "not re-flown on the new tuning".


[QUESTIONS.md lines 198-217]
Done: tuning note (design, training/held-out scores, sensitivity), tuned PID note, comparison set with figures, gate
rows of step 5 re-scored. Then write an owner question proposing the report v3 scope (do not start it). Then `DONE`.

Q58 closed S403 (owner answer A amended 2026-12-09; DECISIONS D-OWNER-Q58; full text in JOURNAL.md S403).

Q59 closed S418 (owner answer A + vel-step log diagnosis first, 2026-12-10; DECISIONS D-OWNER-Q59; full text in JOURNAL.md S418).

## Owner digest, not blocking (S421)
- D-OWNER-Q59 step 4, P8.2.f3 freeze: set F frozen (XY_VP 2.4). Step 3 showed XY_VP 2.88 removes the vel-step plateau
  (PM 48, GM 7.3 one seed) but its own +20 % point is untested: kept as report limit + remedy. Say if you prefer
  2.88 (then P8.5 re-flies on it); D-FREEZE-F.
- Directive 2026-12-08 test-change rule, G5.2 xy settle band max(2 % d, 0.10 m) as z, decided before the P8.5 re-score
  (reason ii: tuned PID x settle 6.0 s; reason i checked on calm pre-step hover); D-AMEND-G52-XYBAND.
- Rule C (per D-AUTO-C-N4HOLES), P8.5 G2.RATE: hole FAILs only on indi_control_status, margins 15/15 stand; D-AUTO-C-P85HOLES.
- Rule C (per D-AUTO-B-G2ACCELZ), P8.5 G2.ACCEL z: s2 INVALID on cross-check 2.34 vs 1.5 dB (margins would pass), NOT
  PASSED as written, 3/4; D-AUTO-C-P85ACCELZ. STEP_RP: no steady-gap amendment, fails on overshoot 16 %; D-P85-STEPRP-NOAMEND.

Q60 (answer B, report v3 results-first after the G3 re-fly) and Q61 (Part 1 A, Part 2 superseded; no unfreeze) closed S432;
full text in QUESTIONS_ARCHIVE.md; DECISIONS D-OWNER-Q60, D-OWNER-Q61.


[QUESTIONS.md lines 226-257]

### 1. G2.STEP_RP: shaped acceleration step (replaces the Q55 raw step as the pass test)
Reason: the mode receives jerk-limited setpoints in use (stock trajectory generation); the raw step measured a 16 %
overshoot that no real setpoint produces, and its settle against a_sp can never pass under the drag gap (ramp
disturbance, 5.8-6.9 %), whatever the tuning. Same shaping precedent as G5.2/G5.3M (D-OWNER-Q43).
- Input: same flight and axis as Q55; acceleration setpoint rises from 0 to a_sp = g tan 15 deg = 2.6277 m/s^2 at
  constant jerk MPC_JERK_AUTO = 4.0 m/s^3 (stock default, ramp 0.66 s), then holds a_sp for 1.5 s after the ramp end.
- Pass, every seed: overshoot (max - a_sp)/a_sp <= 5 % (against the setpoint, as Q55); 2 % settle measured from the
  ramp end, against the final value (mean of the last 0.5 s of the hold) <= 450 ms. Limits unchanged.
- Reported, not pass: steady gap vs a_sp (the Q55 drag finding stays a stated INDI finding); raw-step P8.5 results
  (overshoot 15.8-17.0 %) as the damping indicator of set F; one seed per axis at MPC_JERK_MAX = 8 m/s^3 (stock manual
  jerk, ramp 0.33 s), reported only. Truth signal and filter as Q55.
- Prediction (no flight, linear superposition of the 6 P8.5 raw-step logs, scratch script, not a scorer): jerk 4:
  overshoot vs a_sp -1.4..-0.1 %, settle from ramp end 414-425 ms (close to 450: may fail); jerk 8: overshoot 8.3-9.7 %.
- Work: driver option for the shaped step; both step scorers (key 1, key 2) get the shaped mode, synthetic self-tests
  break-checked; flights roll/pitch seeds 1-3 at jerk 4 + roll/pitch seed 1 at jerk 8, freeze 8bd32ce9 binary.

### 2. G5.11 (EKF reset in hold): row removed, xy and yaw (owner decision 2026-12-12)
Reason (iii), as found under Q49 (D-Q49-FALLBACK-B): the SITL reset is not persistent (the EKF pulls the estimate back
to GNSS within 2-5 s even at param3 0.05), so the xy truth excursion measures the estimator's correction, not the
controller; both stacks fail it for opposite reasons. The yaw part is dropped with it by owner decision (it passed 3/3
on the P6 freeze); no re-fly, no scorer work.
- Record as "Owner amendment 2026-12-12 G5.11 (removed)" in GATES and DECISIONS; the original definition and both
  stacks' results stay as history (xy INDI 0.771 m, stock Hold 0.530 m, limit 0.5 m, both FAIL; yaw PASS 3/3).
  PLAN.tsv: P6.G5.11 marked removed by owner decision, not PASSED.
- Report (behaviour only, no verdict): INDI shifts its hold point by the reset delta (SetpointHold rebase, in the
  module since 22d74d160c, 2026-12-04, as stock Position mode's FlightTaskManualAcceleration reset handler), so the
  reset causes no motion and the vehicle then follows the estimate as the EKF corrects it (~1 m final truth offset);
  stock Hold keeps its global target and flies back. Table from the S342 seed-1 logs (old freeze 356c9d3a): truth
  0-1 s INDI 0.02 m / Hold 0.30 m (tilt 9.8 deg), final INDI ~0.96 m / Hold 0.06 m. Stock Position mode not flown
  (behaviour inferred from code). Unit test EstimatorResetsTest covers the reset handling.


[QUESTIONS.md lines 259-269]
G3 (B150) was flown on freeze 0986b4b7: 4 LOC (draws 58, 70, 103, 140, all early-exit after rpm telemetry loss),
19 item 2, 19 item 4 (shared: PID fails item 4 on all 60), 21 item 5; items 2 and 5 INDI-only on draws 0-59.
- Order: item 1 first (safety), then items 2 and 5, then item 4. From the existing logs, no flight first. Group the
  failing draws by drawn factors (delay, tau, weak motor, sag, wind/gust, telemetry fault, mode) before reading single
  logs; compare with PID60 on the same draws where it exists.
- Classify every failing draw with log evidence: (T) test defect -> amendment only under reasons (i)-(iv) of the
  2026-12-08 rules, same criterion both stacks; (F) firmware defect -> fix; (L) plant/harness limit -> stated limit.
- Checkpoint: after the classification, one owner question (WAIT_OWNER) listing per item the classes, the proposed
  amendments and fixes, and the re-fly plan. No G3 amendment and no firmware change before the answer.
- Firmware fixes (after the answer) are allowed; set F gains do not change. Each fix: unit tests break-checked,
  second key, new freeze.

[QUESTIONS.md lines 278-280]
Order and stop: items 1 and 2 first (item 1: 8 flights; item 2: records only), then item 3 up to its checkpoint. DONE
only when item 1 has its verdict, item 2 is recorded, and the G3 checkpoint question is asked.


[QUESTIONS.md lines 299-337]
Context: B150 (freeze 0986b4b7) failing draws classified from existing logs, no flight, no change made. Notes:
results/p93_g3_classify/ITEM1.md, ITEM25.md, ITEM4.md. Classes: T test defect, F firmware defect, L plant/harness limit.
PID60 exists for draws 0-59 only. Set F gains untouched in every option below.

| item | group (draws) | class | evidence in one line |
|---|---|---|---|
| 1 LOC | M1 stale-rpm bridge (70, 103) | F | INDI keeps flying on stale rpm for 0.2-0.5 s until the commander exits; tilt > 89 deg before the exit |
| 1 LOC | M2 re-entry reset (58, 140) | F | LOC 0.3-0.7 s after INDI re-entry 2.1-2.3 s after the fault; gains/trim reset to 1.0/0 at entry |
| 2 | A persistent 2 Hz roll/pitch line (6) + B 2 Hz burst after events (10) | F | INDI-only lightly damped 2 Hz mode (PID line 0.05-0.8 dps), code path not traced |
| 2 | C (75, 107, 143) | T(iv) | flagged windows are stock takeoff/RTL phases, not INDI |
| 2 | key disagreement (10, 34, 74, 82, 88) | scorer | window grid phase between keys (ITEM2_KEYS_S395 type a) |
| 5 | 5-1 weak-motor peak (13) | F | peak > 0.3 m at fault onset (INDI 103 dps, 38 deg tilt vs PID 4 deg), back in band < 2.5 s |
| 5 | 5-2 offset never back in band (18, 100, 113) | F | 0.5-0.8 m held 10 s: no xy integral, motor gain not learned |
| 5 | 5-3 B tilt vs q_d (26, 49, 96, 123, 147) | T(iv) | INDI publishes no attitude setpoint: logged q_d is a constant stale value |
| 4 | 18 draws, lemniscate RMS 0.5-0.7 m | L + T(ii) | GNSS delay compensation 20-50 ms short in 18/19 fails (18/26 mismatched draws fail, 1/59 matched); PID60 fails 60/60 (0.72-0.94 m, matched too); INDI better on every shared draw (4 guarded by Q35 C, 14 counted, all draws >= 60) |
| 4 | draw 100 | F | 5-2 offset carried into the trajectory |
Also A-75 (P9.1): shaped STEP_RP overshoot rises with jerk (15-25 % at 4, ~40 % at 8), opposite to the linear
prediction: suspect a jerk-dependent path (jerk feed-forward or setpoint differentiation), not checked. Unrelated to G3
so far; a fix there would be a firmware change and is listed as F6 only if you want it.

Proposed (each fix: break-checked unit test, second key, then one new freeze for all of them):
F1 (M1) when any rotor speed stays stale past the bridge, the module stops using the measured path for that motor
   (modelled state) instead of waiting for the commander exit. F2 (M2) re-entry shortly after an exit keeps the last
   motor gains and rate trim, and entry is refused above a tilt/rate bound. F3 (2 Hz mode) one bounded investigation
   session to trace the path, then a structural fix (no K change) or a stated limit if none is found. F5 (5-2, draw 100)
   slow xy offset estimate in the position loop (a new feature, hence asked). F4 (5-1) motor-gain learning rate:
   this is a parameter, not a set F gain, but it changes behaviour: fix only if you say so, else stated limit.
Amendments (same criterion both stacks, re-score from logs): T1 item 2 window = event hover start to hold end for both
stacks (removes C); T2 item 5 B for the INDI mode drops q_d (position error and truth tilt only), precedent G5.7
D-AUTO-B-G57; T3 item 2 key grid-phase fix as scorer conformance (rule B (i), I would do it without asking).
Item 4 options: A (recommended) no amendment: fly the PID reference on the counted item-4 draws >= 60 in the re-fly
and apply the existing Q35 C guard as written; GNSS-delay sensitivity stated as a limit and a bring-up item.
B replace the 0.5 m limit under reason (ii) with a value you set (Q25 B, G5.5, derived H_lim ~0.53 m for this
lemniscate; at 0.53 m 16 INDI draws still fail). C keep as is: item 4 NOT PASSED with PID failing 60/60 (rule A wording).
Re-fly plan after the new freeze: G3 B150 in full (master seed 20261207, 150 draws) + PID60 + PID on the item-4 draws
>= 60 (A); rows passed on 8bd32ce9 re-flown unless the directive's three-part argument holds for each (expected: F1/F2
are on the rpm-loss and re-entry paths only, F5 touches every position-mode row and forces their re-fly).
Recommendation: F1, F2, F5 yes; F3 investigation then decide; F4 stated limit; T1, T2, T3 yes; item 4 option A.
About 4-6 sessions (fixes 2, freeze 1, re-fly 1-3). Meanwhile: nothing on G3; Q60/Q61 Part 1 stay open. Blocked: yes. [Answered 2026-12-12, see top of Q62.]

# Moved (2026-12-27, S518 trim)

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

# Moved S519 (Q71 answered 1A 2A 3A 4A; directive 2026-12-26 done, P15)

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

Owner answer 2026-12-27: all four recommendations accepted, **1 A, 2 A, 3 A, 4 A**.
1. **A**: push `pr/indi-control-upstream` (fast-forward), post the replies and the new PR description.
2. **A**: keep the 37 fix commits during the review; squash into the 8 before anything goes upstream (not now).
3. **A**: carry the fixes over to `pr/indi-control` (#3).
4. **A**: re-fly G2, G4 and G5 first, then G3 if they hold.

Notes from the owner's session (facts checked 2026-12-27, not the owner's words):
- Item 1 lifts the Q66 "no push, no GitHub replies" rule for PR #4 only. Not covered by this answer: resolving threads, any force
  push, a push of `pr/indi-control` or `pr/indi-sim`.
- guard.sh refuses two parts of item 1 for the orchestrator (dry run): `git push origin pr/indi-control-upstream` (its push rule
  rejects the word "upstream", which is in the branch name) and any edit of a PR description. Both are left to the owner.
  Do not work around the guard and do not ask again; start with item 3 meanwhile.
- Post the replies only once origin/pr/indi-control-upstream is at ba46c98254 (`git ls-remote origin`), because they cite those
  commits, and only if they are not already on PR #4 (GET first: the owner's session may have posted them).
- Item 3: without tests and CMake test lines, the INDI module and libraries of 03b1f01046 and 20ef24f7a2 differ only in the names
  of parameter members (`_param_k_r` / `_param_mc_indi_k_r`) in McIndiControl.cpp/.hpp. So all the code findings apply to #3, not
  only 1 to 5. The rule "no unit tests" is for PR #4 only; #3 keeps its tests.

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

# Moved S531 (Q72 and Q73 answered and done, P17 closed)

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

**Answer (owner, 2026-12-28, recorded by the owner session):** 1 A, 2 yes, 3 yes.
- Item 1: close as it is. Create DONE; G2 roll/pitch step, G3, G5 and G6 stay NOT PASSED with their data in the report. No cause search on the settling time.
- Item 2 done by the owner session: `pr/indi-control` ac424d5c20 and `pr/indi-control-upstream` 9ae56e5b04 pushed (fast-forward). Later commits need a new answer.
- Item 3 done by the owner session: all `.ulg`/`.ulg.zst` of build/p16_refly deleted (382 files, and the 42 links to them); json, csv, params and scores kept.

