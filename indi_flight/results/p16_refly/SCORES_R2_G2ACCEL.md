# p16 R2 G2.ACCEL re-fly scores (xy and z), freeze 4d47c8d3

Source: build/p16_refly/g2g4/indi_g2accel_*/. Raw scorer outputs: build/p16_refly/score/r2/ (rc.txt: all 11 rc 0). Binary sha256 prefix in run.json: cdb0d9c4 on all 55 G2/G4 and STEP_RP cells (firmware 4d47c8d3b3). Scorers unedited, /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps (rebuilt with pip --target), host, no docker. Criteria: GATES.md S521 (limits of the 84a82071 re-fly). Drivers: score_scripts/ (run_r2r4.sh, run_g4.sh, gen.py). "v4" = r3f value of the same cell (freeze 84a82071, binary 688d81b6).
Limits: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required. The R2 driver has one key (no key-2 variant).

Result: xy 7/7 PASS (v4 6/7), z 4/4 PASS (v4 4/4). No FAIL or INVALID. Worst xy PM 45.31 deg (y_amp1.0_s3), GM 8.04 dB (x_amp2.0_s1), DM 311.4 ms (y_amp1.0_s3). Worst z PM 60.31 (z_amp1.0_s3), GM 14.42 (z_amp2.0_s1), DM 242.1 ms (z_amp1.0_s1).
The xcheck breach column is copied from the scorer: 8 of 11 cells carry per-bin breaches, and the scorer text asks for an ANOMALIES note before such a cell counts. No ANOMALIES note was written here; this is unverified.

## G2.ACCEL

| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | xcheck breach | v4 PM / GM / DM |
|---|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 45.60 | 8.18 (8.18/8.41) | 325.2 | 0.73 / 11.5 | PASS | xcheck breach 2 bin(s) | 46.25 / 8.08 / 327.4 |
| x_amp1.0_s2 | True | 45.38 | 8.16 (8.16/8.41) | 321.8 | 0.38 / 11.3 | PASS | xcheck breach 1 bin(s) | 45.69 / 8.09 / 333.5 |
| x_amp1.0_s3 | True | 45.56 | 8.16 (8.16/8.42) | 321.5 | 0.95 / 13.4 | PASS | xcheck breach 3 bin(s) | 44.96 / 8.08 / 319.1 |
| x_amp2.0_s1 | True | 47.34 | 8.04 (8.54/8.04) | 360.2 | 0.27 / 13.0 | PASS | xcheck breach 2 bin(s) | 47.94 / 7.99 / 363.1 |
| y_amp1.0_s1 | True | 47.30 | 8.17 (8.17/8.43) | 341.1 | 0.67 / 12.8 | PASS | xcheck breach 2 bin(s) | 46.37 / 8.10 / 327.5 |
| y_amp1.0_s2 | True | 46.61 | 8.19 (8.19/8.44) | 334.1 | 0.32 / 16.4 | PASS | xcheck breach 1 bin(s) | 47.69 / 7.45 / 331.4 |
| y_amp1.0_s3 | True | 45.31 | 8.17 (8.17/8.43) | 311.4 | 1.18 / 16.3 | PASS | xcheck breach 2 bin(s) | 46.83 / 7.30 / 336.8 |
| z_amp1.0_s1 | True | 60.34 | 15.94 (16.15/15.94) | 242.1 | 0.58 / 6.5 | PASS | none | 58.46 / 16.23 / 238.5 |
| z_amp1.0_s2 | True | 61.34 | 15.95 (16.17/15.95) | 255.1 | 1.65 / 20.0 | PASS | xcheck breach 1 bin(s) | 61.44 / 16.05 / 248.1 |
| z_amp1.0_s3 | True | 60.31 | 15.94 (16.14/15.94) | 248.8 | 0.82 / 6.9 | PASS | none | 61.46 / 16.06 / 255.2 |
| z_amp2.0_s1 | True | 61.89 | 14.42 (16.05/14.42) | 256.9 | 1.12 / 8.3 | PASS | none | 62.37 / 16.12 / 258.7 |
