# P8.3.f PID z re-tune (2026-12-10)
Plan: 1 model bias on current z (Z_P 1.2 / Z_VEL_P_ACC 5), 2 pick gains, 3 fly z bp s1 (then s2, s3), 4 vel step + H1 if PM moved, 5 results/PLAN, 6 commit.

## 1. Model bias
pid_outer_model.py on quad5in_pid_tuned.params (Z_P 1.2 / VP 5): zacc PM 60.2 deg, GM 27.1 dB, fc 0.81 Hz. Measured (GAPS.md): PM 42.2-42.8, GM ~17 dB, fc 0.48 Hz. Bias: PM -18 deg (model overpredicts), GM -10 dB, fc model too high by 0.33 Hz (large; model misses z lag, design note: 0.2-0.3 s).

## 2. New gains
Old MPC_Z_P 1.2 / MPC_Z_VEL_P_ACC 5.0 -> new 0.8 / 6.0 in bench/params/quad5in_pid_tuned.params (xy, rate, att, z I/D untouched).
Model (sweep z, Z_I 2 / D 0): old zacc PM 60.2, new 65.1 (minus 18 bias = ~47, margin 2 deg), GM 25.7 dB model (minus 10 = ~15.7, >= 6), zvel/zpos separation 7.0 (old 3.9). Neighbours: 0.6/5 66.7, 1.0/6 63.2 (~45 borderline), 0.8/5 64.5. 0.8/6 chosen: round, highest pos+vel crossover that keeps >= 2 deg margin after bias. Bias may not be gain-independent (fc mismatch), the flight decides.

## 3. z break point flights (Z_P 0.8 / VP 6), Tp 20, commands as CAMPAIGN.md, output name bp_z_s<n>_z08 (raw under build/p83c_pid/, untracked; JSON/MD in camp/bp_z_s<n>_z08.*)
    run_wt_control.sh -n p83f_bp_z<n> -t 1000 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -- python3 indi_flight/results/p83c_pid/drive_accel_pid.py 4 bp_z_s<n>_z08 <n> z 20 1.0   (scorer g2_accel_cell.py --axis z --Tp 20 --mass 0.61 --c-source pid)
s1: valid, PASS, PM 53.00, GM 17.22 (plateau 16.62), DM 279.4 ms, fc 0.53 Hz, coh min 0.993, 29/29 bins, xcheck 0.85 dB / 9.0 deg (limit 10), no flags. Model predicted ~47; actual +5.8 above.
s2: valid, PASS, PM 51.78, GM 17.25 (plateau 16.64), DM 274.7 ms, fc 0.52, coh min 0.987, xcheck 0.51 / 8.8, no flags.
s3: valid, PASS, PM 52.49, GM 17.21 (plateau 16.61), DM 281.3 ms, fc 0.52, coh min 0.989, xcheck 0.53 / 9.1, no flags.
Old (1.2 / 5): PM 42.2 / 42.8 (s2 invalid) / 42.2, GM ~17, fc 0.48. New: PM 51.8-53.0 (all 3 valid, >= 45, GM >= 6 pass), GM unchanged, fc 0.52-0.53 (slightly higher, 0.48 -> 0.52). Observed PM bias then: model 65.1 vs measured ~52.4 = -12.7 (old point -18), i.e. the bias is not constant (about -13 to -18 over this range).

## 4. Vel step and hover/H1 (cells as CAMPAIGN.md: drive.py ... pid, outputs build/p82e4_heldout/pidz_*, metrics camp/m_pidz_*.json; one seed each)
| cell | old (Z 1.2 / 5) | new (Z 0.8 / 6) |
|---|---|---|
| vstep s1 rise / overshoot % / settle s / tilt | 1.09 s / -5.96 [old window: 2.98] / 4.80 (cap) / 30.8 | 1.075 s / 2.82 (old window, not re-scored) / 4.80 (cap) / 30.9 |
| vstep s1 vz up peak m/s | 0.217 | 0.212 |
| hover s1 z_rms / z_rms about mean / xy_rms | 0.038 / 0.018 / 0.042 | 0.056 / 0.013 / 0.044 |
| H1 traj_lemniscate s3 h_rms / h_max / z_rms / z_max / tilt | 0.411 / 0.668 / 0.043 / 0.086 / 34.9 | 0.403 / 0.657 / 0.052 / 0.085 / 35.4 |
Reading: xy cells unchanged (as expected, xy untouched). Hover z_rms is higher (0.056 vs 0.038) while the scatter about the mean is lower (0.013 vs 0.018): a z offset of about 5 cm rather than noise (lower Z_P 0.8 with I 2 leaves a slower recovery of a constant error; not investigated, one seed each). H1 z_rms 0.043 -> 0.052. Seed-to-seed spread of z_rms not measured, so hover/H1 z differences are single-seed (unverified as material). Nothing else moved.
