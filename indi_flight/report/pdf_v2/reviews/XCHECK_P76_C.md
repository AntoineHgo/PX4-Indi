# XCHECK P7.6 C: chapters 08, 09, 10 and appendices A, B, C against P6 results

Sources: design/v2_results_inventory.md, results/p6_refly2/SCORES_*.md, results/p6_g3_b150/{SCORES_P6_G3,LOC070_CAUSE}.md, results/p6_g3_pre/*, QUESTIONS.md digest, pr/indi-control (docs/en/flight_modes_mc/indi.md, src/modules/mc_indi_control).
Format: chapter:line | was | now | source. Lines are those of the file before this pass.

## Chapter 08 (limits)
Verified at source and unchanged: PM 30.5-32.8, GM >= 7.2, DM >= 208 ms, z PM 60.5-62.9, z cell invalid 10.3 vs 10 deg, 8 Hz peak 5.5-7.6 / 9.0 / 1.0-1.4, within 1 % (SCORES_ACCEL, ACCEL_INV README); step gap 7.97-9.42 %, OS > 5 % in 4 cells, earlier 9.0-10.2 % (inventory P6.G2.STEP_RP); G3 counts, item 2 key counts 18/15, 5 disagreements, draws 3/10/30/34 INDI-only, PID draw 21, item 4 shared 24/28/32/47, item 5 seven INDI-only draws, 29 early exits, 52 / 73 (SCORES_P6_G3); draw 70 numbers (stale +53 ms, 82 deg, 600 deg/s, 100 ms bridge, 0.44 s) (LOC070_CAUSE); 016/017/018 item 2 text (OSC016_017_CAUSE); G5.2 4.06/4.059/0.66/0.04, PID 4.30, OS 0.042/0.104, earlier 3.06; G5.11 numbers; G4 chatter numbers, "14 of 18 differ > 2 %" (14 FAIL rows of 18 in SCORES_G4); G5.8 1.013-1.014 / 0.010; wind reference.
- chapter08:~28 | "tilt path ... so the shortfall comes from the tilt path" stated as conclusion; FLAG | no cause stated; z loop contrasted, "no experiment separated the stages"; FLAG removed | none in sources (MINOR, flag resolved by rewriting)
- chapter08:~34 | "overshoot of 4 to 6 %" | "3.9 to 6.2 %", no test links the two | SCORES_STEP 3.87-6.23 (MINOR)
- chapter08:~37 | "Raising the phase margin means lowering the rate gain, and the rate-loop margins rise as the gain falls" (implies xy margin follows) | rate-loop PM 44.1 / 46.2 / ~49 at K 10 / 8.5 / 7; xy effect "not measured" | QUESTIONS.md 2026-12-05 digest item 2b (MAJOR: unsupported inference)
- chapter08:~52 | FLAG integrating term / drag model guess | "fails at every rate gain tried, appears under drag, which part leaves the gap not tested"; FLAG removed | QUESTIONS.md item 2b "STEP_RP fails at every K (drag)" (MINOR)
- chapter08:~54 | "yaw step settles in 1009 to 1059 ms" | "estimated settling time" (truth exceeds, see ch07) | inventory P6.G2.STEP_YAW (MINOR)
- chapter08:~57 | "outer loop corrects this over time ... appears as slower acceleration, not position error" | "tracking rows show no position error attributable to it" | claim not tested (MINOR)
- chapter08:~67 | item 1 "all four ended early" only | added: draw 58 failure occurs after re-entry into INDI, draw 70 before the exit | LOC070_CAUSE sect. 5, task G3 facts (MINOR)
- chapter08:~73 | "time constant 1.27 times nominal, asymmetric" , "gusting wind of 5.9 to 9.4" | falling 1.27x, rising 0.58x; wind 5.85 steady, 9.44 gust peak | LOC070_CAUSE sect. 1 (MINOR)
- chapter08:~80-84 | FLAG; "cause is a design choice and not a tuning error"; "LOC before stock stack takes over in 4 of 150, all with a telemetry fault in strong wind"; remedy "obvious change" | cause stated for draw 70 only, 58/103/140 not established, "strong wind" dropped, remedy "could be tested; was not"; FLAG removed | LOC070_CAUSE (draw 58 LOC after re-entry; 103/140 not investigated) (MAJOR: generalised a single-draw cause)
- chapter08:~108 | pre-test item 4 0.58-0.65 m on 12 of 19 presented as unexplained | traced to GNSS delay mismatch of the pre-test set-up, corrected, sufficiency not confirmed by a matched re-fly | results/p6_g3_pre/A70_CHECK.md (MAJOR: omitted known cause)
- chapter08:~129 | FLAG "cause lies in the test" | "stock stack misses the same seed, miss not specific to INDI; cause not analysed" | inventory P6.G5.2, D-AUTO-A-G52 (MINOR)
- chapter08:~139 | "cause is the design: INDI holds position in new estimator frame; stock Hold flies back" and outlook of outer-loop change | pre-test finding stated (INDI re-anchors to reset estimate, truth ends at offset; estimate returns toward truth in 2-5 s in both stacks; row not passed as written, test defect both stacks); outlook sentence removed | results/p6_g5_11_q49_s342/README.md (MAJOR: stock behaviour claim unsupported)
- chapter08:~153 | "scorer's way of measuring the span was the likely problem" for G5.10 invalid | step did not drive all four motors to full command for 1 s (0.054 s); separate note: recovery None because scorer reads to end of log | results/p6_g5_10_s311/README.md (MAJOR: wrong reason)
- chapter08:~162-167 | G4 chatter: duplicated PID-line sentences, "sustained RMS 5.0e-4 in PID not reproduced" | one sentence: PID flown with same 33 Hz stream shows 4.96e-4 line, unflagged | results/p6_g4_chatter50_s346/README.md l.17 (MINOR)
- chapter08:~173 | "gaps 271-804 ms in five cells ... control unaffected ... hole report counts two further topics ... fixed at next change" | five rate-loop cells plus two exit-silence runs (271, 281 ms); command topic checked gap-free in one cell; script counts non-gate topics; gate topics <= 0.053 %; dev-trail removed | HOLE_CLASS_CHECK_S378.md, SCORES_G5B.md l.57,59,73 (MINOR)
- chapter08:~192 | "thrust step of 7.9 to 9.1 % against the 10 % limit" | "0.20 to 0.37 %" | SCORES_G5B N1 row (BLOCKER: wrong number; ch09 already says 0.37 %)
- chapter08:~192 | "tilts by about 42 deg at peak when it stops from 3 m/s" | removed | no source in SCORES_G5B / inventory (only design/v2_inputs.md) (MAJOR, unverified)
- chapter08:~193 | "needs failsafe parameters ... will not arm, refuses re-arm while INDI selected" as mode requirements | set-up vs module split; re-arm consistent with mode arming check "cannot run landed" | v2_inputs, McIndiControl.cpp replyToArmingCheck (MINOR)
- chapter08:~196 | "holds the last setpoint for 200 ms when the stream stops" | holds position and yaw at the point where the setpoint went stale, after 200 ms | docs/en/flight_modes_mc/indi.md Setpoints, QUESTIONS Q39 (MAJOR: wrong behaviour)

## Chapter 09 (bring-up), checked against docs/en/flight_modes_mc/indi.md on pr/indi-control and McIndiControl.cpp / MeasuredRotor.hpp
- chapter09:~10 | "entered only while every check of the arming check holds ... event that names the reason" | warning "INDI control: mode not available" with reason codes 1-5; missing rpm prevents entering, not arming | docs Enabling the Mode, McIndiControl.cpp reportNotReady (MAJOR: mismatched mechanism)
- chapter09 table | missing telemetry "refused with an event naming the rotor speed" | warning with reason code 3 | same (MINOR)
- chapter09 table | W_MAX row | added reason code 1 and THR_MDL_FAC range (0,1]; new row "Hover thrust" (MC_INDI_THR_HOV, default 0.5, reference 0.137) | docs Requirements, A_parameters, 4040 airframe (MINOR, completeness)
- chapter09 table | frozen rule (0.5 s, 2 %) | verified: kFrozenCommandVariation 0.02, FRZ_T 0.5; 20 ms stale (kSampleMaxAge_us 20000) | MeasuredRotor.hpp (ok)
- chapter09:46 FLAG | round-up / 2x rule and identification procedure not stated | now stated as advice of the user documentation, "this report did not test that rule"; identification procedure referred to the docs page | docs "Identifying the Control Effectiveness" (resolved)
- chapter09:~62 | take off in "Position or Hold" | "Takeoff or Position"; setpoint source needed, without one the mode only holds | docs Entry / Setpoints (MINOR)
- chapter09:~65 | entry "thrust step at most 0.37 %, tilt at most 0.93 deg in hover" | hover: 0.52 % / 0.04 deg (max 0.519 %, 0.034 deg); at 3 m/s 0.37 % / 0.93 deg | SCORES_G5B N1 table (MAJOR: moving-entry numbers labelled as hover)
- chapter09:~70 | "needs failsafe parameters set after the ground link is up before it arms"; "4 of 150 draws led to LOC before hand-over" | first removed (set-up property, see ch08); LOC statement restricted to the analysed draw; "loss for more than 100 ms makes the mode unavailable"; first-flight advice marked as recommendation not validated procedure | v2_inputs, LOC070_CAUSE, docs Rotor-Speed Loss (MAJOR)
- 20 ms telemetry value: derived from the 20 ms stale limit (kSampleMaxAge_us), not a docs "50 Hz" figure; kept as "at least every 20 ms". Docs page requires angular velocity interval 0.125-20 ms; not added.

## Chapter 10 (conclusion)
- chapter10 | "in 4 of 150 draws that led to a loss of control before the hand-over" | "4 of 150 draws with rotor-speed fault lost control; in the one draw analysed the loss came before the hand-over" | SCORES_P6_G3, LOC070_CAUSE (MAJOR)
- chapter10 | "holds the last setpoint for 200 ms only" | holds the position where the setpoint went stale once older than 200 ms | docs Setpoints (MAJOR: wrong behaviour)
- chapter10 | interpolation "removes" the chatter line | "a 50 Hz probe reduced the line; interpolation itself not tested" | CHATTER_SCORES / chatter50 README (MINOR)
- chapter10 | outlook per-motor stale: "not tested" added | (MINOR)
- verified: 23 rows / 16 / 6 / 1; zero diff of commander, allocator, allocation library, land detector, mc_pos/att/rate_control on main...pr/indi-control (git diff --stat empty); rc.mc_apps adds only the MC_INDI_EN start line; PRs #2 (pr/indi-sim) and #3 (pr/indi-control) open on the fork, #1 closed, stacked (pr/indi-sim ancestor of pr/indi-control).

## Appendix A
All 36 parameters, order and defaults match mc_indi_control_params.yaml on pr/indi-control. Frozen column matches airframe 4040 (K_R/K_P 8.5, ACT_TC 0.033, W_MAX 2700, THR_MIN 0.05, THR_HOV 0.137); K_Y has no frozen value = default 10 (correct). EN = 1 is set by the harness, not by 4040. No change.

## Appendix B
- FLAG (W_MAX refusal, own parameters): W_MAX 0 refusal verified (mc_indi_control_params.yaml, reason code 1, McIndiControl.cpp event text); ID_OK drop and conservative K defaults: QUESTIONS.md item 14; "own parameters, stock untouched": docs "does not change their parameters", stock diff empty; "No threshold is lowered": MODE_GATE_AMENDMENTS.md l.4. FLAG removed, text unchanged.
- Unverified in B: names of the two first-version modules and "a parameter selected which controller flew" (taken from the archive description, not re-read).

## Appendix C
- C:~5 | "Paths in the first and fourth tables" | "first table" (fourth table has none) (MINOR)
- C D-FREEZE / D-OWNER-K-RESPONSIVE | "rate bandwidth 8.5" | roll and pitch 8.5, yaw 10 default | airframe 4040, task note (MAJOR, K_Y)
- C evidence table | added P6.G5.9R, G5.11 pre-test README, G5.10 README, draw 70 LOC070_CAUSE, A70_CHECK, OSC016_017_CAUSE, HOLE_CLASS_CHECK | files exist (MINOR, completeness)
- Verified: all 21 code-map paths exist on pr/indi-control; all evidence paths exist; all D-ids appear in QUESTIONS/DECISIONS/inventory.

## Other files touched (outside scope, same facts)
- chapters/00_summary.tex l.19, 25, 20: hover entry numbers split (0.52 % / 0.04 deg hover; 0.37 % / 0.93 deg at 3 m/s); "Four lose control ... because one stale motor invalidates all four" restricted to the analysed draw; link-loss line now also states last-heartbeat reference (13-14 ms over in two of three), per Q48 PASS 3/3 on flag reference (MAJOR/MINOR).
- chapters/01_introduction.tex l.68: \Cref on unnumbered chapter label gave an undefined-reference warning; replaced by words.

## K_Y
No v2 chapter says K_Y 8.5 (ch04 l.339 and ch06 already say roll/pitch 8.5, yaw 10). design/v2_results_inventory.md header still says K_Y 8.5; not edited (outside pdf_v2).

## Unverified
- "Setpoints in global coordinates work in offboard mode only" (ch08), "backup cadence" scope item: from design/v2_inputs.md only.
- Removed "peak tilt ~42 deg stopping from 3 m/s": no source in P6 results.
- Why failsafe lags the 100 ms bridge (~0.3 s), and the draw 58/103/140 mechanisms: open in sources.
- Status-topic gap: motor commands gap-free checked in one cell only.
- GATES-level limits (G5.2 0.3/0.5/4 s etc.) as in XCHECK_B.
- Rule "round ACT_TC up / 2x over-estimate" is the docs' claim, no P6 test.
- Re-arm refusal cause: inferred from the arming-check reply (can_arm_and_run false when landed), not tested.

## Build
./build.sh: 64 pages (main text under 100). Undefined references: 0 after fixing 01 l.68 (was 1). Overfull hbox: 1 (ch03 l.71-76, 7.5 pt, not in scope). Underfull: 51 (pre-existing class).

## Counts
BLOCKER 1 (N1 thrust step 7.9-9.1 % -> 0.20-0.37 %); MAJOR 13; MINOR 18; FLAGs resolved: 6 of 6 (ch08 x4, ch09 x1, B x1); none left in my files.
