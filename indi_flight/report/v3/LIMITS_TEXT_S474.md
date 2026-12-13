# Chapter 8 limits update (S474)
File: report/pdf_v3/chapters/08_limits.tex (backup /tmp/08_limits.bak). Not compiled, not committed. Freeze ba446c3a (binary 3d97667b) unless named.
Untouched: sec:lim_g3, sec:lim_g510, sec:lim_scope, G5.7/G5.8/G5.9/N text in sec:lim_passed.

## sec:lim_pm (kept, now "limit attached to a passing row")
- xy PM 45.52-48.40, GM 7.72-8.19, DM 321.3-369.1; z PM 58.44-61.73, GM 14.58-16.21, DM 232.9-251.9: results/p98_refly/g2g4_refly/SCORES_R2_G2ACCEL.md + x_amp2.0_s1 re-fly in REFLY_HOLES_S472.md (same as G2_TEXT_S473.md).
- Lowest PM 0.52 above limit: arithmetic 45.52-45 (07 says 0.5).
- PID PM 46.56-50.60, GM 15.92-16.13: results/p85_g2_pid/SCORES.md via G2_TEXT_S473.md.
- History 30.5-32.8 on freeze 0986b4b7 (P6): results/p85_verdicts/VERDICTS.md line 10 (P6 verdict column). 8bd32ce9 PM 49.57-52.86: VERDICTS.md (worst 49.57) and "p85 PM" column of SCORES_R2_G2ACCEL.md.
- Drop 2.7-6.4 (mean 4.7), lag 4.6-5.0 deg at ~0.4 Hz, GM window effect: results/p98_refly/g2g4_refly/EXPLAIN_R2_XCHECK.md section 1.
- Rate worst PM 45.26, loaded 44.87 vs quiet 45.84, 0.4-1 deg, Q63 q1 A: SCORES_R4_G2RATE.md, REFLY_HOLES_S472.md, GATES.md "G2/G4 re-fly on freeze ba446c3a".
- 8 Hz peak numbers: v2 numbers copied from 07_validation.tex, marked Unverified (earlier freeze).
- Removed: old "likely cause" paragraph and the rate-gain grid (44.1/46.2/49 deg) and "worst rate cell 46.2": no source on ba446c3a (rate worst is now 45.26).
- Possible error in 07_validation.tex line ~138 (not edited, outside scope): it says the 30.51-32.84 horizontal PM was on freeze 8bd32ce9 and that the vertical row had one invalid cell on it. Per VERDICTS.md the 30.5-32.8 was freeze 0986b4b7; on 8bd32ce9 xy was 49.57-52.86 PASS. The z invalid cell was on both. Chapter 8 uses 0986b4b7.

## sec:lim_step (kept, NOT PASSED)
- Raw step on 8bd32ce9: OS 15.8-17.0, gap 5.8-6.9, never settles: GATES.md amendment 2026-12-12 and VERDICTS.md.
- Amendment text (original vs shaped, jerk 4, ramp 0.657 s, a_sp 2.6277, hold 1.5 s, limits unchanged, no second redefinition): GATES.md "Owner amendment 2026-12-12 G2.STEP_RP (post-result)".
- 8bd32ce9 shaped 0/6, OS 14.85-25.02: GATES.md "G2.STEP_RP verdict on the shaped step (S430)".
- ba446c3a R5: 0/6 j4, OS 14.1-25.3, gap -6.3..-7.3 (union of both keys), settle k1 never x4 + 988/1496, k2 655-1448, j8 41.6 roll / 55.4 pitch, cluster pattern: results/p98_refly/step_rp_r5/SCORES.md.
- Overshoot rises with jerk, superposition prediction ~0 %, suspect jerk path unchecked: ANOMALIES.md A-75.
- STEP_YAW OS 0.03-0.08, settle 1038.75-1051.25: SCORES_R4_G2RATE.md via G2_TEXT_S473.md.
- Old 0986b4b7 numbers (OS 3.87-6.23, gap 7.97-9.42): kept as history from the old v3 text; source not re-read (previously cited R2/SCORES_STEP.md in C_traceability).
- Removed: "fails at every rate gain tried" and "margins do not explain it" (no source).

## sec:lim_g52 REMOVED
G5.2 passes 3/3 both keys on ba446c3a (SCORES_G52_G53.md). Only ref was C_traceability.tex line 36: changed to \cref{sec:val_g5} only (that file edited). Content moved to a new paragraph in sec:lim_passed.

## sec:lim_ekf (kept label, retitled "EKF reset behaviour (row G5.11 removed)")
- Removal reason, history xy 0.771 / hold 0.530, yaw PASS 3/3, "describe behaviour only, hold point rebased by the reset delta, no verdict": GATES.md "Owner amendment 2026-12-12 G5.11 (removed)".
- Pre-test offsets (0.57,0.77), (0.07,0.15) at +5 s, (0.02,0.03) at +11 s, tilt 1.14 / 9.80: results/p6_g5_11_q49_s342/README.md.
- 0.985-1.118 m, tilt 8.7-9.3, yaw 3/3 (on 0986b4b7 REFLY2): results/p6_refly2/SCORES_G5B.md lines 45-51.
- Z reset not tested: kept from old text; the GATES removal says xy and yaw only.
- Not flown on ba446c3a (statement from GATES: no re-fly); effect of F5 on hold: Unverified.

## sec:lim_passed (kept)
- New paragraph G5.2 band: amendment text (GATES.md "Owner amendment 2026-12-08 G5.2"), 2 % band 3.38/0.37/6.00: SCORES_G52_G53.md; PID 6.0/0.41/4.37: from 07_validation.tex (source results/p85_g5_pid/SCORES.md, not re-read); 4.06 s / PID 4.30 s old P6: from old ch 8 text, history.
- New paragraph G5.5 velocity offset: ANOMALIES.md A-77 (RMS 0.118-0.129, mean ~2.12, 8bd32ce9 0.010-0.014).
- "Logging gaps" paragraph: figures unchanged from old text, flagged Unverified on ba446c3a. Rest of section unchanged (G4 chatter paragraph still quotes 7.0-8.2e-4 and 8e-5 probe from the older freeze: Unverified, 07 now says 6.7-7.1e-4 on ba446c3a, SCORES_R3_G4.md; I did not change it, update it for consistency).
- Label sec:lim_passed kept (09_bringup cites it, frozen-value paragraph unchanged).

## Unverified list
1. Which gain-set-F change removed the 31 deg PM.
2. 8 Hz peak not repeated on ba446c3a.
3. 2.55 Hz bin of x_amp2.0_s1 on other cells (A-79).
4. A-77 cause.
5. Old 0986b4b7 STEP_RP numbers and G5.2 4.06/4.30 s not re-read.
6. F5 effect on EKF-reset behaviour.
7. Logging-gap figures and G4 chatter paragraph numbers in sec:lim_passed not re-read on ba446c3a.
8. 07_validation.tex freeze label for the 31 deg (see above).

## Orchestrator fixes S474
- 07_validation.tex l.137: PM 30.51-32.84 deg moved to freeze 0986b4b7 (results/p85_verdicts/VERDICTS.md row G2.ATT/ACCEL xy). Unverified: whether "vertical row had one invalid cell" in the same sentence belongs to 0986b4b7 or 8bd32ce9.
- 08_limits.tex l.162: cruise chatter RMS aligned with ch 7 (6.7-7.1e-4 on ba446c3a).
