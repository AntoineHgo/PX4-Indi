# r3f R2 G2.ACCEL re-fly scores (xy and z), binary 688d81b6

Source: build/r3f_688d/g2g4/indi_g2accel_*/ (z.ulg, disturbance.csv, run.json). Raw scorer outputs: build/r3f_688d/score/r2/ (accel_<run>.json, .md, .stdout; rc.txt). Scorers unedited, /usr/bin/python3 with PYTHONPATH=/tmp/f1_pydeps. Driver: indi_flight/results/p12_refly/r3f/score_scripts/run_r2r4.sh; table built by gen.py (same dir). Last column = S493 (95a59131) PM / GM / DM of the same cell (indi_flight/results/p12_refly/g2g4/SCORES_R2_G2ACCEL.md), not p98.
Binary sha in run.json (11/11 accel runs): 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74. Flight status 47/47 rc 0.
Limits as S493: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required. The R2 driver has one key (no key-2 variant).

Result: xy 6/7 PASS, z 4/4 PASS. One FAIL: x_amp1.0_s3, PM 44.96 deg < 45 (valid True, GM 8.08, DM 319.1 ms; scorer rc 1 = FAIL verdict, not a crash). Worst xy GM 7.30 dB (y_amp1.0_s3), worst xy DM 319.1 ms (x_amp1.0_s3). Worst z PM 58.46 (z_amp1.0_s1), GM 16.05 (z_amp1.0_s2).
The xcheck breach column is copied from the scorer. Eight of 11 cells carry per-bin breaches, and the scorer text asks for an ANOMALIES note before such a cell counts. No ANOMALIES note was written here; this is unverified.

## G2.ACCEL

| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | xcheck breach | S493 PM / GM / DM |
|---|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 46.25 | 8.08 (8.08/8.35) | 327.4 | 1.50 / 16.5 | PASS | xcheck breach 1 bin(s) | 45.45 / 7.41 / 325.6 |
| x_amp1.0_s2 | True | 45.69 | 8.09 (8.09/8.34) | 333.5 | 0.75 / 13.7 | PASS | xcheck breach 3 bin(s) | 45.63 / 8.08 / 329.8 |
| x_amp1.0_s3 | True | 44.96 | 8.08 (8.08/8.36) | 319.1 | 0.24 / 13.0 | FAIL | xcheck breach 2 bin(s); 1 line(s) with coherence < 0.9 within one decade of a crossover dropped (0.20 Hz); margins on the kept lines; per-bin breach: must be explained in ANOMALIES.md before the cell counts: 2 bin(s) beyond 1.5 dB / 10.0 deg (0 | 46.65 / 8.08 / 325.4 |
| x_amp2.0_s1 | True | 47.94 | 7.99 (8.46/7.99) | 363.1 | 0.45 / 10.3 | PASS | xcheck breach 1 bin(s) | 48.35 / 7.98 / 375.1 |
| y_amp1.0_s1 | True | 46.37 | 8.10 (8.10/8.38) | 327.5 | 0.48 / 16.2 | PASS | xcheck breach 2 bin(s) | 46.00 / 7.47 / 330.4 |
| y_amp1.0_s2 | True | 47.69 | 7.45 (8.09/7.45) | 331.4 | 0.53 / 13.3 | PASS | xcheck breach 3 bin(s) | 45.01 / 7.42 / 312.8 |
| y_amp1.0_s3 | True | 46.83 | 7.30 (7.89/7.30) | 336.8 | 0.32 / 11.9 | PASS | xcheck breach 4 bin(s) | 46.57 / 7.45 / 335.6 |
| z_amp1.0_s1 | True | 58.46 | 16.23 (16.61/16.23) | 238.5 | 0.45 / 7.1 | PASS | none | 60.23 / 16.09 / 247.3 |
| z_amp1.0_s2 | True | 61.44 | 16.05 (16.29/16.05) | 248.1 | 0.74 / 6.6 | PASS | none | 61.46 / 16.07 / 254.3 |
| z_amp1.0_s3 | True | 61.46 | 16.06 (16.31/16.06) | 255.2 | 1.84 / 9.2 | PASS | xcheck breach 1 bin(s) | 60.98 / 16.09 / 255.5 |
| z_amp2.0_s1 | True | 62.37 | 16.12 (16.32/16.12) | 258.7 | 0.18 / 6.6 | PASS | none | 61.29 / 16.11 / 250.2 |
