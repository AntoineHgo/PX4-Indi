# TASK8 figures on R3F data (freeze 84a82071, binary 688d81b6)

Run with `PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 bench/report_figs_v3/<script>.py`; outputs in report/pdf_v4/figures. No bench file was pinned by a chain_freeze.sha256 (only results/p6_refly2 has one, no hit), so files were edited in place. Old S472 re-fly overrides (p98) removed from data_v3.py.

## g2_margins (g2_margins.py via data_v3.py)
- Data: results/p12_refly/r3f/SCORES_R4_G2RATE.md (key 1) + REFLY_PITCH400_S1.md (replaces invalid pitch_400hz_s1: PM 51.14 / GM 8.14 / DM 40.75), SCORES_R2_G2ACCEL.md.
- Caption fact: INDI R3F, rate loops 15 cells (800/400/267 Hz, 1-2 seeds) + accel 11 cells; rate worst PM 49.47 (pitch_267 s1), worst GM 7.82 dB; accel xy worst PM 44.96 (x_amp1.0_s3, below 45, valid, the one FAIL), worst GM 7.30 dB (y_amp1.0_s3).
- Checked: per-loop minima printed from the plotted points equal the score-file header (roll 49.75/7.99, pitch 49.47/7.82, yaw 58.37/13.07, DM 37.6/37.6/38.9; z PM 58.46, GM 16.05).
- Unverified: DM limit line is still drawn at 7.5 ms (800 Hz: 2.5) as before; R4 header states DM >= 2.5 ms. Accel xcheck per-bin breaches (8 of 11 cells) have no ANOMALIES note (stated in SCORES_R2).

## g4_profiles (g4_profiles.py)
- Data: SCORES_R3_G4.md key 1 via data_v3 (18 cells, no refly).
- Caption fact: INDI R3F G4, hover and cruise x quiet/typical/harsh x 3 seeds, 18/18 PASS, clip 0; R20 and C20 per cell vs limits.
- Checked: max hover C20 0.000128 (harsh), max cruise R20 0.03211 (harsh s2), max clip 0, equal to the table.

## g4_chatter (g4_chatter.py)
- Data: same 18 cells; spectrum from build/r3f_688d/g2g4/indi_g4_hover_<noise>_s1/flight.ulg, window from build/r3f_688d/score/r3/g4m_indi_g4_hover_<noise>_s1.json (window_s).
- Caption fact: hover command spectrum seed 1 per profile; hover C20 2.03e-5 / 8.42e-5 / 1.28e-4 (quiet/typical/harsh) vs limits 0.004/0.006/0.012.
- Checked: numpy C20 from the ulg vs score ratio 1.000 / 1.000 / 0.997.
- Unverified: pyulog warning "'modified' timestamp seems very low" is benign. Cruise chatter flag at 33.3 Hz harness line (D-OWNER-G4CHATTER) is not drawn.

## p10_vstep (p10_flight_figs.py --vstep, new flag; the default main() still builds F08-F10 unchanged)
- Data: INDI seeds 1-3 from build/r3f_688d/g5/vstep_indi_s{1,2,3} (R3F). PID seeds 1-3 stay on the OLD build/p10_figflights/vstep_pid_s* (no R3F PID vstep exists; PID is not the INDI binary under test). Mixed provenance must be stated in the caption.
- Caption fact: velocity step 0 -> 2 m/s; INDI rise 10-90 0.34-0.35 s, overshoot 7.3-8.5 %, vs PID rise ~1.9 s, no overshoot.
- Checked: rms(vx-2) over the last 3 s = 0.118 / 0.105 / 0.120, equal to SCORES_G5_R1 (0.118, 0.104, 0.120; limit 0.2).
- Unverified: the INDI overshoot of 7-8 % is a figure-script metric on ground truth, not a G5 gate.
- F08-F10 (lem6, wind6, gust) were not touched; they remain on p98_g5 / p10_figflights.

## Tests
bench/report_figs_v3/tests (pytest absent, ran each test function via runpy): test_g3_figs 4, test_indi_calc 3, test_p10_flight_figs 1, test_parse_v3 6 (added invalid-k1 row, pitch400 refly, real-value spot checks): all pass.
