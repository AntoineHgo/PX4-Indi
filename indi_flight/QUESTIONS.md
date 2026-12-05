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

## Q49 (S311, 2026-12-05): G5.11 xy reset row, the injection is not a persistent reset (BLOCKING for P6.G5.11 xy only)
Context. INDI hold xy reset: truth moves 1.05-1.12 m (limit 0.5), 3/3 both keys; yaw half PASS 3/3 both keys (tilt
source key-2 reviewed, results/p6_g5_11_s308/TILT_SOURCE_KEY2.md). Cause on the logs (CAUSE_S311.md, bench/reset_trace.py):
the 43003 command (param3 = 0 -> EKF2 uses 50 m accuracy) jumps the estimate by delta_xy (0.6, 0.8) m, then GNSS fusion
pulls it back to truth in ~1 s (tau 0.35-0.4 s) with NO second xy_reset_counter increment. Truth never moved. The INDI
hold shifts its held point by delta_xy once (correct for a real, persistent reset), then follows the estimate back:
truth ends 1 m off. Stock POSCTL does the same (0.84-0.93 m, also delta-shift). Stock Hold passes (0.13-0.23 m) only
because the navigator's global lat/lon loiter point pulls the setpoint back. No INDI sign/frame/order defect found.
Options:
A (recommended). Re-fly with a persistent reset: driver sends param3 small (e.g. 0.05 m) so GNSS cannot quietly pull the
  estimate back (EKF either keeps it or resets back with a counted reset, which the hold also handles). Pre-test 1 INDI +
  1 stock Hold flight; if the estimate still returns without a counted reset, fall back to B. Scoring unchanged; validity
  "counter increments once" extended to "each increment is one event". About 1 session.
B. Close the row FAILED as written, test defect (injection is a transient estimate glitch, not a reset); report INDI and
  stock numbers and the log trace; docs page notes that INDI hold, like POSCTL, follows an uncounted estimate correction.
C. Anchor the INDI hold globally (lat/lon, like navigator Hold): firmware design change, two keys, G5 rows re-flown.
Meanwhile: G5.10, G5.5, G5.7, G4, G2.RATE (not decided by this question). Not blocked overall.

## Q50 (S318, 2026-12-05): P6 INDI rows flew with the hover thrust parameter unset (BLOCKING for the re-fly of the DONE P6 INDI rows only)
Context. Airframe 4040 (5-inch) never set MC_INDI_THR_HOV: it kept the 0.5 default, true hover is 0.137 (= MPC_THR_HOVER).
The outer loop converts acceleration to thrust with g / MC_INDI_THR_HOV, so every P6 INDI flight had a vertical INDI
increment 3.6x (11 dB) too large. The old 0.12 thrust floor masked the result; after the floor fix (0.05) the z loop
oscillates at 8.6 Hz at hover and G2.ACCEL z came out INVALID 3/3 (A-68, results/p6_g2_accel_z_s317/CAUSE.md). Probe
with 0.137: oscillation gone (a_z 8-12 Hz rms 1.17 -> 0.001), c->a peak 1.04 (limit 1.25), PM 62 deg, GM 16.5 dB
(results/p6_thrhov_probe_s318). Fix 3f7ff4996f on pr/indi-control: 4040 sets MC_INDI_THR_HOV 0.137 (D-THRHOV-5IN).
Physical parameter set wrong, not a gain retune. The rows below PASSED with the wrong value, i.e. with a z loop
3.6x hotter than shipped: G5.2, G5.3H, G5.3M, G5.5, G5.8, G5.9K, G5.9R, G5.11 yaw, N1, N3, N4, N5 (N2 is unaffected:
entry refused, no INDI output). G3.WIND_PID is PID only, unaffected.
Options:
A (recommended). Re-fly all 12 rows on the fixed binary, 3 seeds, same scripts and limits; leaves go back to TODO until
  re-scored. About 40 INDI flights, 2-3 sessions mostly haiku agents. Evidence then matches the shipped configuration.
B. Re-fly only rows whose metric depends on z dynamics (G5.2, G5.3H, G5.3M, G5.5, N1, N4: thrust step, altitude, tracking);
  keep G5.8, G5.9K, G5.9R, G5.11 yaw, N3, N5 (event/state checks) with a note in the report. 1-2 sessions.
C. Keep all with a note. Not recommended: the evidence is not for the shipped configuration.
Outlook (not now): read the stock hover thrust estimate instead of an own parameter, so a user cannot leave it wrong.
Meanwhile (not decided by this question): G2.ACCEL z 3 seeds on the fixed binary (running), then G5.7, G4, G2.RATE fresh
on the fixed binary. Not blocked overall.

## Q51 (S319, 2026-12-05): G2.ACCEL z validity window after the hover-thrust fix (BLOCKING for P6.G2.ACCEL z only)
Context. On the fixed binary (MC_INDI_THR_HOV 0.137) the z cell has GM 16.5 dB, PM 59-62 deg, DM 244-249 ms, c->a
peak 1.04, 3/3 seeds + an amp x2 flight, but every run is INVALID on one validity flag (results/p6_g2_accel_z_s318/
INVESTIGATION.md). The correct hover thrust lowered the loop gain, so the crossover moved to 0.67 Hz. The scorer
(bench/g2_accel_cell.py:345-350) requires coherence >= 0.9 on every excited line in fc/10..10 fc = 0.067-6.7 Hz,
dropped lines included. Lowest excited line is 0.2 Hz; at 0.2-0.3 Hz the loop rejects d, a/d coherence is 0.08-0.82
and amp x2 only raises it to 0.79-0.82. Lines 0.4-2.9 Hz are coherent and match the linear model within 0.2-0.3 dB
and 1-3 deg. GATES text: "points kept only where coherence >= 0.8, and >= 0.9 within one decade of each crossover. A
run whose crossover region lacks coherent points is invalid": the scorer reads it more strictly than the text.
x1/x2 linearity: 1.81 dB at 0.4 Hz (limit 1 dB), from one seed-1 x1 outlier at 0.3-0.4 Hz; 0.5-2.9 Hz within limits.
Options:
A (recommended). Apply the text: within the decade centred on crossover (fc/sqrt10..fc sqrt10 = 0.21-2.1 Hz) lines
  below 0.9 are dropped, not disqualifying; the run is invalid only if fewer than 2 coherent lines remain on each side
  of crossover. Scorer change second-keyed, synthetic self-test, then re-score the 4 existing logs (no flight).
  Linearity judged on the same kept lines. ~1 session.
B. Keep the scorer; extend the excitation down (Tp 20-40 s, lines from 0.05 Hz) and re-fly 3 seeds. Coherence there is
  limited by the loop's own rejection, so validity is likely still unreachable; 1-2 sessions.
C. Close z as "not measurable as written" with the margins reported as information.
Meanwhile: G4 pre-test, G5.7, G2.RATE (not decided by this question). Not blocked overall.

## Q52 (S326, 2026-12-05): G4 command chatter, 33.3 Hz line in cruise (BLOCKING for P6.G4.CHATTER cruise rows only)
Context: results/p6_g4_s320/CHATTER_SCORES.md, both keys agree on all 18 logs, no errors.
- Hover 9/9 PASS. Cruise (o1 lemniscate) 0/9 under the GATES rule (line 553: peak > 20 x median and RMS >= 5e-4):
  every cruise log flags 33.3 Hz on all 4 motors, RMS 6.9e-4 to 8.1e-4, all profiles (quiet as well as harsh).
- PID guard (same scenario, cruise_harsh_s1, whole flight): flags 33.3 Hz too, at 5.0-5.1e-4 (at the floor), plus a
  20 Hz line at 5.8e-4. So the line exists in both stacks; INDI carries about 1.4-1.6x PID's amplitude.
- Likely source (not shown): the ~33 Hz setpoint/stick stream (GATES line 425, LINE33_PID_S322.md), which INDI passes
  through to the command more than PID does. Unaffected by noise profile, so it is not sensor noise.
- GATES has no 33.3 Hz exclusion; the S183 PID guard rule only covers skipped transition windows.
Options: A) count it: G4 chatter NOT PASSED in cruise, reported with the PID value. B) declare the 33.3 Hz line a test
artefact (present in PID) and exclude +-1 Hz: 18/18 PASS on key1 (key2 exclusion still to be checked). C) extend the
PID guard to whole windows: FAIL only if INDI line > PID line, same scenario and seed: still FAIL (7e-4 > 5e-4).
D) A, plus one bounded probe (one flight, setpoint stream at a different rate) to show the source before any change.
Recommendation: D (honest record now, cause shown on a log before any firmware change, freeze discipline).
Meanwhile: no re-score or notes on the cruise chatter rows; next unblocked leaf P6.G5.7, then P6.G2.RATE. Not blocked.

## Q53 (S328, 2026-12-05): G5.7 attitude metric is not defined in the INDI mode (BLOCKING for P6.G5.7 only)
Context. S327 flew G5.7: 10/10 edges, thrust worst 0.27 %, but P->I entries (1.6-2.2 m/s) score 26-34 deg attitude error
(limit 5 deg), and both keys give INVALID: nav_state 23 is missing from the sequence list, and entries from H/A/S are at
0 m/s against the >= 1.5 m/s rule. The scorer (bench/g57_check.py:36-47, GATES 478-482) takes truth tilt minus
vehicle_attitude_setpoint. mc_indi_control publishes no attitude setpoint (stock controllers are off in the mode), so
that topic is frozen at its pre-entry value and the metric measures the hold-mode braking (truth tilt 21-27 deg), not
tracking. The N1 jump definition (bench/n1n4_edges.py:106-113) on the same edges gives 0.55-1.05 deg (limit 5 deg).
(results/p6_g5_7_s327/METRIC_CHECK_S328.md)
Options:
A (recommended). For edges into or out of the INDI mode, score attitude with the N1 truth-tilt jump (already keyed). Add
  nav_state 23 to the sequence list. The speed rule applies only to edges whose source mode can be moving (P/M), and
  H/A/S entries are scored at their actual speed. Then re-score the S327 logs with both keys. No flight, about 1 session.
B. Have the module publish its attitude command on vehicle_attitude_setpoint (or a status field) and re-fly. This is a
  firmware change after the freeze to make a metric computable, not to fix a failure, so it is not recommended.
C. Close the INDI edges of G5.7 as "not measurable as written", reporting thrust plus the N1 jump as information only.
Meanwhile: P6.G2.RATE (not decided by this question). Not blocked overall.

## Q54 (S333, 2026-12-05): G2.RATE phase margin below 45 deg in BOTH stacks (BLOCKING for P6.G2.RATE)
Context. INDI rate loop, key 1 (results/p6_g2_rate_s330/SCORES_KEY1.md): roll/pitch PM 43.3-44.8 deg on all 10 cells
(800/400/267 Hz, 2 seeds; limit 45), GM >= 7.76 dB (limit 6), DM >= 19.5 ms (limit met). Yaw 4/5 INVALID (coherence).
PID reference, same scenario/seed/injector/binary, key 1 (results/p6_g2_rate_pid_s333/README.md): roll_800_s1 PM 40.9 deg,
GM 8.9 dB, DM 17.6 ms; pitch_800_s1 PM 42.1, GM 9.5, DM 19.2 (INDI same cells: PM 43.4/43.4). The scorer flags the PID runs
invalid only for INDI-specific checks (nav_state 23, INDI status fields); the margins are computed the same way.
So the stock PID also misses PM 45 on this airframe, and INDI is 1-3 deg better. No independent key 2 exists yet
(KEY2_GAP.md: key 1 is the only margin code).
Options:
A (recommended). Keep the 45 deg limit, close P6.G2.RATE roll/pitch NOT PASSED by 0.2-1.7 deg with the PID values next
  to it (PID 40.9-42.1), after a key-2 margin script (one sonnet-high agent, ~1 session) confirms the numbers; yaw re-flown
  at higher amplitude. Honest record, no firmware change.
B. Treat the row as a test defect for this airframe (stock PID misses it too): pass condition PM >= 45 OR PM >= PID PM
  on the same cell. Not recommended: a ratio-to-PID pass (F-5).
C. A, plus one bounded probe of the INDI attitude/rate delay budget to show where the missing 1-2 deg go (no firmware
  change before a probe shows the cause).
Meanwhile: none. Every other P6 leaf waits on Q49-Q53, so WAIT_OWNER is set.
