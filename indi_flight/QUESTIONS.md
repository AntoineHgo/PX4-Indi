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

## Q41 (S297, 2026-12-04): N2 frozen-rpm refusal in a calm hover (BLOCKING for P6.G5.N2 only)
Context: N2 flown 9/9 PASS (results/p6_g5_n2_s297/README.md): rpm frozen (F), rpm lost (L), landed armed (G), seeds 1-3;
nav_state unchanged, 0 module motor samples, refusal event 3-11 ms after the request, prior-mode step <= 0.05 % / 0.58 deg.
But the F rows pass only because the driver moves the sticks for 2.4 s with the fault on (then centres 4 s before the
request). In a calm hover (motor command range 0.003-0.009 < 0.02 in 0.5 s, MC_INDI_FRZ_T) the frozen detector cannot see
the fault, by design: a held value equals a true steady rpm when the command does not move. Then INDI is entered with one
motor's rpm frozen and leaves 1.4 s later through not-ready -> failsafe RTL (no LOC, landed; runs F_s1_calm, F_s1_wig500,
scored FAIL and kept). Lost rpm (L) is refused in a calm hover too. Not tested with PID (no INDI-mode equivalent).
Options:
- A (recommended): N2 frozen case = "frozen while the motor commands vary"; the calm case is a stated limit (observability,
  outcome: entry then exit in 1.4 s, no LOC) in GATES, the docs page and v2. N2 -> DONE on the 9 runs. Cost: none.
- B: require calm-hover refusal: firmware change (e.g. entry only after the detector has seen enough command variation,
  or a short excitation at entry), two keys, N2 F re-flown. Cost about 1-2 sessions; changes the entry behaviour.
- C: N2 frozen case FAILED as written; no change.
Meanwhile: other P6 rows (G2 accel cause search, G5 rows). Not blocked overall; N2 rows wait for the answer.
OWNER ANSWER Q41 (2026-12-04): A. In the limit text, also note a possible later detector that needs no command
variation (the same raw rpm value repeated for N samples; real ESC rpm always jitters, the sim may not).

## Q42 (S299, 2026-12-04): G2 acceleration-input cell z stays INVALID at every amplitude (BLOCKING for P6.G2.ACCEL only)
Context: row 14 (MODE_GATE_AMENDMENTS G2) breaks the loop at the acceleration setpoint c (D-G2ACC-EST, L = F T).
Probe results/p6_g2_accel_amp_s299/README.md (z, seed 1, amp 0.25 / 0.5 / 1.0 m/s^2):
- amp 0.5 (best coherence): PM 61 deg, GM 14.5 dB, DM 258 ms, crossover 0.66 Hz; c->a response T ~0.9-1.0 at 0.2-0.5 Hz.
  amp 1.0: PM 52, crossover 0.32 Hz, T ~0.5 at low f -> a large-signal nonlinearity (saturation not logged).
- Every amplitude fails the scorer's validity flags: |T| > 1.25 at the 8 Hz top bin (1.55 / 3.51 / 4.73, growing
  as the amplitude falls, coherence 0.99-1.0) and coherence 0.87-0.90 < 0.9 near crossover.
- The 8 Hz value means the inner c->a loop (measured specific force feedback) peaks above the band: |a/d| 2.4 at amp
  1.0, confirmed by ground truth (S298). L = F T hides it because F attenuates ~10x there. Not shown: whether part of
  it is an artefact of T = (a-d)/(c-d) when c << d. The band cannot go above 8 Hz (c logged ~100 Hz, scorer needs 8x).
No PID equivalent (PID has no c->a loop). One session of cause search done (S298); this probe is the follow-up.
Options:
- A: score row 14 at amp 0.5 with the |T| flag limited to a decade around crossover; report the 8 Hz inner peaking
  separately as a measured limit (docs page, v2). Changes the test text. Cost: 3 seeds z + 3 xy, ~1 session.
- B (recommended): row 14 z NOT PASSED as written (the evidence cannot certify the margin, and an inner c->a peak of
  this size is a real margin concern); report amp-0.5 margins as information; then one investigation session of the
  inner c->a loop (filter on the measured specific force, motor lag) and a firmware fix only if a probe removes the
  peak (freeze rule: rows it touches re-flown).
- C: B without the investigation: NOT PASSED, limit written, move on.
Meanwhile: G5 rows (G5.2 in flight), G2.RATE / ATT, G4. Not blocked overall; P6.G2.ACCEL waits.
OWNER ANSWER Q42 (2026-12-04): B, amended. Row 14 z NOT PASSED as written; amp-0.5 margins reported as information.
The investigation session first settles whether the 8 Hz c->a peak is real or an artefact of T = (a-d)/(c-d):
e.g. a direct small sine/chirp on the acceleration setpoint with d = 0, a vs c measured directly and against
ground truth. If mostly artefact, bring the evidence back (option A may then be reconsidered). If real, continue
B as written (specific-force filter, motor lag; firmware fix only if a probe removes the peak, freeze rule applies).

## Q43 (S299, 2026-12-04): G5.2 step shape decides the verdict (BLOCKING for P6.G5.2 only)
Context: amendment says "same steps as velocity setpoints". Velocity-only setpoints leave no hold (z drifts 0.03 m/s),
so I chose D-G52-SP: velocity plus its position ramp, then hold at the ramp end; overshoot vs that end point. That
makes the setpoint velocity drop to 0 in one step at the end, where the v1 posctl stick step braked through the stock
smoothing. Results (results/p6_g5_2_s299/README.md, both keys agree; scorer key 2 review running):
| | z os m (<= 0.3) | xy os m (<= 0.5) | z / xy settle s (<= 4) |
| INDI s1-s3 | 0.44 / 0.50 / 0.42 | 0.72 / 0.73 / 0.76 | 2.0-2.4 / 2.5-5.8 |
| PID ref (offboard, same setpoints) | 0.23 / 0.20 / 0.23 | 0.58 / 0.68 / 0.59 | ~1.0 / 3.7-6.0 |
xy fails in both stacks (owner rule: possibly a test defect). z fails for INDI only (about 2x PID).
Options:
- A: keep the step as flown: G5.2 FAILED (z INDI-specific, xy both); then one session of cause search on z.
- B (recommended): give the setpoint a jerk-limited end (as posctl braking, e.g. the stock jerk/accel limits
  MPC_JERK_AUTO / MPC_ACC_HOR applied by the player), re-fly INDI and PID 3 seeds each, limits unchanged; if z still
  fails INDI-only, cause search as in A. Cost ~1 session.
- C: velocity-only steps scored against the measured final value (no hold; drift enters the metric).
Meanwhile: other G5 / G2 rows. Not blocked overall.
OWNER ANSWER Q43 (2026-12-04): B with guardrails. (1) Fix the end-of-step shape before flying: stock parameter values
as they are (e.g. MPC_JERK_AUTO, MPC_ACC_HOR / vertical equivalents), written into D-G52-SP before the first flight,
position = integral of the smoothed velocity; no tuning after seeing results. (2) INDI and PID fly the identical
setpoint file; both reported. If INDI z overshoot is still ~2x PID, that is a real finding and goes to the cause
search regardless of the absolute numbers. Limits unchanged.

## Q44 (S301, 2026-12-04): G5.3 mission speed limit fails in both stacks (BLOCKING for P6.G5.3M only)
Context: amendment G5.3 mission = waypoints flown as a `trajectory_setpoint` sequence by the player, acceptance 1.0 m,
max truth horizontal speed <= 1.1 x cruise. Flown 20 m square, cruise 5 m/s, each leg a 4 s position ramp with velocity
feed-forward stepping 0 -> 5 m/s at leg start and 5 -> 0 at leg end, 3 s hold (results/p6_g5_3m_s300/README.md; two
independent keys, identical verdicts and vmax):
| | worst waypoint m (<= 1.0) | vmax m/s (<= 5.5) | where |
| INDI s1-s3 | 0.02-0.08 | 7.24 / 7.28 / 7.26 | leg 1, 1.47 s after start |
| PID ref (offboard, same setpoints) | 0.11-0.15 | 6.27 / 6.30 / 6.27 | legs 2-3, 1.9 s |
Speed fails in both stacks (owner rule: possibly a test defect). The v1 row flew the stock AUTO mission, whose setpoint
is jerk- and acceleration-limited; the player's step start is not. INDI overshoots more (+45 % vs +25 %), the same
pattern as G5.2 z in Q43, so both likely share the setpoint-shape answer.
Options:
- A: keep the legs as flown: G5.3M FAILED (both stacks), stated as a test-shape limit.
- B (recommended, same as Q43 B): the player shapes each leg with the stock limits (MPC_ACC_HOR, MPC_JERK_AUTO, cruise
  5 m/s), limits unchanged; re-fly INDI and PID 3 seeds each (~15 min CPU, both scorers reused). If INDI still fails
  and PID passes, one session of cause search (shared with Q43 z).
- C: score speed against 1.1 x the peak setpoint speed of the leg instead of cruise (changes the test text).
Meanwhile: other P6 rows (G5.5, G5.7-G5.11, N5, G2.RATE/ATT, G4). Not blocked overall; P6.G5.3M waits.
OWNER ANSWER Q44 (2026-12-04): B with the Q43 guardrails. One shared jerk/accel-limited leg shaping in the player for
G5.2 and G5.3M, stock values (MPC_ACC_HOR, MPC_JERK_AUTO, cruise 5 m/s) recorded in the decision before the first
flight, position = integral of the shaped velocity, no tuning after results. INDI and PID fly the identical setpoint
file, both reported. If INDI still overshoots clearly more than PID, that is a real finding and joins the Q43 z
cause search (one shared search). Limits unchanged.

## Q45 (S301, 2026-12-04): G5.9 "module must stop publishing" after a kill (BLOCKING for P6.G5.9K and P6.G5.9R)
Context: amendment G5.9 kill = "kill from INDI; motors 0 within one command period; module must stop publishing" (no time
limit); re-arm = "states zeroed at exit/disarm (log), re-arm, stock take-off, entry passes N1". Flown pre-test + 3 seeds
(results/p6_g5_9_s301/README.md), RC kill switch (v1 method) in nav_state 23 at hover:
- Outputs 0 at the kill sample (0.00 ms, limit 1.25 ms): PASS 4/4.
- mc_indi_control has no kill handling: it keeps running and publishing until commander leaves the mode (failsafe), last
  status 1.04-1.12 s after the kill. Whether its actuator_motors keep flowing cannot be told apart from the allocator's
  in the log (status topic used as proxy). Stock controllers also keep running under kill (not checked on a log).
- Re-arm: refused while mode 23 stays selected (mode reports landed); the driver selects POSCTL first. Re-entry N1 4/4
  PASS (thrust step <= 0.40 %, tilt <= 0.05 deg). "States zeroed" is not observable: status is published only while
  the mode is active; the first sample at re-entry is in g59.json.
Risk not measured: a kill released within ~1 s would resume from states updated against zero rotor speed.
Options:
- A: 9K PASS on the motor criterion; "stops publishing" = stops when commander leaves the mode (1.1 s, stated limit);
  9R PASS with the first-entry status sample as the states evidence. Cost: none.
- B (recommended): firmware: on lockdown/kill and on disarm the module stops publishing and resets its loop states (one
  status sample logged at the reset); unit test break-checked, two keys; re-fly 9K/9R 3 seeds, limits unchanged. ~1-2 sessions.
- C: 9K FAILED as written (no kill handling), 9R states row NOT VERIFIABLE; no change.
Meanwhile: other P6 rows. Not blocked overall; 9K and 9R wait.
OWNER ANSWER Q45 (2026-12-04): B, amended. On kill/lockdown and on disarm the module stops publishing and resets its
loop states (one status sample logged at the reset). Added: if the kill is released while mode 23 is still selected,
the module restarts exactly as at a normal entry (states initialised from the current measured rotor speed, no stale
increments). Added: one information-only run per seed with the kill released after ~0.5 s in INDI, transient
reported as measured (no new limit, not a gate). Unit test break-checked, two keys, 9K/9R re-flown 3 seeds, limits
unchanged.
