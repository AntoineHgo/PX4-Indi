# S337 g2_rate_cell.py applies the GATES coherence rule as written (key 1)
Authority: owner rule B (i), precedent D-AUTO-B-G2ACCELZ (DECISIONS.md) and bench/g2_accel_cell.py (commit b4e8fe22d1). Files:
`indi_flight/bench/g2_rate_cell.py`, `bench/tests/test_g2_rate_cell_yaw.py`, `bench/tests/test_g2_rate_cell.py` (one call). Not pinned in any
chain_freeze.sha256 (checked). No firmware, no flight, no commit. Second key not yet run.

## PART 1 (commit separately): coherence rule
- Per GATES: lines are kept where coherence >= 0.8; lines with coherence < 0.9 inside one decade of a crossover (|log10(f/fc)| <= 1, gain AND
  phase crossovers, as accel / margins_est) are DROPPED, the crossovers are recomputed and the drop repeated until stable; PM / DM / GM (Q13 A
  analyse) use the kept lines only. New result keys: `coherence.n_dropped_near_crossover / dropped_hz / dropped_coherence`, plus a flag line.
- Invalid only if a side of a crossover keeps fewer than 2 lines in fc/sqrt10..fc*sqrt10. Limits (GM 6 dB, PM 45, DM) unchanged.
- Old behaviour: ANY line < 0.9 in the decade, including lines < 0.8 that were already excluded, made the run invalid.
- DEVIATION from g2_accel_cell for owner attention: a side needs min(2, excited lines on that side of the window), not a flat 2. Reason: with
  the flat rule all 10 roll/pitch K 8.5 cells turn INVALID (they pass with all 18 lines coherent 1.0): the Q13-A low-frequency phase wrap of
  L (|L| 5.5, phase +-180) is listed as a phase crossing at 1.06 Hz, whose window 0.33..3.35 Hz holds ONE excited line (1.0 Hz; the band starts
  at 1 Hz). Same for a loop whose -180 deg crossing sits near the 60 Hz top (existing test `closed_loop_known_L_fail_pm_gm`, crossing 40 Hz, 1
  line above). The rule is meant to judge what the 0.9 drop leaves, not the excitation band geometry. The message prints "n below of N excited".
  g2_accel_cell.py has the flat rule (latent, not hit by the 4 z cells). Owner may overturn.
- Tests (test_g2_rate_cell_yaw.py, synthetic exact loop, break-checked by disabling the drop / the side count): low-coherence line at 5 Hz
  and at 31.6 Hz (coherence 0.88 / 0.85) -> dropped, run valid, margins equal the exact loop at the other lines; line 0.3 Hz outside every
  decade (Td 1 ms loop) with coherence 0.87 -> kept, same corruption at 31.6 Hz -> dropped; four lines of one side corrupted (coherence ~0.25)
  -> INVALID with the count flag, both sides. test_g2_rate_cell 17/17, test_g2_rate_cell_yaw 9/9, test_g2_rate_key2_cli OK, test_g2_accel_cell 16/16.

## Re-score (no flight), `g2_rate_cell.py RUN --axis A --rate-hz R`, PM deg / GM dB / DM ms
Roll/pitch (K 8.5 set; roll_800_s1 is build/p6_actc_tune_s335/f2, the others build/p6_k_resp_s336/f1..f9): identical before and after (exact
float equality of pm, gm, dm), valid True, no dropped line, 18/18 kept, all coherence >= 0.99: roll_800_s1 46.18/10.84/24.03, roll_400_s1
46.59/9.14/26.83, roll_267_s1 46.77/9.74/29.63, pitch_800_s1 46.36/10.85/24.06, pitch_400_s1 46.68/9.10/26.85, roll_800_s2 46.40/10.76/24.14,
pitch_800_s2 46.40/10.82/24.13, roll_400_s2 46.62/9.12/26.81, pitch_400_s2 46.56/9.12/26.78, pitch_267_s1 46.68/9.68/29.52.

Yaw (build/g2_rate_s330/yaw_*): margins unchanged to the last digit (the dropped / excluded lines are above the crossovers and not between the
lines that bracket them), only validity changes:
| cell | PM/GM/DM before | valid before | PM/GM/DM after | valid after | dropped (0.8..0.9) | lines kept |
|---|---|---|---|---|---|---|
| yaw_800_s1 | 48.94/9.47/22.54 | no | 48.94/9.47/22.54 | yes, PASS | 31.6 Hz | 17 -> 16 of 18 |
| yaw_800_s2 | 48.55/9.66/22.16 | yes | 48.55/9.66/22.16 | yes, PASS | none | 18 |
| yaw_400_s1 | 50.09/10.17/25.42 | no | 50.09/10.17/25.42 | yes, PASS | none (a line < 0.8 was already excluded) | 17 of 18 |
| yaw_400_s2 | 50.28/10.46/25.56 | no | 50.28/10.46/25.56 | yes, PASS | none (< 0.8 excluded) | 16 of 18 |
| yaw_267_s1 | 51.93/10.47/28.80 | no | 51.93/10.47/28.80 | yes, PASS (reported only, 267 Hz) | none (< 0.8 excluded) | 16 of 18 |
Not a scorer matter: yaw_400_s2 hole report (a separate gate line) still prints "pass False" (--no-holes not used), unchanged by this edit.
Per-cell JSONs are in the session scratchpad only; commands as in README.md.

## PART 2 (commit separately): key-2 MINOR from YAW_KEY2.md
- `find_g2`: `--g2 <= 0` or NaN for yaw -> Refuse (INVALID, exit 2), no longer silently tau = 0 (scoring at U). `score_run` also refuses
  g2 <= 0 for yaw. Roll / pitch unchanged (g2 0).
- `score_cell(..., *, tau)`: tau is a required keyword argument, no default. Callers updated: score_run (`tau=tau`), test_g2_rate_cell.py
  line 460 (`tau=0.0`), test_g2_rate_cell_yaw.py (the "default" assertion now checks that omitting tau is a TypeError). The synthetic yaw
  case in test_g2_rate_cell.py `score()` passes g2 = 1e-6 (negligible spin-up; that test checks axis mapping, its plant has no spin-up term),
  as score_run now refuses g2 = 0 for yaw.
- Test: `test_g2_override_not_positive_refuses_for_yaw`.
