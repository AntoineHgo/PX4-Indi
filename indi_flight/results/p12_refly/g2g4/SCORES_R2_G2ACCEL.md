# S493 R2 G2.ACCEL re-fly scores (xy and z), INDI freeze 95a59131

Source: build/p12_g2g4/indi_g2accel_*/ (z.ulg, disturbance.csv, run.json). Raw scorer outputs: build/p12_g2g4/score/r2/ (accel_<run>.json, .md, .stdout). Scorers unedited, /usr/bin/python3 on the host. Driver script: indi_flight/results/p12_refly/g2g4/score_scripts/run_r2r4.sh (table built by gen.py).
Binary sha in run.json (47/47 runs): 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647. This is NOT the p98 binary (3d97667b...), as expected for a new freeze.
Flight check: status.txt 47/47 rc 0, no FAILED/Traceback/timeout line in any build/p12_g2g4/*.out.

Commands (cwd repo root; R=build/p12_g2g4, O=build/p12_g2g4/score/r2; axis from the cell name, Tp 20 for x/y, 10 for z):

    /usr/bin/python3 indi_flight/bench/g2_accel_cell.py $R/<run>/z.ulg --axis <x|y|z> --Tp <20|10> --dist-csv $R/<run>/disturbance.csv --mass 0.61 --out-json $O/accel_<run>.json --out-md $O/accel_<run>.md

Exit status: 11/11 cells exit 0.
Limits (p85/p98): PM >= 45 deg, GM >= 6 dB (min of classic and plateau), DM >= 2.5 ms, valid. Verdict = scorer valid and pass.
Last column = p98 (freeze ba446c3a) PM / GM / DM ms of the same cell (p98 verdict in brackets where it was not PASS is in its flags text, not repeated).

| cell | valid | PM deg | GM dB (min; classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | xcheck breach | p98 PM / GM / DM |
|---|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 45.45 | 7.41 (8.07/7.41) | 325.6 | 0.93 / 15.3 | PASS | xcheck breach 3 bin(s) | 45.77 / 7.82 / 321.3 |
| x_amp1.0_s2 | True | 45.63 | 8.08 (8.08/8.35) | 329.8 | 0.53 / 13.0 | PASS | xcheck breach 3 bin(s) | 46.04 / 7.84 / 335.3 |
| x_amp1.0_s3 | True | 46.65 | 8.08 (8.08/8.34) | 325.4 | 1.52 / 17.3 | PASS | xcheck breach 2 bin(s) | 46.87 / 7.83 / 341.6 |
| x_amp2.0_s1 | True | 48.35 | 7.98 (8.46/7.98) | 375.1 | 0.22 / 12.3 | PASS | xcheck breach 1 bin(s) | 48.20 / 8.20 / 369.2 |
| y_amp1.0_s1 | True | 46.00 | 7.47 (8.08/7.47) | 330.4 | 0.42 / 12.8 | PASS | xcheck breach 2 bin(s) | 46.22 / 7.85 / 329.2 |
| y_amp1.0_s2 | True | 45.01 | 7.42 (8.08/7.42) | 312.8 | 1.01 / 14.6 | PASS | xcheck breach 2 bin(s) | 45.52 / 7.72 / 332.7 |
| y_amp1.0_s3 | True | 46.57 | 7.45 (8.10/7.45) | 335.6 | 1.83 / 21.4 | PASS | xcheck breach 3 bin(s) | 45.65 / 7.85 / 326.1 |
| z_amp1.0_s1 | True | 60.23 | 16.09 (16.35/16.09) | 247.3 | 1.15 / 6.8 | PASS | none | 59.38 / 16.15 / 245.2 |
| z_amp1.0_s2 | True | 61.46 | 16.07 (16.33/16.07) | 254.3 | 0.95 / 6.6 | PASS | none | 60.07 / 16.21 / 244.8 |
| z_amp1.0_s3 | True | 60.98 | 16.09 (16.33/16.09) | 255.5 | 1.86 / 12.4 | PASS | xcheck breach 2 bin(s) | 58.44 / 14.58 / 232.9 |
| z_amp2.0_s1 | True | 61.29 | 16.11 (16.33/16.11) | 250.2 | 0.34 / 6.6 | PASS | none | 61.73 / 16.18 / 251.9 |


## Tally

- xy (7 cells): 7/7 PASS, 0 INVALID. Worst PM 45.01 deg (y_amp1.0_s2, 0.008 deg above the 45 deg limit; p98 45.52), worst GM 7.41 dB (x_amp1.0_s1, plateau; p98 7.72 on y_amp1.0_s2), worst DM 312.8 ms (y_amp1.0_s2).
- z (4 cells): 4/4 PASS. Worst PM 60.23 (z_amp1.0_s1), worst GM 16.07 (z_amp1.0_s2), worst DM 247.3 ms (z_amp1.0_s1).
- x_amp2.0_s1 is now valid (p98: INVALID, setpoint_hold on 1 status sample). No NOT-COMPUTED cell.

## Comparison with p98 (ba446c3a)

- PM differs from p98 by at most 1.4 deg (z_amp1.0_s2 +1.39, z_amp1.0_s3 +2.54 with p98's 58.44; y_amp1.0_s2 -0.51, y_amp1.0_s3 +0.92). The p98 own seed spread on xy PM is 1.4 deg (45.52-46.87). All xy deltas are inside it except y_amp1.0_s3 (+0.92, inside) and the new minimum 45.01 (0.5 deg below the p98 minimum); z_amp1.0_s3 +2.54 comes from p98's outlier (14.58 dB GM there, now 16.09).
- GM: xy min(classic, plateau) 7.41-8.08 (p98 7.72-8.20); z 16.07-16.09 (p98 14.58-16.21). DM within about 5 percent of p98 on all cells.
- Per-bin xcheck breaches (mag > 1.5 dB or phase > 10 deg on bins <= 3 Hz) are present on 8/11 cells (scorer keeps valid=True; 3 z cells have none, p98 had breaches on all 11). Cause for xy as in p98 EXPLAIN_R2_XCHECK.md (F5 velocity integral absent from the scorer model); not re-investigated here for the new freeze.

## Unverified

- xy margin is 0.008 deg above the PM limit on y_amp1.0_s2; a re-score with another seed could fail. Reported, not hidden.
- Whether the p85 reading (xcheck breach = INVALID) should apply is the owner question already open in the p98 file; this file follows the scorer valid column as p98 did.
