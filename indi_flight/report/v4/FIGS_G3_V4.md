# G3 robustness figures for report v4 (freeze 84a82071)

All PDFs in `report/pdf_v4/figures/`. INDI = freeze 84a82071 b150 (`build/q67_b150`, ulg.zst decompressed to `build/figsrc_q67_b150`); PID = p98 reference (`build/g3p6/p98_pid`, `results/p98_refly`), re-extracted unchanged.
Caches: `build/figcache_g3_q67/` (g3_{indi,pid}.npz, g3x_*.npz). Draws: 150 per stack (120 lhs + 30 corner), one seed per draw, identical on both stacks (pairing check: 0 mismatches). 119 paired scored draws = 150 - 28 early exit - 3 entry-refused (75, 76, 143); same 28/3 draws as the g3_q67 table.

- `g3_b150.pdf`: input `g3_q67/SCORE_SUMMARY_INDI.md` + `p98_refly/SCORE_SUMMARY_PID.md`; failing draws per item (denominator = pass+fail, 147/119/119/119/119 INDI). INDI fails 0/9/0/4/12 of 147/119/119/119/119 (items 1-5), PID 0/7/1/150/3. Caption: INDI fails item 2 on 9 and item 5 on 12 draws, so G3 is not passed. Check: INDI counts equal the g3_q67 table. NOTE: the PID item-4 bar (150/150) is the raw p98 score; under the Q35 C guard (ITEM4_Q35C.md) INDI item 4 counts 0 (4 shared failures), the bar does not apply that guard. Caption must say so.
- `g3_err_bands.pdf`: g3_cache, 119 paired draws, median + 5-95 % band on 0.05 s grid. Caption: PID shows a large lemniscate-phase oscillation, INDI error stays much smaller (unchanged story vs v3).
- `g3_rms_axes.pdf`: same data. Median RMS INDI / PID [m]: x 0.155 / 0.655, y 0.160 / 0.402, z 0.043 / 0.049, horizontal 0.223 / 0.782 (IQR INDI 0.204-0.301, PID 0.747-0.821). INDI < PID on 119/119 draws in x, y, horizontal; z 77/119 (65 %, no real gap).
- `g3_err_ecdf.pdf`: pooled horizontal-error ECDF, INDI far left of PID; vertical error nearly equal.
- `g3_rms_scatter.pdf`: per-draw horizontal RMS, all 119 points below y = x. INDI 0.14-0.57 m (worst draws 135-138, the C4 corner), PID 0.71-0.94 m. Fault draws (23 scored) INDI median 0.229 vs no-fault (96) 0.221 m; PID 0.774 vs 0.785. Correlation with steady wind: INDI 0.08, PID 0.09.
- `g3_effort.pdf`: motor command std (median) INDI 0.0167 vs PID 0.0136, peak 0.213 vs 0.199; 119 paired. Caption: INDI spends slightly more motor activity for a 3.5x lower horizontal RMS.
- `g3_att_rate.pdf`: PID logs attitude/rate setpoints (88.9/266.7 Hz); INDI logs none in the window (0 samples), so only a derived roll/pitch reference is shown and the two are not comparable. Caption: not evidence for or against INDI attitude tracking.
- `g3_fault.pdf`: fault draws 29 (23 scored INDI, 6 unscored), no-fault 121 (96 scored, 25 unscored); PID 150/150 scored. Caption: with the motor fault INDI RMS is about the same as without (0.229 vs 0.221 m, max 0.545 m), but the fault statistic is a survivor statistic (6 fault draws exit to stock).

Mismatches vs g3_q67 tables: none in counts (150 draws, 28 early exit, 3 missing, item fails 0/9/0/4/12, fault 23/29 scored). Differences from the v3 text (FIGS_G3_S478.md) are in values only (INDI RMS, worst draws, fault effect gone: v3 +33 %, now +4 %). The RMS and effort numbers above were recomputed from the cache by hand, not printed by the scripts, and are not in any table.

Script changes: `g3_cache.py` INDI source now defaults to build/figsrc_q67_b150 and cache to build/figcache_g3_q67; env `G3_INDI_SRC` / `G3_CACHE` (repo-root relative) select the v3 inputs again (build/g3p6/p98_b150, build/figcache_g3). `g3_figs.py` cache default repointed, same env `G3_CACHE`. `g3_b150.py` reads INDI from results/p12_refly/g3_q67, PID from results/p98_refly (v3 INDI path left in a comment).
Tests: `bench/report_figs_v3/tests/test_*.py` (g3_figs, indi_calc, p10_flight_figs, parse_v3) all pass (needed PYTHONPATH=/tmp/f1_pydeps for scipy); no test edits were needed, the tests use synthetic data.
Run: `PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 bench/report_figs_v3/g3_cache.py; ... g3_cache.py --extra; g3_figs.py; g3_b150.py`.
Unverified: layout of the PDFs was not viewed.
