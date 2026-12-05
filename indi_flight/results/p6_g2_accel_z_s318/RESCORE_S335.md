# S335 re-score of the S318 G2.ACCEL z logs (D-AUTO-B-G2ACCELZ)

No flight; same four z.ulg logs, same scorer arguments as README.md (run locally, pyulog importable, mass 0.61, Tp 10). New outputs are
`score_<name>_s335.{json,md,log}`; the S318 `score_<name>.*` files are untouched.

## GATES text vs the decision
GATES G2 Estimator: "frequency points kept only where coherence >= 0.8, and >= 0.9 within one decade of each crossover. A run whose
crossover region lacks coherent points is invalid (re-fly), not a failure." The GATES estimator (`bench/margins_est.py::_finish`) reads
"within one decade" as |log10(f/fc)| <= 1. The decision names the window fc/sqrt10..fc*sqrt10 and a count of 2 lines per side.
Where they differ, GATES wins, so: lines are DROPPED inside |log10(f/fc)| <= 1 (the window the old code already used). GATES gives no
line count, so the decision's rule is kept for validity only: INVALID if fewer than 2 kept lines on each side of a crossover inside
fc/sqrt10..fc*sqrt10. Sensitivity: using the decision's narrower window for dropping too gives identical verdicts on all 4 logs.

## What changed (bench/g2_accel_cell.py)
- Old: any line (also < 0.8) with coherence < 0.9 within fc/10..fc*10 made the run INVALID.
- New: those lines are dropped from the kept set (a flag lists them, run stays valid); margins are recomputed on the kept lines; the
  crossovers move when lines drop, so this repeats until stable. INVALID only on < 2 kept lines per side in fc/sqrt10..fc*sqrt10.
- The -c/a vs F cross-check bins (<= 3 Hz) now use the kept lines only (linearity judged on kept lines). Nothing else changed:
  GM >= 6 dB, PM >= 45 deg, DM >= 2/rate, T_PEAK_MAX, xcheck tolerances, 0.8 floor, run validity all as before.
- New constants NEAR_DECADE, COUNT_HALF_DECADE, MIN_SIDE_LINES; new json fields coherence.n_dropped_near_crossover / dropped_hz / dropped_coherence.

## Self-test
`python3 indi_flight/bench/tests/test_g2_accel_cell.py`: 16/16 PASS (14 existing + 2 new, synthetic structure-B loop, known margins):
(a) test_low_coherence_line_in_decade_is_dropped: one line at 0.8 Hz (coherence 0.835) dropped, valid, PM 63.72 / GM 21.74 / DM 272.2 ms vs true 63.85 / 21.89 / 273.0.
(b) test_one_coherent_line_on_a_side_is_invalid: 6 of 7 lines below crossover degraded (coherence 0.8-0.9, dropped) -> 1 kept below, INVALID with the count flag.

## Break-check
Scorer reverted to HEAD (tests kept): 0/2 new tests pass. (a) fails on a KeyError for the new field; separately confirmed on the old scorer that the (a)
signal gives valid=False ("coherence < 0.9 within one decade of crossover 0.65 Hz: re-fly"). (b) fails because the old flag text is returned instead of the
count flag (old code also INVALID, so (b) pins the flag/rule, not the verdict). New scorer restored, 16/16 again.

## Per-log table (z)
| log | old valid | old kept | new valid | new kept / dropped | GM dB (plateau) | PM deg | DM ms | crossover Hz | xcheck mag dB / phase deg (old -> new) | remaining flag |
|---|---|---|---|---|---|---|---|---|---|---|
| seed1 (amp 1) | no | 24/25 | no | 23/25, dropped 0.30 Hz (coh 0.824) | 16.54 (16.17) | 60.49 | 244.5 | 0.69 | 2.02 / 32.6 -> 2.02 / 7.3 | xcheck magnitude 2.02 dB > 1.5 |
| seed2 (amp 1) | no | 23/25 | YES, PASS | 23/25, none dropped (2 lines < 0.8 not kept) | 16.47 (16.15) | 60.08 | 248.7 | 0.67 | 0.54 / 7.2 (same) | none |
| seed3 (amp 1) | no | 24/25 | no | 24/25, none dropped | 16.49 (16.15) | 58.98 | 243.5 | 0.67 | 3.23 / 7.1 (same) | xcheck magnitude 3.23 dB > 1.5 |
| seed1_amp2 (amp 2) | no | 24/25 | YES, PASS | 23/25, dropped 0.30 Hz | 16.52 (16.20) | 61.71 | 252.8 | 0.68 | 0.25 / 7.4 (same) | none (drop note only) |

Margins are numerically identical to the old ones to the printed precision (the dropped/excluded lines are far from the crossover bracket). T_peak 1.04 on all.
DM threshold 2/800 s = 2.5 ms; GM >= 6, PM >= 45 met by large margins in every log. Seed1's xcheck phase breach (32.6 deg) came from the dropped 0.30 Hz line and is gone; its magnitude breach (2.02 dB) is not.

## Row verdict per GATES (G2 acceleration-input, z only; xy not flown)
The coherence flag no longer blocks: 2 of 4 logs (seed2, seed1_amp2) are valid and meet GM/PM/DM (16.5 dB / 60-62 deg / 245-253 ms). The row is still NOT PASSED as written:
- seed1 and seed3 (amp 1) remain INVALID on the -c/a vs F cross-check magnitude (2.02 dB, 3.23 dB; tolerance 1.5 dB), which this decision does not touch.
- GATES amplitude linearity (x1 vs x2: |L| within 1 dB, arg within 5 deg over the decade around crossover, kept lines, 12 lines in 0.22-2.2 Hz) is not met:
  seed1 vs amp2 1.81 dB / 5.2 deg, seed2 vs amp2 0.75 dB / 5.4 deg, seed3 vs amp2 0.45 dB / 6.1 deg. (Cross-seed comparisons, not the same-disturbance pre-test.)
Whether the owner reads the two valid passing cells as enough for the row is the owner's call; the scorer does not make that call. xy is not flown, so the row is z only.
