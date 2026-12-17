# Report v4 plan: changes from v3 (written S498 context, 2026-12-17)

Paths relative to indi_flight/. v3 = freeze ba446c3a (report/v3/OUTLINE.md, chapters report/pdf_v3/chapters/*.tex).
v4 = freeze 84a82071 (results/p12_pr3/FREEZE_84a82071.md, binary sha 688d81b6). Fixes: design/PR3_FIX_PLAN.md (C1-C9), Q67.
Status key: READY = can be drafted now. WAITS = needs R3F re-fly numbers (results/p12_refly/r3f/README.md: G2/G4 47, G5 R1 33, R6 39 on 688d81b6).
Interim numbers exist on 95a59131 (GATE_STATUS.tsv rows v4.*, GATES.md "G2/G4 re-fly on freeze 95a59131"). Draft with them marked "95a59131, to replace"; do not publish them as final.

## 1. Section table (v3 chapter -> v4 change)

| v3 ch | v4 change | Fix / evidence | Status |
|---|---|---|---|
| 1 Summary | New freeze id; one row per gate with new values. G3 row now NOT PASSED (items 2, 5), G2.STEP_RP NOT PASSED. Rows G2.RATE/ACCEL/STEP_YAW, G4, G5 take R3F numbers. | GATE_STATUS.tsv v4.*; GATES.md l.1028 and l.1065 | WAITS (G3, STEP_RP rows ready) |
| 2 INDI vs PID | PID numbers unchanged (PID stack unchanged, sha checked, PR3_FIX_PLAN "Re-verification"). INDI side from the P8.4/P8.5/P10 flights is on old freezes and is invalidated by C1-C5, C7. Needs a decision: re-fly or state "old freeze". | C1-C5, C7; results/p84b_campaign/COMPARISON.md; QUESTION below | WAITS (and unclear) |
| 3 Architecture | Add: base state through same delay/H (C1), allocator priority roll/pitch > thrust > yaw, base clamp, MPC_THR_MAX ceiling (C2), landed zero-increment and thrust setpoint publish (C3), mode shell changes (C6), reuse of stock limits (C7). Stock zero-diff statement: re-check after C8 (Kconfig, dead API). | results/p12_pr3/C1_IMPL.md, C2_IMPL.md, C2F_IMPL.md, C3_IMPL.md, C6A/B/C_IMPL.md, C8*_IMPL.md; design/01_inner_loop_design.md | READY |
| 4 Inner loop | Rewrite law section: filtered measured motor state as base, t_f path live, one exp discretisation (C1); fault hold zeroes increment; stale-rpm bridge from allocator model (C4, replaces F1 text); MeasuredRotor newest-report rule (Q67); entry bounds checked in enterMode, latch geometry+gains (C6). Gains K unchanged (parameters unchanged since 95a59131: FREEZE_84a82071.md). | C1_IMPL.md, C4_IMPL.md, C6*_IMPL.md, Q67_IMPL.md | READY |
| 5 Outer loop | Anti-alias accel path via sampleSpecificForce, filters redesigned on rate change (C5); landed handling (C3); z fix and F5 text keep, check wording. | C5_IMPL.md, C3_IMPL.md | READY |
| 6 Validation G2 | Replace all G2 numbers. RATE 15/15 PM worst 49.9 (95a), ACCEL z 4/4 xy 7/7 worst PM 45.01, STEP_YAW 3/3, STEP_RP 0/6 OS 14.6-23.8 % (final text, row did not move). Add sentence: margins shifted PM +4-9 deg, DM +12-14 ms, GM -1-2 dB vs v3, consistent with C1 (not separately investigated). Linear model does not model the synchronised base (open). | results/p12_refly/g2g4/SCORES_R4_G2RATE.md, SCORES_R2_G2ACCEL.md; results/p12_refly/step_rp/SCORES.md; results/p12_pr3/M_G2RATE.md | WAITS for RATE/ACCEL/YAW; STEP_RP text READY (check whether R3F re-flies it, see QUESTION) |
| 7 Validation G3 | Replace fully: 150 draws INDI re-flown, PID reused from p98. Items 1: 0, 2: 9 INDI-only, 3: 0, 4: 4 shared, 0 counted (Q35 C), 5: 12 (11 INDI-only). NOT PASSED. Draws 75, 76, 143 refused at entry (rate 3.1-6.3 rad/s vs 1 rad/s bound). Story: 95a59131 blocked 48 draws (RC1_CAUSE) -> Q67 fix. Failing-draw classification for items 2 and 5 is new work. | results/p12_refly/g3_q67/SCORES_INDI.md, SCORE_SUMMARY_INDI.md, ITEM4_Q35C.md, RC1.md; results/p12_refly/g3/RC1_CAUSE.md; GATES.md l.1065 | READY |
| 8 G4, G5, N | G4 18/18, G5 R1 33/33, R6 39/39, N2 9/9 after rule B (D-AUTO-B-N2DUP), A-84/A-85 notes. All numbers re-flown on 688d81b6. | results/p12_refly/g2g4/SCORES_R3_G4.md, g5/SCORES.md, r6/SCORES.md, r6/N2_RULEB.md | WAITS |
| 9 Limits | G3 limits: new items 2, 5 causes (needs classification), entry bound 1 rad/s refusing 3 draws, STEP_RP fail, thin xy PM margin, A-84/A-85 harness holes, G5.10 not tested. F1 stale-rpm limit changes with C4. | GATES.md l.1028-1100; results/p12_refly/r6/README.md | WAITS (G3 part READY) |
| 10 Bring-up | New defaults: x500 G1/G2 defaults, 5-inch values into airframe 4040, stock limits reused, reboot_required on MC_INDI_EN, delays/limits in seconds (C7); `stop` refused while armed+active, events enum, mode_req_prevent_arming (C6); rpm-loss >100 ms behaviour (C9). Parameter values: check against ROMFS, not v3. | results/p12_pr3/C7*_IMPL.md, C7_X500_G1.md, C8E_C9_IMPL.md | READY |
| 11 Conclusion | Rewrite verdict: G3 NOT PASSED, STEP_RP NOT PASSED, others per R3F. | as ch 1 | WAITS |
| A History | Add chain ba446c3a -> PR #3 review (design/PR3_REVIEW_CHECK.tsv, 39 items) -> C1-C9 -> 95a59131 -> Q67 -> 84a82071; D-OWNER-Q66, Q67, D-R3P-PART3, D-AUTO-B-N2DUP; R3P spot cells (results/p12_refly/r3p/R3P_SPOT.md). Traceability rows finalised last. | PR3_FIX_PLAN.md, FREEZE_95a59131.md, FREEZE_84a82071.md, JOURNAL.md | READY (rows for R3F wait) |

Count: READY 6 (ch 3, 4, 5, 7, 10, A history text), WAITS 5 (ch 1, 2, 6 numbers, 8, 11), mixed 1 (ch 9). STEP_RP text in ch 6 is ready.

## 2. Figures (v3 scripts in bench/report_figs_v3/, outputs now go to report/pdf_v3/figures; S.OUTDIR now points to report/pdf_v4/figures in all 7 scripts, done in task 1)

| Figure | Script | New data | Status |
|---|---|---|---|
| g3_b150 | g3_b150.py (reads results/p98_refly/ tables, must be edited to read g3_q67 SCORE_SUMMARY_INDI.md for INDI, p98 for PID) | results/p12_refly/g3_q67/ | READY |
| g3_err_bands, g3_rms_axes, g3_err_ecdf, g3_rms_scatter | g3_cache.py then g3_figs.py (needs INDI ulg from build/q67_b150, PID cache reusable) | build/q67_b150 | READY |
| g3_att_rate, g3_effort, g3_fault | g3_figs.py (g3_effort l.179, g3_att_rate l.200, g3_fault l.219; same cache as g3_err_*; see report/v3/FIGS_G3_S478.md F05-F07) | build/q67_b150 | READY if script found |
| g2_margins | g2_margins.py via data_v3.py (change D to results/p12_refly/r3f/ score files) | R3F G2 scores | WAITS |
| step_rp_overlay | step_rp_overlay.py (reads ulg of step_rp cells) | results/p12_refly/step_rp (95a59131) or R3F if re-flown | READY with 95a flights; WAITS if re-flown |
| g4_chatter, g4_profiles | g4_chatter.py, g4_profiles.py (data_v3 + ulg for spectrum) | R3F G4 scores and ulg | WAITS |
| p10_vstep | p10_flight_figs.py (INDI seeds from p98_g5 -> change to R3F g5 vstep) | R3F G5 R1 | WAITS |
| p10_rms_wind, p10_traj_mean, p10_gust_hover | p10_flight_figs.py; INDI flights are build/p10_figflights on an old freeze | needs INDI re-fly on 688d81b6, none planned in R3F | UNCLEAR: re-fly, or keep with "old freeze" caption, or drop |
| data_v3.py tests | bench/report_figs_v3/tests | update with the path changes | with each figure |

## 3. Drafting order (agent tasks, about 30 tool calls each)

1. Setup: copy v3 tree to report/pdf_v4 (v3 stays archived), new OUTLINE.md for v4, freeze id and path edits in preamble, check which v3 figure script made g3_att_rate/g3_effort/g3_fault. READY.
2. Ch 3 + ch 4 design text (C1, C2, C3, C4, Q67). Source: C*_IMPL.md, KEY2 files. READY.
3. Ch 5 outer loop (C5, C3) + ch 10 bring-up (C6, C7, C9, parameters from ROMFS). READY.
4. Ch 7 G3 text and numbers from g3_q67 scores; failing-draw classification of items 2 (9 draws) and 5 (12 draws) and entry-refused draws 75/76/143 (may need 2 tasks). READY.
5. G3 figures: edit g3_b150.py and g3_cache/g3_figs paths, run, test. READY (needs build/q67_b150 present).
6. Appendix A history and traceability skeleton. READY.
7. Ch 6 STEP_RP text and figure; draft G2/G4/G5 skeleton with 95a59131 numbers marked as placeholders. READY.
8. After R3F ends (chain_status.txt shows CHAIN DONE) and scoring: ch 6, 8, figures g2_margins, g4_*, p10_vstep with final numbers. WAITS.
9. Ch 1 summary, ch 9 limits, ch 11 conclusion, appendix traceability final; then consistency review and PDF build. WAITS.

## Unclear
- Does R3F re-fly G2.STEP_RP (8 flights)? README lists only G2/G4 47 + R1 + R6; verdict stands NOT PASSED either way.
- Ch 2 and p10_* figures: INDI side has no re-fly scheduled. Owner decision needed.
- 95a59131 vs 84a82071: Q67 touched only rotor-report code; R3F will show if numbers move.

## Resolved (orchestrator, S498, DECISIONS D-R4-SCOPE)
- STEP_RP: 6 INDI cells flown on 688d81b6 after the R3F chain, scored with the keyed step_rp scorer (task 8).
- Ch 2 and p10_* figures: keep existing data, each caption names its freeze (illustration only, no verdict).
