# Figures g2_margins and g4_profiles on the final freeze ba446c3a (S477)

Sources (results/p98_refly/g2g4_refly/): SCORES_R4_G2RATE.md (rate, key 1, 15 cells), SCORES_R2_G2ACCEL.md (accel, 11 cells), SCORES_R3_G4.md (G4, 17 cells).
Re-fly overrides from REFLY_HOLES_S472.md, hardcoded in data_v3.py: roll_800 s1 (45.59/10.86/23.9), pitch_800 s2 (45.68/10.86/24.0), roll_400 s1 (45.84/9.14/26.7), accel x_amp2.0_s1 (48.40/8.19/369.1, valid), G4 hover_quiet_s2 (R20 0.0027466, R4 0.0084989, C20 2.53e-5, from r3/..._s472b.key1_metrics.json) which is absent from SCORES_R3_G4.md. Hence 18 G4 cells.
Scripts: bench/report_figs_v3/{data_v3.py,g2_margins.py,g4_profiles.py,tests/test_parse_v3.py}; they reuse report_figs_v2/style.py (OUTDIR redirected to report/pdf_v3/figures). v2 untouched.
Run: /usr/bin/python3 bench/report_figs_v3/tests/test_parse_v3.py; then g2_margins.py, g4_profiles.py.
Self-test: synthetic snippets of the three formats plus count check (15/11/18 cells, all accel valid): ok.
Cross-check vs tables (06 rate table, 06 accel table, 07 G4 text): roll 800 worst PM/GM/DM 45.59/10.72/23.9; roll 400 45.26/9.14/26.7; yaw 267 52.06/11.59/32.1; accel x amp2 s1 48.40/8.19/369.1; y amp1 s2 45.52/7.72/332.7; z amp1 s3 58.44/14.58/232.9; G4 worst hover R20 0.01017, cruise R20 0.03261, worst cruise C20 8.13e-4 (typical s1). All match.
Caption edit (06 line 128): "open markers are invalid cells" replaced by "all cells are valid"; the legend "invalid cell" entry removed. C_traceability lines 54-55 point to report_figs_v3.
Not done: PDF not built, figures not visually inspected.
