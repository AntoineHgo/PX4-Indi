# P9.4.a key 1: G2.ACCEL z cross-check on margins (D-OWNER-Q61, Q61 A)

Chain-freeze check: no *.sha256 pins g2_accel_cell.py (grep over indi_flight).

## Rule as implemented (bench/g2_accel_cell.py, score_cell, cross-check block; constants XCHK_PM_DEG, XCHK_GM_DB)
- Per-bin: bins <= 3 Hz beyond 1.5 dB / 10 deg are computed as before, listed in res["xcheck"]["per_bin_breach_bins"]
  and flagged "per-bin breach: must be explained in ANOMALIES.md before the cell counts". No longer INVALID.
- Margin level (validity): model loop L_model = F_analytic(gains) * T_est, where T_est is the estimated c->a response
  the script already builds (the measured loop is F_meas * T_est, identically). Margins of both via K.margins on the same
  kept lines. Cross-check fails (valid=False, flag "cross-check -c/a vs F breached at margin level") unless
  |PM_meas - PM_model| <= 10 deg and |GM_meas - GM_model| <= 3 dB. GM = min(gm, plateau gm) as in the cell's gm_eff.
- Undefined: PM undefined in either loop, or GM defined in only one loop -> NaN -> fails (not a pass). GM undefined in
  both (no phase crossing) -> compared on the top-octave bound "> X dB" of each loop. No gains -> INVALID as before.
- Margins, limits, pass thresholds untouched. New xcheck fields: pm_meas/model, gm_meas/model, d_pm_deg, d_gm_db, gm_compare.

## Tests (bench/tests/test_g2_accel_cell.py): 24/24 pass (was 22)
- test_perbin_breach_with_margins_in_tolerance_is_valid_and_reported (P-PI law vs PID data: dPM 5.7 deg, dGM 0.95 dB, 15 bins breach, valid).
- test_margin_level_pm_difference_fails_crosscheck (kp x2: dPM 12.1 deg, dGM 0.08 dB -> INVALID).
- test_pid_c_source_known_margins changed: the P-PI-vs-PID mismatch was asserted INVALID; now asserted per-bin-breach reported
  (fi 2 Hz valid; fi 10 Hz still invalid because GM exists in one loop only).
- test_crosscheck_breach_is_invalid (kv x1.5, dGM 3.44 dB) still passes.

## Break-check
Restoring the old script (git stash of g2_accel_cell.py only): the 2 new tests and the changed PID test FAIL (21/24, KeyError on the
new fields); with the new script restored (byte-identical), 24/24.

## Unverified / caveats
- Not run on any gate log (no re-score, per task). Real cells may behave differently.
- The margin check shares T_est between measured and model loops, so it only sees F mismatch, and a P-PI-vs-PID mismatch
  can pass at margin level (see test); only the per-bin report catches it.
- Second key (code review) not done.
