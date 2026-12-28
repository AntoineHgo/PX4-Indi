# p17 R2 G2.ACCEL per-bin cross-check breaches, 7 xy cells (ac424d5c20)

Source: build/p17_refly/score/r2/accel_indi_g2accel_<cell>.json, xcheck.per_bin_breach_bins (dB / deg). Classes as in ../p12_refly/r3f/EXPLAIN_XCHECK_R3F.md. F5 = 0.20-0.35 Hz, phase -10..-17 deg. A-86 covers z only; no z cell breaches here. F5 attribution is by signature; the model what-if was not rerun.

| cell | bins (Hz: dB / deg) | class |
|---|---|---|
| x_amp1.0_s1 | 0.20: -0.89 / -15.0; 0.30: -0.07 / -11.9 | F5 |
| x_amp1.0_s1 | 2.90: -0.24 / -10.1 | outside 0.20-0.35; R3F's 2.90 Hz class (ZOH/EKF lag growth, -10.1..-10.3) |
| x_amp1.0_s2 | 0.20: -0.86 / -14.3 | F5 |
| x_amp1.0_s3 | 0.20: -0.10 / -10.4; 0.25: 0.40 / -13.9; 0.35: 0.18 / -12.0 | F5 |
| x_amp2.0_s1 | 0.20: -0.46 / -13.0; 0.25: 0.03 / -10.9 | F5 |
| y_amp1.0_s1 | 0.20: 0.45 / -11.7; 0.25: -0.19 / -10.5; 0.30: -0.14 / -10.0; 0.35: 0.17 / -10.9 | F5 |
| y_amp1.0_s2 (INVALID) | 0.30: 0.07 / -12.3 | F5 |
| y_amp1.0_s2 (INVALID) | 0.20: -0.75 / -21.4 | UNEXPLAINED: phase beyond -17 deg; cause not identified (the cell also has the log dropout; no link shown) |
| y_amp1.0_s3 | 0.25: 0.61 / -15.4 | F5 |

Unexplained: 1 bin (y_amp1.0_s2 0.20 Hz, in the invalid flight). PM model minus measured 6.4-9.1 deg on the 7 cells. No ANOMALIES.md row added.

Re-fly of y_amp1.0_s2 (valid, build/p17_refly/score/r2_refly/accel.json): 0.20: 0.86 / -15.5; 0.30: -0.55 / -10.2, both F5. The -21.4 deg at 0.20 Hz did not recur.
