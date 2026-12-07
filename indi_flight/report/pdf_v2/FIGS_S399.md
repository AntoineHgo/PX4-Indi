# Figures S399 (inner-loop diagram, G2/G3/G4 figures)

## Made
- `diagrams/inner-loop.tex`: TikZ block diagram (attitude P, rate gain, INDI increment, IndiAllocator, plant, gyro, rpm, torque feedback and blend). Referenced by ch. 4 (`fig:inner_loop`).
- `bench/report_figs_v2/`: `style.py` (copy, OUTDIR -> pdf_v2/figures), `data_v2.py` (markdown table parsers), `fig_g2_margins.py`, `fig_g3_b150.py`, `fig_g4_profiles.py`, `make_all.sh`, `tests/test_parse.py`.
- Outputs: `figures/g2_margins.pdf`, `g3_b150.pdf`, `g4_profiles.pdf`.
- Inserted: ch. 6 after the crossover sentence (`fig:margins_all`), ch. 7 G3 (`fig:g3_items`) and G4 (`fig:g4_profiles`); one referencing sentence each, no other wording changed.
- README.md "Diagrams and figures": regeneration line appended.

## Sources of every number (parsed, nothing hard-coded except G4 limits)
- G2 rate margins: `results/p6_refly2/SCORES_RATE.md` per-cell table, key 1 columns (15 cells).
- G2 accel margins: `results/p6_refly2/SCORES_ACCEL.md` xy (7) and z (4) tables; GM = min(classic, plateau); invalid cells drawn open.
- G3: `results/p6_g3_b150/SCORES_P6_G3.md`, "INDI B150" combined P/F and "PID60" combined F tables (PID scored = 60).
- G4: `results/p6_refly2/SCORES_G4.md` per-cell table (R20, C20). Limits hard-coded in `data_v2.G4_LIMITS` from its "Limits used" table (markdown only source).
- Limits PM 45, GM 6, DM 2 periods: SCORES_RATE.md header / inventory line 17.

## Unverified / caveats
- Diagram is drawn from ch. 4 text by reading; not checked against `mc_indi_control` code. Torque-feedback block simplifies blend (model path T_a not drawn as a separate block); yaw G2 term and lead not drawn. Diagram scaled to about 0.85 on the page, small labels.
- DM limit line in the margins figure is 7.5 ms (loosest of 2.5/5/7.5); 800 Hz cells have a 2.5 ms limit. Accel cells assumed 800 Hz (SCORES_ACCEL.md cites 2.5 ms at 800 Hz).
- G2 figure uses key 1 only (keys agree within 0.2 per SCORES_RATE.md). Accel row is single-scorer.
- G3 item 2 "combined" counts include key-disagreement draws as failures (per the file). Items 2 to 5 denominators are 121 (150 minus 29 early exits). PID items 2 to 5 denominators assumed 60.
- Self-test values read by hand from the three tables (roll_800hz_s2 10.83/46.24/24.04, y amp1.0 s1 PM 30.51, INDI item 1 146/4, cruise_quiet_s3 C20 9.369e-4, etc.).
- Not done: G4 effort figure is R20/C20 only (no R4/clip panel).
- Not committed. Build: two latexmk passes, 55 pages, no errors, 0 placeholders.
