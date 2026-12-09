# P8.2.e tuning results (D-OWNER-Q58 step 2)

## e2: xy acceleration-loop margins, sets A and B (S407, 2026-12-10)
Evidence: results/p82e2_accel_xy/ (README.md, run.json, score_*.md). Method and scorer as P6 G2.ACCEL xy
(g2_accel_cell.py, amp 1.0, Tp 10, nominal plant), binary sha c7a23bd9 (z fix + diagnostic diff), seeds 1-3, axes x, y.
Set A: att P 8, Kp 0.6, Kv 2.0. Set B: att P 10, Kp 0.6, Kv 2.4. Rate K 8.5, z gains unchanged.

| set | valid cells | PM deg (valid) | GM dB | DM ms | crossover Hz | model PM |
|---|---|---|---|---|---|---|
| frozen (6.5/1.2/2.4) | 4/7 (P6) | 30.5-33.9 | 7.7-8.2 | 215-230 | 0.41 | - |
| A | 5/6 | 48.5-49.9 | 10.2 | 410-445 | 0.30-0.34 | 52.5 |
| B | 3/6 | 48.9-51.5 | 8.9 | 330-375 | 0.38-0.41 | 54.3 |

- Invalid cells: A x s1 cross-check phase 13.2 deg (tol 10; margins 51.6); B x s1, x s2, y s3: one coherent line
  below a 0.38-0.40 Hz crossover with Tp 10 (line spacing 0.1 Hz). Structural for B at Tp 10: the step-5 gate
  re-score of the picked set uses Tp 20 cells (0.05 Hz spacing), as disturbance.py's x/y default. Invalid-cell
  margins (49.3-51.6) agree with the valid ones.
- Model over-predicts PM by 3-4 deg for both sets; the ordering B >= A holds.
- Pick: **set B** (D-TUNE-E2-SETB): same PM as A within scatter, ~20 % higher crossover, GM 8.9 dB > 6.
  Fallback: set A if B fails the +-20 % sensitivity (e4) or the training set (e3).
- Unverified: attitude-loop PM at att P 10 is model only (46.5 deg); P6.G2.ATT is scored by these accel cells
  (MODE_GATE_AMENDMENTS G2 row 2). Rate-loop PM at att P 10 not re-measured.

## e3: training set on set B (S409, 2026-12-10)
Evidence: results/p82e3_training/ (README.md, m_*.json). 6 flights on set B (10/0.6/2.4) vs the frozen P6 baseline logs.
- Lemniscate: B better on RMS, both seeds. h_rms 0.213/0.214 vs 0.226/0.223 m, z_rms 0.035/0.022 vs 0.059/0.033 m,
  tilt max 43.0-43.1 vs 43.9 deg. Exception: seed 2 h_max 0.378 vs 0.358 m (B worse by 0.02 m).
- Velocity step 2 m/s: B is WORSE than baseline on both seeds. Settle 0.93/0.97 s vs 0.49/0.50 s, overshoot 6.0/5.7 %
  vs 3.4/4.4 %, rise 0.43/0.45 vs 0.41/0.42 s, tilt max 28.5 vs 26.4 deg; z dips 9-12 cm down (base: 6-7 cm up).
- Hover (B only, no baseline exists): xy rms 0.040/0.043 m, z rms 0.066/0.027 m (about mean 0.015/0.013), tilt <= 0.6 deg.
- Feed-forward (seed 1 lemniscate): fb/ff accel RMS x 0.11, y 0.09 on B (base 0.15, 0.11); ff carries ~90 %.
- Verdict: set B does NOT beat the baseline on every training cell (vel-step settle/overshoot regress, lem seed 2 h_max
  +0.02 m). Decision for the owner/e4 held-out: accept the settle regression or fall back to set A. Hover untested vs base.
