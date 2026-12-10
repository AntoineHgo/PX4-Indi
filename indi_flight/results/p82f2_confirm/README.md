# P8.2.f2 confirming flights, gain set F (SITL, 2026-12-10)

Set F: MC_INDI_ROLL_P/PITCH_P 9, XY_P 0.6, XY_VP 2.4 (driver.log prints "gain set F"; confirmed in drive.py/drive_bp.py, not re-read from ulg params).
Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 43fbe784b4a013a3919e59666e728c75b84078d499dee02f108c62bd3133a8be (rebuilt, build.out rc=0; not added to run.json files, drive.py does not write it).
Fly: fly_rest.sh (vstep_s1 flown earlier by cut agent; vstep_s2_cut = incomplete, moved aside). Raw in build/p82f2_confirm/. Pre-tests (vstep_s2, hover_s1): flight.ulg present, no crash/panic/failsafe in px4.log.
Score: score_vh.sh (track_metrics.py) -> m_*_F.json; bp: g2_accel_cell.py --Tp 20 --mass 0.61 -> score_<ax>_amp1.0_s<seed>_setF.json/.md (same tool as P8.2.e2).

## Vel step 2 m/s and hover (F vs set B from p82e3_training; B settle/overshoot in README there)
| cell | t90 s | rise 10-90 s | overshoot % | settle s | z dip min vz / z down cm (z up cm) | tilt max deg |
|---|---|---|---|---|---|---|
| vstep s1 F | 0.439 | 0.414 | 0.76 [old window: 4.95] | 0.946 | vz -0.136 / 12.9 (1.3) | 27.6 |
| vstep s2 F | 0.436 | 0.411 | 1.20 [old window: 5.64] | 0.956 | vz -0.131 / 11.1 (1.4) | 27.5 |
| vstep s1 B | - | 0.431 | 1.20 [old window: 5.96] | 0.93 | z cm up/down 1.3 / 8.9 (sign as in e3 table) | 28.5 |
| vstep s2 B | - | 0.450 | 0.93 [old window: 5.70] | 0.97 | 0.7 / 11.6 | 28.5 |
| hover s1 F (30 s) | | | | | z_rms 0.070 (about mean 0.014), xy_rms 0.043 (about mean 0.029) | 0.4 |
Hover B s1: xy_rms 0.040, z_rms 0.066 (s2 0.043 / 0.027). F hover z_rms about mean is small; the 0.07 z_rms is mostly a mean offset.
Overshoot column: new window (ends at the step-down edge), see the scorer fix in GATES.md ("Scorer fix 2026-12-10"); re-scores in results/p82f1_vstep_diag/README.md. Old-window values in brackets.

## xy break points, Tp 20, amp 1.0 (xcheck tol 1.5 dB / 10 deg)
| cell | valid | PM deg | GM dB (plateau) | DM ms | crossover Hz | xcheck dB/deg |
|---|---|---|---|---|---|---|
| x s1 | NO | 48.42 | 8.75 (9.01) | 336.0 | 0.40 | 1.06 / 14.8 (phase breach) |
| x s2 | yes PASS | 49.55 | 8.79 (9.04) | 343.5 | 0.40 | 0.29 / 7.8 |
| x s3 | yes PASS | 52.75 | 8.77 (9.02) | 378.8 | 0.39 | 0.89 / 7.9 |
| y s1 | yes PASS | 50.74 | 8.77 (9.02) | 365.9 | 0.39 | 0.35 / 9.6 |
| y s2 | yes PASS | 49.02 | 8.61 (8.89) | 345.7 | 0.39 | 0.50 / 9.8 |
| y s3 | NO | 49.66 | 8.80 (9.05) | 352.1 | 0.39 | 0.62 / 12.0 (phase breach) |

Set B (e2, Tp 10): PM 48.9-51.5 valid cells, GM 8.9 dB, crossover 0.38-0.41 Hz, DM 330-375 ms. F matches B within seed spread (PM 48.4-52.8, GM 8.6-8.8, 0.39-0.40 Hz); F is not worse. 2 of 6 cells invalid on cross-check phase only (all 29/29 lines kept, coherence >= 0.94); PM values of those cells are consistent with the valid ones.
