# SCORES_ACCEL: P6.REFLY2.ACCEL re-fly of G2.ACCEL xy (7 cells) and z (4 cells)

Scorer: `indi_flight/bench/g2_accel_cell.py` (sha256 prefix bd841aa887e6, unedited, keyed b4e8fe22d1; same scorer as S341 xy and S335 z). Score
inputs `build/p6_refly2/work/<cell>/{z.ulg,disturbance.csv}`, all 11 flights rc=0 ok=yes. Outputs: `accel_scores/<cell>.{json,md,log}`.
Keys: S341 and S335 used ONE scorer (g2_accel_cell.py; its key 2 is a code review, G2ACCEL_COHERENCE_KEY2.md). No second independent accel scorer exists
in bench/ (g2_rate_key2_cli.py and g2_step_rp_accel_key2.py cover other rows), so this is a single-scorer result, same as S341. Not a new key.
Limits (GATES G2): GM >= 6 dB (min of classic/plateau), PM >= 45 deg, DM >= 2 control periods (2.5 ms at 800 Hz), cross-check -c/a vs F within 1.5 dB / 10 deg.
Cell PASS needs valid + all limits. INVALID = re-fly per GATES, not a failure; kept here with the reason.

## xy cells (frozen K 8.5, binary 0986b4b7 for this re-fly vs 356c9d3a in S341)
| cell | valid | GM / plateau dB | PM deg | DM ms | fc Hz | xcheck dB / deg | GM | PM | DM | reason / flag | S341 same cell (valid, GM, PM, DM) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| x amp1.0 s1 | NO | 7.73 / 7.35 | 32.84 | 229.8 | 0.40 | 0.52 / 7.5 | ok | FAIL | ok | INVALID: < 2 coherent lines below fc (1 below, 8 above) | valid, 7.74, 33.89, 230.3 |
| x amp1.0 s2 | NO | 7.54 / 7.17 | 31.67 | 218.0 | 0.40 | 0.36 / 10.7 | ok | FAIL | ok | INVALID: cross-check phase 10.7 deg > 10 | valid, 7.75, 31.78, 217.7 |
| x amp1.0 s3 | yes | 7.74 / 7.38 | 30.89 | 210.5 | 0.41 | 0.20 / 7.4 | ok | FAIL | ok | none | invalid (1 below), 7.76, 32.15, 224.5 |
| x amp2.0 s1 | yes | 8.12 / 7.94 | 31.03 | 215.7 | 0.40 | 0.21 / 7.2 | ok | FAIL | ok | none | valid, 8.15, 30.49, 215.5 |
| y amp1.0 s1 | yes | 7.74 / 7.31 | 30.51 | 208.6 | 0.41 | 0.33 / 7.7 | ok | FAIL | ok | none | invalid (1 below), 7.76, 33.97, 237.5 |
| y amp1.0 s2 | yes | 7.77 / 7.37 | 31.87 | 213.3 | 0.42 | 0.24 / 7.5 | ok | FAIL | ok | 1 line (0.20 Hz) dropped, coh < 0.9 | invalid (1 below), 7.73, 33.35, 234.3 |
| y amp1.0 s3 | NO | 7.76 / 7.32 | 32.44 | 226.9 | 0.40 | 1.35 / 10.1 | ok | FAIL | ok | INVALID: cross-check phase 10.1 deg > 10 | valid, 7.81, 33.57, 230.0 |

Valid cells: 4/7 (x s3, x amp2 s1, y s1, y s2). The 3 invalid cells (x s1, x s2, y s3) are invalid on coherent-line count or on the cross-check phase edge (10.1 and 10.7 vs 10),
margins on them are the same as on valid cells. Which cells are valid changed run to run; PM is 30.5-32.8 deg on all 7 (S341: 30.5-34.0).

## z cells (re-flown in REFLY2; S335 values beside)
| cell | valid | GM / plateau dB | PM deg | DM ms | fc Hz | xcheck dB / deg | verdict | reason / flag | S335 rescore (valid, GM, PM, DM) |
|---|---|---|---|---|---|---|---|---|---|
| z amp1.0 s1 | yes | 16.44 / 16.16 | 60.47 | 244.6 | 0.69 | 0.60 / 7.1 | PASS | 1 line (0.30 Hz) dropped | no (xcheck 2.02 dB), 16.54, 60.49, 244.5 |
| z amp1.0 s2 | NO | 16.53 / 16.17 | 60.77 | 247.3 | 0.68 | 0.63 / 10.3 | INVALID | cross-check phase 10.3 deg > 10; 2 lines dropped | YES PASS, 16.47, 60.08, 248.7 |
| z amp1.0 s3 | yes | 16.45 / 16.11 | 61.31 | 253.5 | 0.67 | 0.52 / 9.5 | PASS | none | no (xcheck 3.23 dB), 16.49, 58.98, 243.5 |
| z amp2.0 s1 | yes | 16.51 / 16.22 | 62.92 | 260.5 | 0.67 | 0.25 / 6.5 | PASS | 1 line (0.20 Hz) dropped | YES PASS, 16.52, 61.71, 252.8 |
Valid z cells 3/4, all PASS (PM 60.5-62.9). 1 INVALID (cross-check phase 0.3 deg over the limit), margins as on the others.

## Row verdicts
- G2.ACCEL xy: FAIL (NOT PASSED). 4/4 valid cells FAIL on PM (30.5-32.8 deg < 45; worst 30.51 y s1, 30.89 x s3); GM >= 7.54 dB (worst 7.17 plateau) and DM >= 208 ms pass. S341: PM 30.5-33.9 on 4 valid cells, same.
- G2.ACCEL z: 3/4 valid PASS, 1 INVALID (x-check phase 10.3 deg). Not a failure per GATES, but the row needs all cells valid: NOT PASSED as written, 3 valid cells pass. Worst margins PM 60.5, GM 16.1 plateau. S335: 2 valid PASS, 2 invalid.
- G2.ACCEL (z, xy together): NOT PASSED (xy PM).
- G2.ATT (scored by accel-input cells, xy): FAIL, same PM reason as xy (30.5-32.8 deg).
Not verified: no second independent scorer/key run (none exists); binary 0986b4b7 differs from the S341/S335 binary 356c9d3a (caveat in FOLLOWUP_S380.md); invalid flags sit at the edge of the 10 deg cross-check tolerance.
Not edited: PLAN.tsv, GATES.md, STATE.md. Nothing committed.
