# R3F G2.ACCEL per-bin cross-check breaches: classification against EXPLAIN_R2_XCHECK.md

Source: build/r3f_688d/score/r2/accel_indi_g2accel_<cell>.json (axes.<ax>.xcheck.per_bin_breach_bins), freeze 84a82071, binary 688d81b6. Read-only; no verdict or threshold changed.
mag/phase = measured (-c/a) minus model F, as the scorer prints them (dB / deg). Per-bin coherence is NOT stored in the JSONs (only min over kept bins, "coh min" below); a per-bin value would need a re-score from z.ulg, not done.
Class F5 = EXPLAIN_R2_XCHECK.md section 1: bins 0.20-0.35 Hz with -10..-17 deg lag (integral `_velocity_integral`, wz 0.2 rad/s, in the measured path but not in the scorer model F, which uses only the 2 logged gains 0.6/2.4), plus 2.90 Hz bins at -10.1..-10.3 deg (section 4, ZOH/EKF lag growth). Whether the F5 term is still in 84a82071 firmware was not checked here (source not in this checkout path searched); the observed signature matches.

| cell | breach bins (Hz: dB / deg) | coh min | PM / dPM(model-meas) | class |
|---|---|---|---|---|
| x_amp1.0_s1 | 0.20: -1.50 / -16.5 | 0.974 | 46.25 / 7.7 | F5 (0.20 Hz, lag in the R2 range; mag 1.4987 dB, just under 1.5 on the breach flag) |
| x_amp1.0_s2 | 0.20: 0.45 / -13.7; 0.25: 0.75 / -10.2; 0.30: 0.45 / -10.1 | 0.965 | 45.69 / 8.2 | F5 (0.25 and 0.30 are 0.2 and 0.1 deg over the limit) |
| x_amp1.0_s3 | 0.25: 0.13 / -12.0; 0.30: -0.03 / -13.0 | 0.988 | 44.96 / 9.0 | F5 |
| x_amp2.0_s1 | 0.20: -0.45 / -10.3 | 0.998 | 47.94 / 8.1 | F5 (0.3 deg over) |
| y_amp1.0_s1 | 0.20: -0.48 / -16.2; 0.25: 0.40 / -11.5 | 0.977 | 46.37 / 7.7 | F5 |
| y_amp1.0_s2 | 0.20: 0.46 / -13.0; 0.25: -0.53 / -13.3; 0.35: -0.11 / -10.8 | 0.906 | 47.69 / 6.3 | F5 (0.35 Hz inside the 0.20-0.35 predicted range) |
| y_amp1.0_s3 | 0.20: -0.19 / -11.9; 0.25: -0.27 / -11.9; 2.55: -0.17 / -10.3; 2.90: -0.23 / -10.8 | 0.929 | 46.83 / 7.4 | 0.20, 0.25 F5; 2.90 Hz same bin as R2 section 4 (10.8 vs 10.1-10.3 deg); 2.55 Hz = A-79 bin (open row, not covered by EXPLAIN_R2_XCHECK.md) |
| z_amp1.0_s3 | 0.40: +1.84 / +9.2 | 0.923 | 61.46 / 0.4 | NEW: magnitude breach (phase 9.2 within limit); z, so F5 (xy only) is not involved |

No breach: z_amp1.0_s1, z_amp1.0_s2, z_amp2.0_s1 (3 of 11 cells). All 8 breached cells are valid=True in the scorer.
Consistency with the F5 explanation: dPM (model minus measured PM) is 6.3-9.0 deg on all xy cells, the same size as the R2 pre-what-if 7.2-8.7 deg; z cells 0.4-3.4 deg. With the F5 lag predicted at 4.6-5.0 deg at crossover, this is not re-derived here (what-if with the model times (1 + wz/s) not rerun).

## Conclusion
1. 15 of 17 breach bins (14 xy bins at 0.20-0.35 Hz in 7 cells, plus y_s3 2.90 Hz) match the F5 class of EXPLAIN_R2_XCHECK.md in frequency, sign (negative phase) and size; mag stays within 0.8 dB. Margins/verdicts are unchanged.
2. Not covered: y_amp1.0_s3 2.55 Hz (-10.3 deg, 0.3 deg over; A-79 bin, 1 of 7 xy cells here) and z_amp1.0_s3 0.40 Hz magnitude +1.84 dB (new; z-axis, coherence min 0.923, 3 z cells have no breach, z PM 61.46 and dPM 0.4).
3. x_amp1.0_s3 stays NOT PASSED on PM 44.96 < 45; its two breaches are F5-class and do not change that.

## Draft ANOMALIES row (not added to ANOMALIES.md)
| A-NN | R3F G2.ACCEL (freeze 84a82071) two per-bin xcheck breaches outside the F5 class of EXPLAIN_R2_XCHECK.md: y_amp1.0_s3 2.55 Hz (-0.17 dB / -10.3 deg, A-79 bin, 0.3 deg over) and z_amp1.0_s3 0.40 Hz (+1.84 dB / +9.2 deg, coh min 0.923; other 3 z cells clean, dPM 0.4). Bound: cells valid, margins unaffected (y PM 46.83, z PM 61.46). Cause not identified; noise at a low bin is plausible, unverified. Closing test: per-bin coherence from z.ulg re-score; reopen if either recurs on a re-fly. results/p12_refly/r3f/EXPLAIN_XCHECK_R3F.md |
