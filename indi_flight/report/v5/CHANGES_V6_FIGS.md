# v6 figures and appendices (freeze ac424d5c20, binary 47b8d27a)
All commands from the repo root. V=indi_flight/bench/report_figs_v3, F=$PWD/indi_flight/report/pdf_v5/figures.
Common env: PYTHONPATH=/tmp/p16_pydeps OMP_NUM_THREADS=1 MPLBACKEND=Agg; python = /usr/bin/python3 -B.
A = `FIG_OUTDIR=$F FIG_SCORES=$PWD/indi_flight/results/p17_refly FIG_G2G4=$PWD/build/p17_refly/g2g4 FIG_R3=$PWD/build/p17_refly/score/r3 FIG_LABEL="ac424d5c20 (47b8d27a)"`
B = G3 inputs: copy build/p17_refly/g3/run_*.json to $W/src (W = mktemp -d), `zstd -d` run_*.ulg.zst into it (early exits are plain .ulg, not scored, not copied), then `G3_INDI_SRC=$W/src G3_CACHE=$W/cache G3_OUTDIR=$F`; `$V/g3_cache.py --jobs 4`, `$V/g3_cache.py --extra --jobs 4`, `$V/g3_figs.py`. $W deleted after. PID reference: build/g3p6/p98_pid (unchanged).

| figure | command | input | freeze |
|---|---|---|---|
| g2_margins | A $V/g2_margins.py | results/p17_refly/SCORES_R4_G2RATE.md, SCORES_R2_G2ACCEL.md (y_amp1.0_s2 = re-fly) | ac424d5c20 |
| g4_chatter | A $V/g4_chatter.py | SCORES_R3_G4.md, build/p17_refly/g2g4, score/r3 | ac424d5c20 |
| g4_profiles | A $V/g4_profiles.py | SCORES_R3_G4.md | ac424d5c20 |
| g3_b150 | G3_INDI_SCORES=$PWD/indi_flight/results/p17_refly/g3/ G3_OUTDIR=$F $V/g3_b150.py | g3/SCORE_SUMMARY_INDI.md; PID results/p98_refly | ac424d5c20 |
| g3_err_bands, g3_rms_axes, g3_err_ecdf, g3_rms_scatter, g3_effort, g3_att_rate, g3_fault | B | build/p17_refly/g3 | ac424d5c20 |
| step_rp_overlay | STEP_CG=1 STEP_OUTDIR=$F STEP_BUILD=$PWD/build/p17_step/freeze STEP_SCORES=$PWD/indi_flight/results/p17_step/CG_KEY1.md $V/step_rp_overlay.py | build/p17_step/freeze, centre of gravity; trace OS = scorer = CG_KEY1 on 8/8 | ac424d5c20 |
| p10_* | not redrawn | comparison flights of an older freeze | - |

Script changes (env overrides only, defaults unchanged): data_v3.py (FIG_SCORES, p17 re-fly cell), g2_margins.py, g4_chatter.py, g4_profiles.py (FIG_OUTDIR etc.), step_rp_overlay.py (STEP_CG).
Text: chapters/C_traceability.tex, chapters/B_review_changes.tex, pdf_v5/README.md. PDF not rebuilt.

## Text changes needed in chapters/07_validation.tex (not edited here)
- Captions g3_err_bands, g3_rms_axes, g3_err_ecdf, g3_rms_scatter, g3_effort, g3_fault: "freeze 4d47c8d3" -> "freeze ac424d5c20".
- g3_rms_axes: "0.226~m" -> "0.235~m"; "0.045 against 0.049~m" -> "0.039 against 0.049~m".
- g3_rms_scatter: "0.12 to 0.58~m" -> "0.13 to 0.60~m".
- g3_fault: "0.229~m with a fault and 0.221~m without" -> "0.237~m with a fault and 0.230~m without".
- Section sec:val_g3_pid text: "These are figure-only analyses on freeze ac424d5c20; they change no gate verdict."; median 0.226 -> 0.235 (freeze ac424d5c20); "on 75 of 119 in z" -> "on 86 of 119 in z"; motor std 0.0169 -> 0.0171.
- Unchanged and re-checked: PID 0.782~m, 0.71 to 0.94~m, fault PID 0.776/0.786~m, 119 paired, 23 and 96 draws.
- Test build of a /tmp copy of pdf_v5 finished (rc 0). The log showed an undefined sec:lim_item5_cause; the label exists in 08, so it is probably a first-pass warning (not checked in the last pass).
