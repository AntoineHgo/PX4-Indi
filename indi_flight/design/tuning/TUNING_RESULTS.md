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

## e4: held-out set and +-20 % sensitivity on set B (S410-S412, 2026-12-10)
Evidence: results/p82e4_heldout/README.md (m_*.json), design/tuning/SENS_MARGINS.md (bench/gain_margin_points.py, self-test PASS).
- Held-out, seed 3 (H1 lemniscate, H2 circle + z, H3 lemniscate in 3 m/s wind), B vs frozen gains: h_rms ratio 0.91-1.01,
  h_max 0.82-1.06; z_rms 0.78 / 1.69 / 0.43. No horizontal overfitting. The H2 z regression (0.070 vs 0.042 m) is inside
  the run-to-run spread measured on H1 (three B flights: z_rms 0.020-0.048 m, factor 2.4); horizontal spread 0.184-0.193 m.
- Flown sensitivity (H1, one gain at a time +-20 %): h_rms ratio 0.88-1.13, monotonic in XY_VP, flat in XY_P and att P:
  no cliff. z_rms 0.020-0.085 m: only att P 8 (0.085) is outside the repeat spread.
- Model margins at +-20 % (bias of the model: measured xy PM is 3-4 deg below it, e2):
  xy accel loop holds PM >= 45 and GM >= 6 dB at every +-20 % point of B (worst 51.4 / 6.7 dB at Kv 2.88, 47.4 after -4).
  The attitude loop (att P alone; not a measured break point, P6.G2.ATT is scored by the accel cells) is 46.5 deg at
  B (44.0 / 42.5 after -2.5 / -4) and 42.1 at att P 12. Lower att P raises the attitude PM and lowers the xy PM:
  no att P keeps both loops >= 45 at +-20 % (C, att P 8: 2 of 7 points fail; att P 9: 1 of 3 tested fails).
- Verdict against the D-OWNER-Q58 step 2c rule: horizontal scores degrade smoothly (pass); "hold margins at +-20 %" is
  NOT met by B nor by any tested set (attitude loop at high att P vs xy loop at low att P); training vstep settle
  regresses (e3). Flights used in step 2: about 32 (e1 1, e2 12, e3 6, e4a 5, e4b 8), the ~30 budget. Owner question Q59.

## e5: vel-step stall diagnosis and overshoot-window fix (S421, 2026-12-10, no flight, Q59 A item 1)
Evidence: results/p82f1_vstep_diag/README.md (vstep_diag.py with --selftest, figures, rescore/m_*.json).
- Stall cause (B, 2 seeds, truth): no limit is active (saturated 0, thrust_unachieved 0, motors 0.12-0.155, tilt max 28.5 of 45 deg).
  The commanded accel in the plateau is the pure velocity P law 2.4 (2 - vx) = 0.47 m/s2 (residual 0.035), and the delivered accel is
  0.03-0.04 (7 % of it): the attitude setpoint 7.8 deg is right (8.0 deg needed against drag k = 0.49 1/s) but the achieved tilt is
  6.5 deg, 1.4-1.5 deg (0.25 m/s2) short, an undershoot after the 22 deg fall in 0.5 s. The z dip starts before the plateau (vz min at
  0.55 s vs plateau 0.72 s) and is not a thrust limit: a bystander. Frozen (att P 6.5) has no plateau because its slower tilt over-delivers
  accel (2.1 vs a_c 0.6 at 0.7 s); set F (att P 9) shows the same shape, milder (plateau 1.87, shortfall 1.1-1.3 deg); set A (att P 8,
  XY_VP 2.0, same build as B) has none. XY_P is not in the vel-step path (position setpoint NaN). Unverified: build confound (frozen
  56a25bc633, A/B f360337378, F 46dc60edf1), attitude-loop undershoot inferred from tilt traces only.
- Scorer defect (reason iv): track_metrics.py scored overshoot over t00 .. t00 + 5.0 s, 0.17-0.25 s past the step-down setpoint edge, so the
  down-edge vx spike (2.02-2.12 m/s) counted as overshoot. Window now ends at the step-down edge (trajectory_setpoint), same function for both
  stacks, self-test with a 6 % edge spike (old 6.0 %, fixed 3.0 % true), old values kept as *_old.
- Re-scored overshoot old -> new [%]: B 5.96 / 5.70 -> 1.20 / 0.93; frozen 3.36 / 4.41 / 4.03 -> 1.53 / 1.97 / 1.89; F 4.95 / 5.64 -> 0.76 / 1.20;
  PID stock 1.02 / 0.89 / 0.53 -> -5.4 to -5.8 and PID tuned 2.98 / 2.51 -> -6.0 / -6.5 (never reach 2 m/s, plateau 1.87-1.89). Settle unchanged
  (B 0.93-0.97, frozen 0.49-0.50, F 0.95-0.96 s). Vel-step "overshoot regression" of e3 is gone; the settle regression is the stall.
