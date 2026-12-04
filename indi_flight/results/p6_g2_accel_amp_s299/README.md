# G2 accel z amplitude probe (S299): does the INVALID z cell change with excitation amplitude?
Setup: as ../p6_g2_accel_s297/README.md (binary /tmp/indi_pr_control/build/px4_sitl_indi, not rebuilt; quad5in, speed 4, nominal plant GPS_DLY 110, z multisine Tp 10, NP 5, seed 1, setpoint-streaming variant). drive.py is an unchanged copy of the s297 driver; only the amp argument differs. No firmware change. Not committed; amp*/ run dirs and z.ulg stay untracked.

## Band stays 8 Hz (not raised)
The multisine band is the constant MS_FMAX = 8.0 in bench/disturbance.py (not an argument; the driver spawns it with fixed options), and the scorer enforces c rate >= 8 x fmax (c is 89-100 Hz, so fmax <= ~11 Hz would be the most it allows; 20 Hz would be flagged "not scored"). Raising it needs a shared-file edit, not a driver argument, so 8 Hz was kept.

## Post-limit command
indi_control_status carries acceleration_setpoint ("velocity limits applied") but no post-limit acceleration/thrust demand. Only thrust_scale / saturated / thrust_unachieved exist (allocator outputs, not a c-after-limit). Post-limit c: not logged. No saturation fraction computed.

## Reproduce (one call at a time; n = 0p25 0p5 1p0, amp = 0.25 0.5 1.0)
    indi_flight/bench/run_wt_control.sh -n s299_a$n -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_amp_s299/drive.py 4 amp$n 1 z 10 $amp
    indi_flight/bench/run_wt_control.sh -n s299_sc$n -t 600 -- python3 indi_flight/bench/g2_accel_cell.py indi_flight/results/p6_g2_accel_amp_s299/amp$n/z.ulg --axis z --Tp 10 --dist-csv indi_flight/results/p6_g2_accel_amp_s299/amp$n/disturbance.csv --mass 0.61 --out-json indi_flight/results/p6_g2_accel_amp_s299/score_amp$n.json --out-md indi_flight/results/p6_g2_accel_amp_s299/score_amp$n.md
    # per-bin T_est (wrapper runs the scorer unchanged, captures gcd/gad after the filter correction; peaks match the scorer's T_peak)
    indi_flight/bench/run_wt_control.sh -n s299_te$n -t 600 -- python3 indi_flight/results/p6_g2_accel_amp_s299/t_est.py <same ulg/args> --out-json /dev/null --out-md /dev/null > t_est_amp$n.txt
Files: score_amp*.{json,md}, t_est_amp*.txt (all 25 bins: |T_est|, |a/c|, min coherence). c rate 100 Hz in these logs.

## Results (all three INVALID; seed 1, mass 0.61)
| amp | PM deg | GM dB (plateau) | DM ms | crossover Hz | \|T\| peak (at) | coh min kept | T_est 0.2/0.3/0.5/1.0 Hz | T_est 5.5/6.2/7.0/8.0 Hz | flags |
|---|---|---|---|---|---|---|---|---|---|
| 0.25 | 67.6 | 12.9 (8.8) | 259 | 0.73 | 4.73 (8 Hz) | 0.870 | 0.69/1.03/0.99/0.82 (coh there 0.34/0.14/0.63/0.98) | 1.57/1.77/1.96/4.73 | coh<0.9 near crossover; \|T\|>1.25; xcheck 1.50 dB/10.0 deg at tolerance |
| 0.5 | 61.2 | 14.5 (14.5) | 258 | 0.66 | 3.51 (8 Hz) | 0.890 | 0.89/0.93/0.87/0.55 (coh 0.64/0.66/0.94/1.00) | 1.64/1.87/1.60/3.51 | coh<0.9 near crossover; \|T\|>1.25 |
| 1.0 | 51.5 | 18.6 (17.9) | 446 | 0.32 | 1.55 (8 Hz) | 0.897 | 0.51/0.47/0.53/0.18 (coh 0.93/0.90/0.90/0.99) | 1.09/1.27/1.27/1.55 | coh<0.9 near crossover; \|T\|>1.25 |
Saturation fraction: not logged (see above). |a/c| (= 1/|F|, not T) is 0.2-0.26 at 0.2 Hz and 13 at 8 Hz in all three, i.e. the c->a ratio itself is amplitude independent; only T_est = (a-d)/(c-d) changes.

## Reading
1. Low-frequency T_est: ~0.9-1.0 at 0.25 and 0.5 m/s^2, 0.5 at 1.0 m/s^2 (0.2-0.6 Hz). So the T_est ~0.5 at amp 1.0 is amplitude dependent, consistent with a large-signal nonlinearity (cause still not identified).
2. Caveat for 1: at 0.25 the 0.2-0.5 Hz bins have coherence 0.14-0.63 (0.5: 0.64-0.94), so those T_est values are noisy; the 0.5 m/s^2 flight (coh 0.9+) is the trustworthy small-signal point.
3. Top bin: |T| at 8 Hz grows as amplitude falls (1.55 / 3.51 / 4.73), coherence stays 0.99-1.0, and the peak is at the 8 Hz band edge every time. It persists (worse) at small amplitude, so it is not a large-signal effect.
4. Not settled whether that is a real inner-loop peak: there |a/c| ~ 13, so T = (a-d)/(c-d) subtracts nearly equal numbers and is sensitive to d scale/timing error; the amplitude trend is unexplained. The band edge hides what lies above 8 Hz.
5. Margins move with amplitude (PM 52 -> 68, DM 446 -> 259 ms, crossover 0.32 -> 0.73 Hz) because the estimated L changes with it; no amplitude gives a valid cell here.
