# G4 / G5 / N text update (P9.9.2, G4/G5/N part)
File: report/pdf_v3/chapters/07_validation.tex (backup of the prior version: /tmp/07_validation.bak). Not compiled.

## Changed
- sec:val_summary rows: G4 profiles, G4 chatter, G5.2 (now passed), G5.3 hold, G5.3 mission, G5.5 (INDI and PID columns, freeze named); G5.11 row deleted. G5.7-G5.10, N1-N5 rows unchanged.
- sec:val_g4: all numbers from R3 (ba446c3a, binary 3d97667b); scorer-difference paragraph replaced (agree within 0.4 %); PID effort reference dropped (no PID G4 flights); chatter cruise 6.7-7.1e-4, 50 Hz probe named as earlier freeze, PID line named as earlier P6 flight; footnote D-OWNER-G4CHATTER.
- sec:val_g5: intro names ba446c3a for G5.2/5.3/5.5 (33/33 both keys), PID = tuned stock on 8bd32ce9; G5.2 moved from "not passed" to passed (amended band, D-AMEND-G52-XYBAND; 2 % band values reported); G5.11 paragraph removed (pointer to sec:lim_ekf kept); A-77 velocity-step offset stated; new subsection "Rows not flown again on the final freeze".
- sec:val_n: only a sentence naming freeze 0986b4b7 for the N rows.

## Sources per number
- G4 effort/chatter: results/p98_refly/g2g4_refly/SCORES_R3_G4.md (worst R20 cruise 0.03261 harsh s1 key 1; hover 0.01017; R4 0.3007; C20 8.13e-4, limit 9e-3 from p85_g4/SCORES.md limits; cruise line 6.7-7.1e-4 key 1 column), REFLY_HOLES_S472.md (hover_quiet_s2 re-flown, valid, PASS both keys). Scorer agreement 0.4 % computed by me from the key 1/key 2 table columns.
- 50 Hz probe 8.4e-5 / 2.68e-4: results/p6_g4_chatter50_s346/README.md. PID line 5.82e-4 20.3 Hz, windows 5.0/5.1e-4 at 33.3 Hz: results/p6_g4_s320/CHATTER_SCORES.md line 26.
- G5.2/G5.3: results/p98_refly/g5_refly/SCORES_G52_G53.md. PID: results/p85_g5_pid/SCORES.md (G5.2 band values, G5.5 10/24), results/p85_verdicts/VERDICTS.md (G5.3M 0.193, G5.3H 0.065, G5.5 0.502-0.71).
- G5.5 and vel step: SCORES_G55.md; A-77 in ANOMALIES.md.
- Kept rows G5.7-G5.9, N1-N5: results/p6_refly2/SCORES_G5B.md (binary 0986b4b7, README line 1).

## Unverified (also in the text)
1. A-77 cause (F5 integral); closing test on build/p98_g5/vstep_indi_s1 not done.
2. Kept rows G5.7, G5.8, G5.9, N1-N5 (and G5.10): ROWS_8BD32CE9.md does not list them, so no recorded three-part-rule decision; they stand on freeze 0986b4b7 flights. F2 (entry refusal) acts at entry, which G5.7/N1/N2 use. Owner/orchestrator decision needed (re-fly or record the skip argument).
3. Whether the 50 Hz probe freeze is 0986b4b7 or earlier: text says "an earlier freeze".
4. Scorer difference on G4 key 1 worst-line column per hover cell not read; text states only "no flagged window" for hover.

## Stale text outside my scope (not edited)
- 08_limits.tex sec:lim_g52 (still says G5.2 missed its limit) and sec:lim_ekf / sec:lim_passed (G5.11 "not passed as written"): need the owner-removal / pass update (P9.9.x limits part).
- C_traceability.tex lines 38-41 reference these sections; labels unchanged.

## Labels touched
None deleted or renamed: sec:val_g4, sec:val_g5, sec:val_n, sec:val_summary, tab:val_summary, fig:g4_profiles kept. No new labels.
