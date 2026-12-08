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
6. **Open questions now.** Settle Q51 (rule B (i), option A), Q52 (rule A, option A: NOT PASSED in cruise with the
   PID 33.3 Hz value; no probe), Q53 (rule B (ii)+(iii), option A) and Q54 (rule A, option A: key-2 margin script
   first, yaw re-flown at higher amplitude) under this directive, and close them as usual. Q49 and Q50 stay open
   for the owner.

Q49 and Q50 closed S334 (owner answers A and A; DECISIONS D-OWNER-Q49, D-OWNER-Q50; full text in JOURNAL.md S334).
Q51-Q54 closed S334 (settled by the owner directive 2026-12-05 item 6; DECISIONS D-AUTO-*; full text in JOURNAL.md S334).

## Decided under the 2026-12-05 directive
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

### Rules for changing a test
A row may be amended only because: (i) the limit sits at the noise/measurement level; (ii) the stock PID fails it in
the same conditions; (iii) it cannot be run validly as built; (iv) it measures the wrong quantity. Decide from the
reason before re-scoring, same criterion for both stacks, record in GATES "Owner amendment 2026-12-08 <row>" and
DECISIONS, keep the original criterion and result next to the new ones. A tuning shortfall is fixed by tuning, not by
loosening. Candidates already known: G5.2 xy settle band 2 % of 3 m = 6 cm (reasons i, ii; align with z rule Q10 B:
max(2 %, 0.10 m)); STEP_RP steady gap if step 1c shows reason iv.

Done: tuning note (design, training/held-out scores, sensitivity), tuned PID note, comparison set with figures, gate
rows of step 5 re-scored. Then write an owner question proposing the report v3 scope (do not start it). Then `DONE`.
