# p17 R2 G2.ACCEL re-fly scores (xy and z), firmware ac424d5c20

Source: build/p17_refly/g2g4/indi_g2accel_*/. Raw scorer outputs: build/p17_refly/score/r2/ (rc.txt: 10 rc 0, y_amp1.0_s2 rc 1). Firmware pr/indi-control ac424d5c20; binary sha256 prefix 47b8d27a in all run.json of g2g4 (47), g5 (33), r6 (39); the commit string is recorded only in the three g57 run.json. /usr/bin/python3, PYTHONPATH=/tmp/f1_pydeps, host, no docker. Scorers unedited. Criteria: GATES.md S527. "v5" = same cell in ../p16_refly (binary cdb0d9c4).
Limits: PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms, valid required. One key (no key-2 variant).

Result: xy 6/7 PASS, z 4/4 PASS (v5 7/7, 4/4). No FAIL. 1 INVALID:
- y_amp1.0_s2 INVALID: "gap 70.0 ms > 3 periods in c" (also per-bin breach, 2 bins at 0.20 and 0.30 Hz, worst 0.75 dB / 21.4 deg vs 1.5 dB / 10.0 deg). Its margins as printed: PM 45.75, GM 8.17, DM 322.0 ms; not counted.
Worst xy PM 45.16 deg (x_amp1.0_s3, limit 45), GM 7.41 dB (x_amp1.0_s1, 6), DM 320.4 ms (x_amp1.0_s1, 2.5). Worst z PM 59.39 (z_amp1.0_s1), GM 14.36 (z_amp1.0_s3), DM 240.6 ms (z_amp1.0_s3).
Against v5: xy PM 45.16 vs 45.31, GM 7.41 vs 8.04, DM 320.4 vs 311.4; z PM 59.39 vs 60.31, GM 14.36 vs 14.42, DM 240.6 vs 242.1.
7 of 11 cells (all xy) carry per-bin xcheck breaches; the scorer asks for an ANOMALIES note before such a cell counts. No note was written; unverified.

## G2.ACCEL

| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | xcheck breach | v5 PM / GM / DM |
|---|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 45.52 | 7.41 (8.03/7.41) | 320.4 | 0.89 / 15.0 | PASS | xcheck breach 3 bin(s) | 45.60 / 8.18 / 325.2 |
| x_amp1.0_s2 | True | 47.60 | 8.18 (8.18/8.42) | 344.8 | 0.86 / 14.3 | PASS | xcheck breach 1 bin(s) | 45.38 / 8.16 / 321.8 |
| x_amp1.0_s3 | True | 45.16 | 8.15 (8.15/8.40) | 322.9 | 0.40 / 13.9 | PASS | xcheck breach 3 bin(s) | 45.56 / 8.16 / 321.5 |
| x_amp2.0_s1 | True | 46.92 | 8.05 (8.54/8.05) | 359.6 | 0.46 / 13.0 | PASS | xcheck breach 2 bin(s) | 47.34 / 8.04 / 360.2 |
| y_amp1.0_s1 | True | 46.10 | 8.18 (8.18/8.43) | 322.4 | 0.45 / 11.7 | PASS | xcheck breach 4 bin(s) | 47.30 / 8.17 / 341.1 |
| y_amp1.0_s2 | False | 45.75 | 8.17 (8.17/8.41) | 322.0 | 0.75 / 21.4 | INVALID | xcheck breach 2 bin(s); gap 70.0 ms > 3 periods in c; per-bin breach: must be explained in ANOMALIES.md before the cell counts: 2 bin(s) beyond 1.5 dB / 10.0 deg (0 | 46.61 / 8.19 / 334.1 |
| y_amp1.0_s3 | True | 47.01 | 8.18 (8.18/8.43) | 336.2 | 1.19 / 15.4 | PASS | xcheck breach 1 bin(s) | 45.31 / 8.17 / 311.4 |
| z_amp1.0_s1 | True | 59.39 | 15.97 (16.19/15.97) | 243.7 | 0.53 / 6.6 | PASS | none | 60.34 / 15.94 / 242.1 |
| z_amp1.0_s2 | True | 63.37 | 15.97 (16.18/15.97) | 256.1 | 0.13 / 6.7 | PASS | none | 61.34 / 15.95 / 255.1 |
| z_amp1.0_s3 | True | 59.64 | 14.36 (15.88/14.36) | 240.6 | 0.82 / 7.7 | PASS | none | 60.31 / 15.94 / 248.8 |
| z_amp2.0_s1 | True | 61.70 | 14.38 (15.80/14.38) | 256.1 | 0.81 / 8.5 | PASS | none | 61.89 / 14.42 / 256.9 |

## Re-fly of y_amp1.0_s2

One re-fly (build/p17_refly/g2g4_refly/, score build/p17_refly/score/r2_refly/, binary 47b8d27a, same scorer). Reason: the first flight's gap was a logger dropout (INVALID_YACC_S2.md). The invalid flight stays listed above.

| cell | valid | PM deg (>= 45) | GM dB (min; classic/plateau, >= 6) | DM ms (>= 2.5) | xcheck mag dB / phase deg | verdict |
|---|---|---|---|---|---|---|
| y_amp1.0_s2 re-fly | True | 46.27 | 8.18 (8.18/8.42) | 334.1 | 0.86 / 15.5 | PASS |

No dropout records; max c gap 11.25 ms. Per-bin breach on 2 bins, both F5 class (0.20 Hz 0.86 dB / -15.5 deg; 0.30 Hz -0.55 dB / -10.2 deg). With the re-fly counted: xy 7/7, z 4/4 PASS. The per-bin ANOMALIES note the scorer asks for is still not written (EXPLAIN_XCHECK.md).
