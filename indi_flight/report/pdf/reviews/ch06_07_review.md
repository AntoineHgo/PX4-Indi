# Review of chapters 6 and 7 (06_validation.tex, 07_limits.tex)

Paths below are relative to `indi_flight/`. Line numbers refer to `report/pdf/chapters/`.
Verdict check: every verdict in ch06/ch07 matches GATE_STATUS.tsv (G1, G2, G4, G5 PASSED; G3, G6 NOT PASSED; G7, G8 PASSED). The development-trail scan (file names, Sxxx, Qxx, D-XXX, run ids) is clean in both chapters. Counts: 0 BLOCKER, 9 MAJOR, 17 MINOR.

## MAJOR

**1. MAJOR, 06_validation.tex:282-285 ("Gain range as drawn") states a discrepancy that does not exist.**
Issue: the text says the recorded draws show controller gain factors of 0.62 to 1.69, wider than the 0.8-1.2 box, "not resolved". The 0.62-1.69 figure is `g1_ctrl_mult`, the multiplier on the nominal controller gain parameter. It is k = e / (inertia scale), so it includes the +-30 % inertia draw. The box applies to e, the ratio of controller gain to plant gain.
Source: `results/g3_campaign_f10/run_*/g3_draw.json`. Over all 900 axis draws, `g1_err` (e) spans exactly 0.800 to 1.200, and `g1_ctrl_mult` spans 0.615 to 1.694. The unit string in the file is "k = e / I_scale(axis)". This resolves the NOTES_G item. Because the text calls it unresolved, a reader will doubt the validity of the whole campaign.
Fix: replace the paragraph with: "The controller gain error of every drawn flight lies inside the 0.8 to 1.2 box (ratio of controller gain to plant gain). The gain parameter that the controller is given is that ratio divided by the drawn inertia scale, so the parameter itself varies between 0.62 and 1.69 times nominal." Also change line 193 from "(see text)" to "ratio controller gain / plant gain".

**2. MAJOR, 06_validation.tex:236-239, 262, 273-276 and 07_limits.tex:28-31: the saturation-draw loss of control is evidenced only by runs that the chapter itself calls invalid, and the repaired-injector reproduction is missing.**
Issue: lines 26-27 say that earlier runs with several simultaneous motor limits were declared invalid because the injector applied the limits about 1 s apart. The times 60.67, 60.91, 60.78 and 61.03 s, and "PID tilt below 40 deg", all come from such runs (full campaign and re-fly). The chapter never says so, and it never gives the result on the repaired build.
Source: `results/q31_injector_fix_s214/README.md` section 3. On the repaired build at real time, INDI tilts past 60 deg at 60.59 s (peak tilt 75 deg) and PID peaks at 37 deg. GATES.md "Owner amendment S218" says C3 results before the fix "are never used as failures or passes".
Fix: add to the paragraph at line 262: "The injector defect (limits applied about 1 s apart) affected the first flights of this draw. On the repaired simulator the INDI flight still tilts past 60 deg, at 60.59 s at real time, with a peak tilt of 75 deg. PID, flown on the same draw, peaks at 37 deg." In ch07, line 28-31, replace "tilt below 40 deg" with "tilt of at most 40 deg before the repair and 37 deg after". Also correct the table row at line 237 and the key result at line 291 so that they cite the repaired-build result.

**3. MAJOR, 06_validation.tex:242, 276 and 07_limits.tex:53: route B flew four flights, not three.**
Source: `results/g3_routeB_s239/campaign/` holds run_000 to run_003. `progress.txt` shows idx 0, 1, 2 and 3 flown, and the halt is on idx 3. The GATES entry "halted at run 003" means the fourth flight. The markdown chapter (04_limits) carries the same error.
Fix: "halted after four flights (draws 0 to 3)" in ch06 (table row and line 276) and "the last after four" in ch07. State also that this route was flown at real time and had the saturation-with-weak-motor draws excluded (see finding 5).

**4. MAJOR, 06_validation.tex:154 mislabels a blocked cell.**
Issue: "one velocity cell: phase margin 71.3 / 67.8 deg" is cell pt1_ax1_r800_s1. Break point pt1 is the acceleration-loop break (stage output), pt0 is the velocity/position input. So all three blocked cells are acceleration cells: one on the x axis, two on the vertical axis.
Source: `results/freeze10_s193/G2_SCORES.md` lines 25, 32, 34 and 113-115; GATES.md G2 cell table (pt1 = INDI acceleration, pt0 = velocity/position).
Fix: "one acceleration cell on the horizontal x axis: phase margin 71.3 deg on key 1 and 67.8 deg on key 2". Also state in the "Flights" paragraph which break point (velocity or acceleration loop) each of the two break points is.

**5. MAJOR, 06_validation.tex:199, 262, 291 versus 07_limits.tex:40-47: contradictory treatment of the saturation corner.**
Issue: ch06 lists the saturation corner as a drawn factor of the test and counts its failure as a gate failure. ch07 says the corner "lies outside the ranges the owner set" and is excluded. A reader cannot tell whether corner C3 counts. The owner's rule is that the saturation corner with a weak motor is beyond-range physics, reported as a measured limit. It was counted in the full campaign, and it was excluded from the last route. G3 stays NOT PASSED either way.
Source: GATES.md "Owner amendment S225", Route B, and "Orchestrator decisions S94" item 6; `report/04_limits.md` 4.1.1.
Fix: in ch06 after the factor table: "The saturation corner (available thrust down to twice the hover thrust, with a weak motor) is outside the ranges the owner set for the test. Its flights counted in the full campaign, and they were left out of the last route. G3 does not pass whether they count or not." In ch07 line 42 add "In the full campaign these flights counted; the gate verdict does not depend on them."

**6. MAJOR, 06_validation.tex:431 and 07_limits.tex:67-68: identification accuracy quoted from the superseded error table.**
Issue: "time constants within 3.7 %, delay offset about +1.75 ms" are the values for the simulator truth instance. The values for the telemetry instance that the firmware identification reads are tau error up to 3.9 % (3.75 % on the other time constant) and a delay offset of +2.9 ms (no telemetry frames) to +6.7 ms (3 frames), a delay that contains the telemetry delay.
Source: `results/actc_grid_s209/README.md` (note on line 10-11), `results/actc_grid_s209/REFIT_INST0.md`. GATE_STATUS cites REFIT_INST0.md.
Fix: "time constants within 3.9 %, and a delay estimate that is 2.9 to 6.7 ms above the actuator delay (it includes the telemetry delay)". The "0 of 30 cells failed" statement is confirmed by REFIT_INST0.md.

**7. MAJOR, 06_validation.tex:24-25, 448-482 (G7 section): firmware change after the gate flights is not stated.**
Issue: ch01 line 77 says "Later commits changed arming checks, naming and comments only (ch:validation)", but ch06 never says this. The G7 table silently mixes numbers from two firmware heads (239 tests / 75 files / 50 clean files versus 244 tests / 53 files / +66.1 kB). The text "a verdict holds for one firmware" invites the question which gate rows the arming check touches.
Source: GATES.md "G7 verdict (S252)", note S259; `results/q37_s259/G7_RECHECK.md`. The G7 note says no gate row is invalidated and no gate flight was re-flown.
Fix: add one paragraph to the G7 section or to the method section: "After the gate flights, the firmware gained an arming check that refuses arming without fresh rotor-speed telemetry and without the configured rotor geometry. It was tested with five unit tests and two simulation flights (one that arms and one that is refused). No gate flight was repeated, because the check has no effect once the vehicle is armed. G7 was re-checked on the final head." In the G7 table, give the head each number belongs to, or state the final-head value only (the "75 files" in row (a) is from the earlier head).

**8. MAJOR, 06_validation.tex:484-486 (G8 section): no verdict box and no limits.**
Issue: G7 has a keyresult "PASSED, with justified limits"; G8 has one sentence and no statement that G8 passed with limits. The task rule (G7 and G8 passed with limits) is not visible in the G8 section. Check 7 of the G8 script is "not applicable" (no documentation build target), so "seven mechanical checks pass" is not precise.
Source: GATES.md "G8 verdict (S257)": 7/7 checks, check 7 not applicable; limits: 47 unverified claims (20 checked one by one), the arming refusal and its limits, G3 and G6 not passed, simulation only.
Fix: add `\begin{keyresult}[G8 verdict: \passed, with limits]` with: "Six of the seven mechanical checks pass and the seventh (markdown lint) does not apply. 47 claims are marked as unverified, 20 of them checked one by one. The limits are in \cref{ch:limits}." Reword "G8 is this report" (the checks were run on the project's working chapters, not on this PDF) to "G8 tests the report that documents these controllers".

**9. MAJOR, 06_validation.tex:48-53 and 488-516: G2 coverage amendment missing from the list.**
Issue: the chapter says "Two spot cells cover the inner loops" (line 121-122). Owner answer Q16 A made G2 pass once the outer cells and two spot cells pass (GATES.md lines 574, 616, 622, 679: "Spot (Q16 A)"). This reduction of inner-loop coverage is an owner amendment and it is not in the list. The consequence (pitch and yaw rate margins not flown) is mentioned only in passing at line 166.
Source: GATES.md "G2 verdict at freeze-7" (line 574) and G2 freeze-10 verdict (line 679). I could not read the Q16 text itself (the question file is closed); confirm the wording with the owner record before adding.
Fix: add to the amendment list: "[G2 inner-loop cells] The rate and attitude loops are judged on two spot cells (roll rate at 800 Hz, pitch attitude at 400 Hz), together with the 24 outer cells, instead of every inner-loop cell." Also add the controller-time-constant box to the "G3 controller time constant" entry: "0.88 to 1.02 times the mean plant time constant".

## MINOR

**10. 06:149.** "one setpoint gap of 22.5 ms against a 10 ms limit". The test limit is on the excess over the nominal period: gap 22.50 ms, excess 11.25 ms, limit 10 ms (`G2_SCORES.md` line 36, 94). Fix: "a setpoint gap of 22.5 ms, which is 11.25 ms longer than the nominal period, against a limit of 10 ms".

**11. 06:287 (figure g3_campaign caption).** "218 runs pass, 79 fail at least one item" are key 1 counts only. Source (`results/g3_campaign_f10/SCORES.tsv`): key 1: 218 pass, 79 fail; key 2: 246 pass, 51 fail; both keys pass 213; at least one key fails 84. The chapter text says a result counts when both keys agree, and item 2 is counted on either key (79). Fix: "On key 1, 218 of 297 scored runs pass; counting a run as failed when either key fails it, 213 pass and 84 fail." The figure itself must be checked to see whether it shows key 1 only.

**12. 06:214 versus 279-280.** Item 5 in the list is the original wording; the amended two-condition rule (recovery within 5 s with no new excursion, and a clean 5 to 10 s window) appears only 65 lines later. Fix: put the amended rule in the list and delete "The owner fixed item 5 to require..." or refer to it from the list.

**13. 06:208-216.** Item 3 of the source also requires roll and pitch mean at most 1.0 deg in attitude mode. Add it, or state that the list is abridged. The owner floor wording "no loss of control" for item 1 should also give the watchdog criteria (height loss, tilt above 60 deg for 0.5 s), which ch06 only mentions at line 428.

**14. 06:199.** "Saturation corner ... 10 % of flights" is ambiguous. Source: "10 % of runs (inside the corner set)", and the corner is C3 with ten flights out of 300. Fix: "corner C3, ten flights".

**15. 06:262.** "motor 3 is at 0.709" and "thrust scale is 0.351" are not explained. Fix: "available thrust 35.1 % of nominal, motor 3 limited to 70.9 % of its nominal output" (ch07:28 says "0.351 of nominal, one motor at 0.709" which is clearer). "Mass 30 % above nominal" is correct (`g3_draw.json` mass_scale 1.3; resolves NOTES_G).

**16. 06:273.** Describe the first repair candidate with its parameter and baseline: "the gap-blend time constant (\param{MC_INDI_ACT_BLD}, eq. in ch03) from 1.0 s to 0.10 s". The current phrase "between measured and modelled torque" is loose. Source: `report/01_inner_loop_design.md` line 266 (default 1.0 s).

**17. 06:331-335 (G4 results table).** All values are key 1 (key 2 gives, for example, hover R20 0.022-0.023 %, cruise R4 0.547-0.574 %). Add "key 1" to the caption, or give both. All values match `results/freeze10_s193/G4_SCORES.md`.

**18. 06:462.** "A mutation audit of 66 deliberate code breaks killed all 9 survivors" reads as if the audit killed the survivors. Source (GATE_STATUS, GATES.md): the audit killed 57 of 66; the 9 survivors were then killed by new tests. Fix: "57 of 66 deliberate code breaks were caught; new tests catch the other 9".

**19. 06:140-143, 165.** Spot-cell rows say "Met, thin" but the table gives no margin. Add the margin over the limit (+1.9 and +3.0 deg), as line 165 does. Also the G2 key result (line 172) says "there is no second key on the spot cells"; this is confirmed (`G2_SCORES.md` line 46), but the table should say so too.

**20. 06:23-27.** "The gates G2, G4 and G5 were flown on the final configuration." G3's full campaign was flown on the same frozen firmware but on an earlier simulator build (before the injector repair). Say so, because finding 2 depends on it.

**21. 06:207 (factor table).** "Controller gain versus plant gain, per axis | Owner box 0.8 to 1.2 times": the amendment list says the box was narrowed "because the identification step is expected to be within 10 %" (source: DECISIONS D-OWNER-Q22, "identification acceptance 10 %"). Add the sentence that the 20 % box leaves margin over the 10 % identification accuracy, or the reader will ask why 20 %.

**22. 07:32-34.** "Two measurements are available." is followed by one sentence with two facts. Fix: "Two observations are available." or merge into one sentence. Also the phrase "55 to 80 % of the counter-torque that PID applies for 0.2 s" needs "of the yaw counter-torque" (the source speaks of a clockwise rotor-speed collapse; source GATES.md Q27 item 4). Check that the word "counter-torque" is yaw.

**23. 07:78-84 (yaw control effectiveness).** The limit has a cause (derivation versus fit) but no impact. Add: "The default is about 25 % above the fitted value (205 against 163 to 166 rad/s$^2$). A controller gain above the true value lowers the loop gain, so the error is on the conservative side for stability, but a 25 % error is outside the 0.8 to 1.2 gain-error box of the robustness test, so the yaw behaviour at this error was not tested." Source: `report/01_inner_loop_design.md` lines 287 and 325-326.

**24. 07:86-91 (rotor inertia).** Give the unit and the impact. The source gives no unit; physically $5\times10^{-6}$ is kg m$^2$ (NOTES_G item: unit not in source). Fix: "a rotor inertia of $5\times10^{-6}$ kg m$^2$ (assumed)". Add the impact: "The spin-up term only matters when the yaw command changes quickly; no yaw test measures its error." Mark both statements for the owner to confirm.

**25. 07:121-124 (telemetry fallback).** "no stability margin was flown for the model-only path" is true for the final configuration only. Older builds measured it (`report/g2_margins.md` lines 66-68: roll gain margin 10 to 11 dB on pre-final builds, not a gate result). Fix: "at the final configuration". Also give the impact: with telemetry lost, the loop runs on the model of the actuator, with no blend; the consequence for margins is unmeasured.

**26. 07:116.** "the check always allows once the vehicle is armed" is correct (source: ch03 line 317, `report/04_limits.md` 4.4), but it should say "so a loss in flight is not refused or flagged by the check".

**27. 07:170-171 and ch08.** ch07 says the bring-up chapter measures the motor time constant and telemetry latency, starts tethered, and tests at full and low battery. `chapters/08_bringup.tex` is a 3-line stub at this review, so these references cannot be checked. Re-check when ch08 is written; the battery and notch items (07:152-155, 166) must appear there.

**28. 07:173-175.** "in its source chapters" is a development trail term. Fix: "in the working chapters this report was written from". Also give the 47 breakdown only if useful; it sums correctly (11+7+10+6+7+5+1 = 47, GATES.md G8 verdict).

**29. 07:19.** "The campaign shows the same family of failures more widely: ... 37 runs": the 37 runs include two corners that fail in every scored run (19 of 19). Add this, since it is the strongest evidence that the 2 Hz mode is not a single bad draw. Source: GATES.md "G3 verdict at freeze-10".

**30. 07:101-108 and 06:166.** "model cross-check disagrees with the measurement in three rate groups" is not explained in ch06/ch07. Add a pointer to ch05 (section "Linear models for the cross-check", ch05 lines 258-296). Impact of the 70 to 78 Hz lines (07:109) and of the hover excess below 30 Hz (07:107) is stated; good.

## Chapter-level findings

- Flow: method, then G1 to G8 in order, then amendments. Clear. The G3 section is the longest and the most important; a table row that says "details below" is acceptable.
- Cross-chapter: ch01's key result says "two flights lost control (one growing 2 Hz pitch oscillation, one by tilting past 60 degrees ...)" and "PID flown on the same draws did not lose control" (consistent with ch06). ch03 lines 264 and 321 point to ch07 for the saturation and fallback limits (consistent). ch05 says 7 of 8 vertical cells have no gain margin (consistent with ch06:159). No contradiction with ch01-05 beyond findings 5 and 7.
- Figures: step_attitude, g3_campaign, g4_noise_effort, g5_modes and limits_failures exist in `report/pdf/figures/`. Labels used by ch06/ch07 resolve (tab:criteria, ch:analysis, ch:bringup, sec:lim_*); fig:val_steps is created by the `\indifigure` macro. I did not compile the document, so I did not check page layout.
- Terminology: the symbol G1 means both the gate G1 and the control effectiveness parameter (G1_Y). In ch07 use "control effectiveness" and the parameter name only. "Firmware-only branch" and "main line" in the G7 table are project jargon; define as "a branch with only the firmware changes, started from the upstream main branch".

## NOTES_G.md items resolved

1. G3 item 2 "79 of 297": FOUND. `results/g3_campaign_f10/SCORES.tsv`: key 1 item 2 = 73 (64 item 2 only + 9 item 2 and 3), key 2 = 45, union 79 (73 + 45 - 39 both). Key 1 also has 6 runs failing item 3 only. GATES.md "G3 verdict at freeze-10". Ch06 is right; the figure caption basis differs (finding 11).
2. G2 z outer cells "4 of 8" versus "7/8": FOUND, 7 of 8 is right (`G2_SCORES.md`: only pt1_ax3_r800_s2 has a primary GM, 22.4 dB). The "4 of 8" text in `report/02_outer_loop_design.md` line 314 was not found by grep ("4 of 8"); the claim may use other wording. No impact on the PDF.
3. G3 gain-error box 0.8-1.2 versus draws 0.615-1.694: WRONG as an open problem, resolved (finding 1).
4. "mass 1.3" in draw 264: FOUND. `results/g3_campaign_f10/run_264/g3_draw.json` line 33-36, `mass_scale` 1.3, "x nominal mass"; GATES corner C3 "mass +30 %". The reading "30 % above nominal" is right.
5. G1.1 "-0.014 %": FOUND. GATES.md line 29: sim_ground_truth 56578 samples against gyro 56586 (8 fewer, -0.014 %), limit 0.1 %. The sign means the logger has fewer samples than were published. Ch06 can say "0.014 % of samples missing".
6. 47 unverified claims (20 checked): FOUND. GATES.md "G8 verdict (S257)": 47 = 11+7+10+6+7+5+1; 20 checked in two sessions. Not recounted in the chapters themselves.
7. J_r = 5e-6 unit and G1_Y fit unit: NOT FOUND in a source for J_r (`report/01_inner_loop_design.md` lines 325-326 give no unit). G1_Y unit rad/s^2 is FOUND (parameter table line 255, "205 rad/s^2"; the fit is compared with the same parameter). See finding 24.
8. G7 counts: FOUND. 239 tests at the S252 head and 244 after the arming check (GATES.md G7 verdict and note); "4 MISSING and 3 WEAK" rows (same section). Finding 7 about mixing heads.
9. 70-78 Hz lines: FOUND at headline level only, `report/04_limits.md` line 57 (A-54 70 Hz line, A-58 78 Hz line in 13 of 17 INDI position runs, a G4 matter). The anomaly file itself was not opened.
10. Cause of the lower roll phase margin (46.9 versus about 69 deg): NOT FOUND. `report/01_inner_loop_design.md` line 307 says the source does not state it. Correctly listed as unverified in ch07.
11. Fallback limits: partly FOUND. `report/01_inner_loop_design.md` line 309: "The model-only fallback at HEAD has no flown margin either", and `report/04_limits.md` 4.4 and 4.5. See finding 25 for the wording.
12. Figures used: all five exist in `report/pdf/figures/`.

## Not checked

- The PDF figures' contents (plotted data against the numbers in their captions), except for the campaign counts from SCORES.tsv.
- G5 per-seed values other than those named in `G5_VERDICT_AUDIT.md`, `G5_5_RESCORE_Q25.md` and `g5_gaps_s198/README.md` (the o2 limit 0.5685 m, worst margins, 0.234 to 0.248 m, 0.121 m, 1.94, 0.12, 0.970 m, 3.98 deg were checked there).
- The G1.6 timing numbers beyond the GATES.md statement; the 36 to 122 ms telemetry hook delay (taken from `report/04_limits.md`, anomaly file not opened); the arming-check unit-test counts (`results/q36_s258`, `results/q37_s259`).
- Text of owner answer Q16 (finding 9) and Q27 item 4 wording on which axis the "counter-torque" acts (finding 22).
