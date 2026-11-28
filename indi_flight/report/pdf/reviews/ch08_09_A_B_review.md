# Review: chapters 08 (bring-up), 09 (conclusion), appendix A (parameters), appendix B (traceability)

Reviewer did not write these chapters. Files are in `indi_flight/report/pdf/chapters/`. Line numbers are those of the .tex files.
Method: each number, parameter, default, unit and verdict was checked at its source (06_bringup_checklist.md, airframe_requirements.md,
GATE_STATUS.tsv, GATES.md, the two parameter yaml files, bench/params/quad5in_indi_defaults.params, DECISIONS.md, A_history_errata.md,
results/errata.md, the 4040 airframe file) and against chapters 06 and 07. Cross-references: all 44 labels used in the four files resolve;
`main.log` has no undefined reference and no over/underfull box warning. No development-trail item (file name, line citation, decision id,
session id, Q-number, anomaly id, results path) was found in ch08, ch09 or appendix A (grep clean); appendix B is exempt.

Summary: 1 BLOCKER, 6 MAJOR, 19 MINOR.

## BLOCKER

**B-1. ch08:41-43 claims the half-gain un-identified start is "validated"; it is not (contradicts ch07:63-65 and ch06:423, 452).**
Text: "`MC_INDI_ID_OK` stays 0 until the identification ... is done. The rate gains are then applied at half their value. This is the only
configuration that was validated before identification." Source: the checklist wording came from D-G7-DEFAULTS, which says ID_OK 0 is
"a validated configuration only once G6 flies it"; G6 item 7 then flew it and 6 of 58 corner flights lost control, so D-ID-OK-LIMIT
(S246) states the overturn condition is met and the state is "a reported limit, not validated over the plant corners". All G2 to G5
evidence was flown with the runner overlay `MC_INDI_ID_OK 1` (full gains, ACT_TC 0.033; D-FREEZE-6, GATES.md lines 437, 748, 762).
The only ID_OK 0 flights are G6 item 7 (60 corners, ACT_TC 0.05) plus two firmware-default cells at freeze 6.
Fix: replace the last sentence by: "This is the start state that the identification flight uses. It was flown only in the G6 corner test,
where it lost control in 6 of 58 flights (\cref{sec:lim_g6}). Use it on a healthy vehicle only. All margin and mode results of this report
were flown with the full gains (flag at 1)." The same correction is needed in the hover sequence (ch08:106) by adding a pointer to
\cref{sec:lim_g6}, and ACT_TC must be said to stay at its default 0.05 for this start (see M-1).

## MAJOR

**M-1. ch08:34 "The defaults of \cref{ch:parameters} are the values for the reference airframe, except for the following."**
Wrong: the reference airframe differs from the defaults in `MC_INDI_EN` 1 vs 0, `MC_INDI_POS_EN` 1 vs 0, `MC_INDI_W_MAX` 2700 vs 0 and
`MC_INDI_ACT_TC` 0.033 vs 0.05 (appendix A's own tables). The list that follows covers W_MAX but not EN/POS_EN (only implied in ch08:25)
or ACT_TC. A bring-up reader who loads the "defaults" gets modules off. Fix: "Appendix A gives two columns. The defaults are the
firmware values. Set at least: the two module switches to 1 (default 0); W_MAX (default 0 blocks arming); the pole count; ID_OK (see B-1).
Leave ACT_TC at its default 0.05 until it is identified; the 0.033 of the reference airframe is the time constant of the simulated motor
model, not a value for real motors." Source: yaml defaults; quad5in_indi_defaults.params; 4040 airframe file.

**M-2. A_parameters.tex:29 reference value of `MC_INDI_ID_OK` = 0 is misleading, and clashes with K = 20 in the same column.**
The reference file holds 0 but its own comment says "bench runs set ID_OK 1" and the runner overlays 1 (run_scenario.py:1025,
D-FREEZE-6). Every validation flight (G2 to G5) therefore ran with ID_OK 1, i.e. effective K = 20, which is what the reference column
K_R/K_P/K_Y = 20 implies. With ID_OK 0 the effective K is 10 (ch03:386). Fix: reference value "1 (flown); file holds 0", and add one
sentence to the Notes paragraph (A:48-52): "All validation flights except the G6 corner test used ID_OK 1. The parameter file holds 0 and the bench
overlay sets 1." This resolves the Unverified item of NOTES_H.

**M-3. B_traceability.tex:249 errata archive-2 misnames the metric.**
Text: "Hover-effort result 'significantly better, 4 %' for one metric." Source (external_review_s59.md line 73, A_history_errata A.5):
"O6's 'significantly better, 4 %, p = 0.010'". O6 is the z-sine, mass x1.15 trajectory row of the review table (line 68), not the
hover-effort criterion (that is archive-6). The writer noted that the metric name was dropped; the replacement is wrong. Fix: "Scenario O6
(z-sine with a 15 % mass increase) reported as 'significantly better, 4 %, p = 0.010'."

**M-4. ch07:177 promises that the bring-up checklist "measures the motor time constant", but ch08 has no such check (cross-chapter gap).**
ch07 (end of section "Simulation-only evidence"): "the bring-up checklist of \cref{ch:bringup} measures the motor time constant and the
telemetry latency, to decide whether the real plant lies inside the failing region". ch08 check 5 measures only the delay to the first change; the time
constant appears only in the identification (ch08:120-137), which comes after the first hover; ch09:78-80 lists it as future work. The reasoning
line breaks: the decision that ch07 wants before flight is not in the bench list. Fix (preferred, in ch08): extend check 5 to "also read the
rotor-speed rise time of the step, and compare with the time constant of 0.033 s of the simulated motor model and with the slow-motor region of
\cref{sec:lim_g3}; Open: the acceptable value", and add it to the open list. Alternative: reword ch07. The 2.4 to 2.8 times figure is relative to nominal,
so the check needs the nominal value stated; do not invent a limit.

**M-5. ch08:132-137 identification step 4 and closing sentence overstate what simulation showed.**
"In simulation this chain found the time constants within 3.9 % and failed in none of 30 grid cells." The grid (actc_grid_s209, 3.9 % from REFIT_INST0.md) validated the actuator
time constant only, on roll axis, one airframe, mostly one seed. The G1 and G2_Y fits were not validated that way, and ch07:80-88 reports that the yaw effectiveness
fit (163 to 166 rad/s^2) disagrees with the derived default (205) by about 25 %, unresolved. Step 4 tells the user to enter the fitted G1_* values without this caveat.
Fix: "this step of the chain" for the time constant; add to step 4: "For yaw, the fit and the derived default disagreed in simulation (\cref{sec:lim_g6}); check
the fitted yaw value against the default."

**M-6. ch09:51 "Nothing in this report supports a flight on a real vehicle yet" vs ch08 first-hover sequence.**
Not a number error but a logic gap: ch08 defines a (tethered) first flight, ch09 says nothing supports a flight. Intended meaning is "no evidence of readiness for free flight
beyond the bench checks and a tethered hover". Fix: "Nothing in this report shows that the controllers are ready for free flight on a real vehicle: all evidence is simulated ...
The bring-up of \cref{ch:bringup} is the route to the first, tethered, flight."

## MINOR

**m-1. ch08:29 / airframe_requirements R4.** Source says "beyond about +60 ms" (signed: stale position). The chapter drops the sign: "beyond a mismatch of about 60 ms". Fix: say
"when the receiver delay is about 60 ms larger than the parameter" (check sign convention of `SENS_GNSS0_DELAY` against the G3 sampler before wording; if unconfirmed, keep "about +60 ms").

**m-2. ch08:19 cross-ref.** `\cref{sec:inner_params}` points to the parameter table. The arming rule is in the "Arming" paragraph of section `sec:inner_guards` (ch03:311-319, which also states
that arming is refused when W_MAX is 0 or the CA geometry is missing). Fix: use `sec:inner_guards`, and add the CA geometry and W_MAX cases to requirement 2.

**m-3. ch08:83 check 12 acceptance "Vibration and electrical noise do not change the result" is the writer's wording (checklist B11 gives none).** It is a qualitative criterion presented like the others.
Fix: mark "Open: no numeric criterion; compare with the props-off run of checks 7 to 9", and add to the open list (ch08:143-152).

**m-4. ch08:63 check 4 accepts "About 50 Hz or more per motor".** This is the firmware rule (20 ms sample age), correct, but ch07:140 states it is unverified on hardware and the checklist says "Unverified on hardware".
Fix: add "(firmware rule; whether the real driver publishes at this rate while disarmed is unverified)". Also check 3 repeats the same number; fine.

**m-5. ch08:80 check 9 "400 or 800 Hz, the tested rates".** Correct as a controller-rate statement (GATES G2 configurations 800 and 400 Hz pass, 267 reported; ch06:122). But the roll rate loop margin was flown at 800 Hz only
(ch06:125) and pitch and yaw rate margins not at all (ch07:108). Fix: "Margins were measured at 800 Hz (roll rate loop) and 400 Hz (outer loops, pitch attitude)." Resolves the Unverified item.

**m-6. ch08:95 "tripped the detector at 0.075 s against a window of 0.5 s, for an unknown reason".** Source A-57, cause unverified, correct. A reader cannot tell what to conclude; ch07:130 says the simulator hook acts 36 to 122 ms late.
Fix: "...the simulated frozen-telemetry test tripped the detector early (0.075 s against a 0.5 s window) and the cause is not known, so the real trip time cannot be predicted."

**m-7. ch08:99 "Two limits of the guards. The position module reads the telemetry of motor instance 0 only."** The rate module also reads instance 0 only (checklist 6.2; both headers). ch08:100 then says a second instance is ignored,
generally. Fix: "Both modules read telemetry instance 0 only. The position module also has no frozen-value ... ".

**m-8. ch08:131 "that earlier advice was overturned".** Mild development trail (history of a decision). Fix: "Do not round it up: the parameter text in the firmware still says so and is out of date (\cref{sec:lim_impl})."

**m-9. ch08:39 "default is 14, typical for 5-inch motors".** Verified in `src/drivers/dshot/module.yaml` ("Typical motors for 5 inch props have 14 poles"). No change; noted as checked. Also add "set it per motor from the data sheet" is already implied.

**m-10. ch09:26 (C1 row) "Main limit" cell lists strengths, not a limit.** "Two scoring scripts per metric and recorded provenance of every run." Source ch06 G1 key result: five evidence limits, for example height estimate off by up to 0.15 m in hover,
heading off by up to 1.6 deg. Fix: "Five evidence limits carried into later verdicts, e.g. estimated height off by up to 0.15 m in hover and heading by up to 1.6 deg."

**m-11. ch09:43 "In simulation, the stability limits are met on the final configuration."** Only the measured cells: 24 outer cells, roll rate spot, pitch attitude spot. ch07:108 says pitch and yaw rate margins were not flown. The next sentence
admits it, but the first reads as complete. Fix: "The stability limits that were measured are met on the final configuration."

**m-12. ch09:73 "In order of priority" and items 6, 7 are the writer's ordering and wording, not an owner plan** (NOTES_H "Unverified as plan"). Items themselves all trace to ch07 limits (checked: motor time constants,
robustness campaign on one firmware, 1 kg and above 5 kg, yaw estimates, model-only path margins, battery model, air-relative gust drag, dynamic notch, simulation-speed comparison, unreachable gain cascade, 23.5 kB flash overflow).
Fix: "A suggested order:" and drop "extend the position module to the frozen-value checks" as a separate wish unless kept as the limit of ch07:148 ("has no frozen-value check").

Other minor points (appendix A and B, m-13 to m-19):

**m-13. A_parameters.tex:86 and ch04:429 "identical filters on force and measured thrust".** yaml: "second order low pass filters on the accelerometer and on the measured mean rotor thrust". Fix to "on the measured acceleration and the measured thrust" (consistent with the yaml).

**m-14. A_parameters.tex:35 `MC_INDI_DELAY` "Delay of the modelled torque".** yaml: "Pure delay of the actuator model in controller cycles". Fix: "Delay of the actuator model."

**m-15. A_parameters.tex:116-125 section "Parameters of other modules" is incomplete and partly wrong.** (a) `SENS_GNSS0_DELAY` is read by the estimator, not by the INDI modules (the heading says the INDI modules read it). Fix: move to a sentence "must also be set".
(b) The rate module reads the acro parameters (`MC_ACRO_EXPO`, `_EXPO_Y`, `_SUPEXPO`, `_SUPEXPOY`, `_P_MAX`, `_R_MAX`, `_Y_MAX`) and the outer module reads `COM_SPOOLUP_TIME` and `SYS_VEHICLE_RESP` (grep of `ParamFloat/ParamInt` in both modules); none is listed. The intro says "every parameter of the two INDI modules", which is about own parameters, so only (b) is an omission; add one bullet for the acro and the response parameters.
(c) `MPC_THR_HOVER` 0.137 and `MPC_THR_MIN` 0.05 verified in the 4040 airframe file (lines 60-61), and the same sentence is in ch04.

**m-16. A_parameters.tex:30-32 unit of K** is "1/s" while the yaml unit is rad/s (same dimension; ch03 uses 1/s). Consistent inside the report; note only. The `.params` reference file has a stale name `MC_INDI_DT_MAX 1.0` (not a parameter; the yaml has `MC_INDI_INC_MAX`), so the reference value 1.0 of INC_MAX in the table equals the default and is correct.

**m-17. B_traceability.tex:217 "Later commits under freeze 10 changed no behaviour: ... and the arming checks of the last session."** The arming checks change behaviour (arming is refused); they change none in flight (D-OWNER-Q36). Fix: "changed no in-flight behaviour".

**m-18. B_traceability.tex evidence table (lines 73-80), traceability gaps.** G1 says "(in the gate definitions)" and G3 lists only `g3_routeB_s239/`, not the 300-run campaign folders (`g3_campaign_f10`, `g3_refly_actc_s212`) that carry the
numbers of ch06/07. NOTES_H says this was a deliberate choice (only folders named in GATE_STATUS). Fix: add the campaign folders (they exist) so the main G3 numbers (297 scored runs, 79 failures) are traceable.

**m-19. B_traceability.tex:179-198.** Table `tab:tr_stages` and sections `sec:tr_stages`, `sec:tr_unverified` are never referenced or introduced by a sentence; the chapter intro (lines 5-9) lists five sections and omits the stages table and the "Open points". Add one introductory sentence before the table and mention Open points in line 9.


## Items checked and found correct

- ch08 numbers against the checklist and yaml: 20 ms sample age, 50 Hz, ERPM_DLY 1 (0 to 4), ERPM_TO 0.02 s, ERPM_FRZ 0.5 s, SP_TO 0.5 s, 1.5 x W_MAX rejection, 100 ms position-module age, check numbering B1 to B11 maps to checks 1 to 12 (B3a inserted), 12 "repeat checks 7, 8, 9" matches "repeat B6, B7, B8", hover 1 m for 20 to 30 s, 0.02 command variation (not stated, fine), W_MAX 0 blocks arming (yaml says refuses to arm; the checklist's "disables" is obsolete and ch08 follows the yaml), notch filters off (ch07:157-162).
- ch09 table: all eight verdicts equal GATE_STATUS.tsv (G1, G2, G4, G5, G7, G8 PASSED; G3, G6 NOT PASSED); 49.1 deg (24 of 24), 46.9 vs 45 deg, 3.46e-4 vs 5e-4, 6 of 58, 23.5 kB, 47 unverified, 2.4 to 2.8 times, 2 Hz, 60 and 40 deg (PID peak 37 deg) all agree with ch06/ch07.
- Appendix A: all 21 flight and 9 excitation parameters of the rate module and the 6 + 8 of the outer module exist with the stated default, unit and meaning in the yaml (checked one by one; enum values of INJ_AX, INJ_PT, PINJ_AX, PINJ_PT match); reference values match `quad5in_indi_defaults.params` and the 4040 file (ACT_TC 0.033, W_MAX 2700, G1 1757/1640/205, G2_Y 27); XY_P 1.2 and XY_VP 2.4 as flown (D-XY-PICK).
- Appendix B: decision meanings re-read for D-GAP, D-RATE-BLD, D-HANDOVER, D-KY, D-ALTCTL-Z, D-ID-OK-LIMIT against the DECISIONS headings and bodies: consistent. History, stage table, freeze table (110 ms, 1.9/3.6, 0.03 s, 1.2, 2.4), turning points, errata numbers (1.497 to 1.249, 0.69 to 0.23/0.33, 1 kHz vs 500 Hz and 125 Hz), simulator defect table (sessions) agree with A_history_errata.md and errata.md. Code map: every directory and role exists; every logic unit has a unit test.

## Unverified items resolved (NOTES_H)

| NOTES_H item | Resolution |
|---|---|
| 08: required telemetry rate, acceptable latency (ms), min loop rate and CPU limit, tachometer tolerance, real trip time of frozen detector, real DShot loss behaviour, second esc_status instance, guard values on hardware, identification on real log | Correctly carried as "open / to be measured on the bench"; the chapter gives no hardware value for any of them. The 50 Hz and 20 ms in checks 3 and 4 are firmware rules, not hardware values (add the qualification of m-4). The identification item stays open (see M-5 for the claim made about simulation). |
| 08: check 12 wording is the writer's | Must be reworded as "Open, no numeric criterion" and added to the open list (m-3). |
| 08: "400 or 800 Hz tested rates" | Correct for the controller rates of G2 (800 and 400 pass, 267 reported); must add that the roll rate margin is an 800 Hz result only (m-5). |
| 08: identification accuracy 3.9 % | Correct (REFIT_INST0.md: tau at most 3.9 %; per-motor 3.7 % and 3.6 %), 0 of 30 failed; applies to the actuator time constant only (M-5). The closing "Identification on a real log has not been tried" is correct. |
| 08: W_MAX 0 "blocks arming" vs checklist "disables" | Chapter is right; the checklist text is obsolete (yaml: "with 0, INDI refuses to arm"). |
| 09: future-work order and the two items (reduce flash, extend position module) are the writer's wording | Not an owner plan. Keep the content (each traces to a ch07 limit) but present it as a suggested order (m-12); not to be removed. |
| A: reference column equals default when the reference file does not set the value | Correct for every row checked (EN/POS_EN, W_MAX, G*, ACT_TC are the only rows that differ, all stated). Exception: ID_OK, see M-2. |
| A: K units 1/s vs rad/s | Same dimension; acceptable (m-16). |
| A: ".params comment says yaml default 320/210/30" | Comment is stale; yaml 1757/1640/205 is used and correct (ch03 notes it). |
| A: ID_OK reference 0 vs comment "bench runs set 1" | Resolved: the bench runner sets 1 (run_scenario.py:1025; D-FREEZE-6), so the reference column must say 1 for the flown validation (M-2). |
| A: MPC_THR_HOVER 0.137, MPC_THR_MIN 0.05 | Verified in the 4040 airframe file lines 60-61. Correct. |
| B: decision meanings for D-GAP, D-RATE-BLD, D-HANDOVER, D-KY, D-ALTCTL-Z, D-ID-OK-LIMIT | Re-read at the DECISIONS headings: correct. D-RATE-LEAD heading says "PROPOSED, not implemented" at S48; the lead exists in firmware (`MC_INDI_LEAD`), so the meaning stands. |
| B: evidence column only from GATE_STATUS | Correct but incomplete for traceability (m-18). |
| B: session ranges of stages 5 to 7 | Match A_history_errata.md A.2, which itself flags them unverified; the appendix flags the same (line 287). Acceptable. |
| B: archive-2 wording "hover-effort result" | Wrong, see M-3. |
| B: A.4 table older than GATE_STATUS | GATE_STATUS used, correct. |

## Not checked

- The rendered PDF pages (layout, table widths, tabularx wrapping of tables `tab:bu_checks`, `tab:tr_evidence`): only the LaTeX log (no warnings) was read, no page images.
- The sign convention of `SENS_GNSS0_DELAY` (m-1) and the G3 sampler.
- DECISIONS entries beyond the headings and the five re-read ones (D-OWNER-Q8 to Q22, D-FREEZE-x bodies other than 6, 7, 8 heads); GATES.md verdict sections other than G2 configuration lines.
- JOURNAL.md session numbers in appendix B (taken from A_history_errata.md, which cites journal lines).
- Firmware behaviour was read only through yaml descriptions, headers and the arming-related code lines; no code path was traced for the frozen-value or age rules beyond constants (20 ms, 1.5, 0.02, 100 ms).
- ch03, ch04, ch05 content beyond the quoted lines; ch06 and ch07 were grepped, not read in full.
