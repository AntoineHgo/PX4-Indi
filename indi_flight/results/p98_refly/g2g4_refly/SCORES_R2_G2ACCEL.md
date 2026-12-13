# R2 G2.ACCEL re-fly scores (xy and z), new INDI freeze

Binary sha: 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (run.json p85 check: 11/11 match)

Source: build/p98_g2g4/indi_g2accel_*/ (z.ulg, disturbance.csv, run.json). Outputs: r2/accel_<run>.json and .md.

Commands (one per cell; axis from name, Tp 20 for x/y, 10 for z):

    /usr/bin/python3 indi_flight/bench/g2_accel_cell.py $R/<run>/z.ulg --axis <x|y|z> --Tp <20|10> --dist-csv $R/<run>/disturbance.csv --mass 0.61 --out-json $O/accel_<run>.json --out-md $O/accel_<run>.md

Exit status: 10 cells exit 0. indi_g2accel_x_amp2.0_s1 exits 1 with full output (scorer marks the cell invalid; no crash).

Limits (from p85 SCORES.md): PM >= 45 deg, GM >= 6 dB (min classic/plateau), DM >= 2.5 ms, valid; invalid -> INVALID.

| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | flags | p85 PM/GM/DM |
|---|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 45.77 | 7.82 (8.58/7.82) | 321.3 | 0.32 / 17.1 | PASS | per-bin xcheck breach 1 bin (0.25 Hz); 1 line coh < 0.9 dropped (0.20 Hz) | 52.13 / 8.77 / 374.3 |
| x_amp1.0_s2 | True | 46.04 | 7.84 (8.62/7.84) | 335.3 | 0.35 / 14.9 | PASS | per-bin xcheck breach 2 bins (0.20, 0.25 Hz) | 51.20 / 8.76 / 367.2 |
| x_amp1.0_s3 | True | 46.87 | 7.83 (8.61/7.83) | 341.6 | 1.20 / 11.3 | PASS | per-bin xcheck breach 4 bins (0.20-0.35 Hz) | 49.57 / 8.64 / 349.7 |
| x_amp2.0_s1 | False | 48.20 | 8.20 (8.78/8.20) | 369.2 | 0.20 / 13.8 | INVALID | run validity: setpoint_hold true on 1/9924 status samples in window; per-bin xcheck breach 3 bins (0.20, 0.25, 2.90 Hz) | 52.86 / 8.97 / 400.3 |
| y_amp1.0_s1 | True | 46.22 | 7.85 (8.62/7.85) | 329.2 | 0.50 / 10.1 | PASS | per-bin xcheck breach 1 bin (0.30 Hz); 1 line coh < 0.9 dropped (0.20 Hz) | 50.72 / 8.74 / 356.5 |
| y_amp1.0_s2 | True | 45.52 | 7.72 (8.46/7.72) | 332.7 | 1.09 / 10.9 | PASS | per-bin xcheck breach 5 bins (0.20-0.35 Hz, 2.90 Hz) | 50.56 / 8.77 / 353.0 |
| y_amp1.0_s3 | True | 45.65 | 7.85 (8.63/7.85) | 326.1 | 0.60 / 13.2 | PASS | per-bin xcheck breach 2 bins (0.20, 0.25 Hz) | 49.95 / 8.78 / 351.5 |
| z_amp1.0_s1 | True | 59.38 | 16.15 (16.37/16.15) | 245.2 | 0.63 / 10.9 | PASS | per-bin xcheck breach 1 bin (0.40 Hz); 1 line coh < 0.9 dropped (0.20 Hz) | 60.78 / 16.16 / 247.8 |
| z_amp1.0_s2 | True | 60.07 | 16.21 (16.46/16.21) | 244.8 | 1.24 / 11.8 | PASS | per-bin xcheck breach 1 bin (0.40 Hz) | 60.75 / 16.17 / 238.5 (INVALID, xcheck 2.34 dB) |
| z_amp1.0_s3 | True | 58.44 | 14.58 (16.17/14.58) | 232.9 | 0.68 / 13.9 | PASS | per-bin xcheck breach 1 bin (0.40 Hz); 1 line coh < 0.9 dropped (0.30 Hz) | 59.51 / 16.19 / 241.8 |
| z_amp2.0_s1 | True | 61.73 | 16.18 (16.50/16.18) | 251.9 | 0.98 / 10.3 | PASS | per-bin xcheck breach 1 bin (0.30 Hz) | 61.55 / 16.21 / 254.0 |

## Tally

- xy (7 cells): 6 PASS, 1 INVALID (x_amp2.0_s1: run validity, setpoint_hold on 1 status sample). Worst PM 45.52 (y_amp1.0_s2), worst GM 7.72 (y_amp1.0_s2), worst DM 321.3 ms (x_amp1.0_s1). The 6 PASS cells have PM 45.52 to 46.87, which is near the 45 deg limit.
- z (4 cells): 4/4 PASS. Worst PM 58.44 (z_amp1.0_s3), worst GM 14.58 (z_amp1.0_s3), worst DM 232.9 ms (z_amp1.0_s3).

## Caveat for owner decision

Every one of the 11 cells carries per-bin xcheck breaches (mag or phase beyond 1.5 dB / 10 deg on bins <= 3 Hz). The scorer keeps valid=True and states these "must be explained in ANOMALIES.md before the cell counts". The p85 rule in SCORES.md says a breach makes the cell INVALID. The PASS verdicts above follow the scorer's valid column; under the stricter p85 reading all 11 would be INVALID until ANOMALIES.md explains them. Not resolved here.

## Verdict reading (S471, orchestrator)
- Per-bin cross-check breaches explained from the data (Q61 rule), EXPLAIN_R2_XCHECK.md: xy = F5 velocity integral
  (MC_INDI_XY_VI_Z 0.2 rad/s) in the measured path, absent from the scorer model F; predicted lag 4.6-5.0 deg at
  crossover vs mean PM drop 4.7 deg; what-if model with F5 leaves 2 of 18 bins (2.90 Hz, 0.1-0.3 deg over). z = noise
  class (coherence 0.91-0.99, alternating signs); larger cross-cell scatter at 0.3-0.4 Hz than p85 unexplained, flagged.
  Scorer unchanged (its model lacks F5: stated limit, not edited).
- xy: 6/6 valid cells PASS, PM 45.52-46.87 deg (0.5 deg above the 45 deg limit on y_amp1.0_s2: report it).
  x_amp2.0_s1 INVALID (A-78, one-cycle setpoint_hold, pre-existing race): re-fly that cell after the batch DONE.
- z: 4/4 PASS.
- Row R2 closes after the x_amp2.0_s1 re-fly.
