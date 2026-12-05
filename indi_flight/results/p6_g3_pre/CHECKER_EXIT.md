# G3 checker: early-exit scoring (rule B (iii), 2026-12-05)

Pin check: `grep -rl g3_checks.py results/*/chain_freeze.sha256` lists 7 chains (g3_campaign_f10 pins sha 6357e840...), so
`bench/g3_checks.py` is NOT edited. New thin wrapper `bench/g3_checks_early_exit.py` (same CLI: LOG --run-json --wind --sag --mode --json).
- `g3_timeline.early_exit` true: item 1 over [fault onset (erpm_loss.on_us, else event_t0), exit + 5 s] via g3_checks.evaluate (limits
  unchanged, arrays cut to the window, one ground sample prepended so the airborne span starts at the window). Items 2-5 =
  "NOT REACHED (exit at t s, reason)", never PASS. Result = item 1 + `items_not_reached`; exit code = item 1.
- otherwise: `g3_checks.main()` called with the same argv, output unchanged.

## Unchanged behaviour (build/g3p6/pre, flags as in the stored checks)
- run 000 (x_g1): wrapper json vs checks_000.json: `cmp` IDENTICAL.
- run 019 (sampled, --wind --mode position): vs checks_019.json: `cmp` IDENTICAL.

## Scored early-exit runs (item 1 window = fault onset .. exit + 5 s)
| run | exit (PX4 s) | tilt max | drop | excursion | item 1 | items 2-5 |
| probe of 010 (telloss_probe/run_010_x_tel_loss.json) | 61.73 | 4.4 deg | 0.022 m | 0.068 m | PASS | NOT REACHED |
| 010 rebuilt timeline (pre ulg) | 60.64 | 47.8 deg | 0.032 m | 0.070 m | PASS | NOT REACHED |
| 015 rebuilt timeline (pre ulg, --wind --sag) | 61.77 | 48.3 deg | 0.0002 m | 0.046 m | PASS | NOT REACHED |
Outputs: build/g3p6/telloss_probe/early_probe_010.json, early_010_rebuilt.json, early_015_rebuilt.json. Tilt/exit agree with TELLOSS_EXIT.md;
excursion differs slightly from checks_0xx_fault_window (0.076/0.081 m) because that window began at the INDI entry, this one at fault onset.

## Tests
`/tmp/g3venv/bin/python indi_flight/bench/tests/test_g3_checks_early_exit.py` (4 cases, all ok): window = [on, exit+5]; 80 deg tilt before onset
ignored, 80 deg inside the window fails item 1, 80 deg after it ignored; items 2-5 strings NOT REACHED; non-early timeline not routed.
System python lacks scipy/pytest: used /tmp/g3venv (no pytest there either; the file has a plain `__main__` runner).

## Unverified
- No break-check on the synthetic test (window rule is asserted directly, not by disabling it). No second key yet.
- Item 2-5 junk is computed internally by evaluate() on the short window and discarded (RuntimeWarning in the test, harmless).
- Pinned-hash list untouched; the new wrapper is not in any chain_freeze.

## Fix (MAJOR) (CHECKER_EXIT_KEY2.md, 2026-12-05)
Cause: the synthetic ground row (h = 0) sat at first-sample - 1 ms, so evaluate()'s i0 = searchsorted(tt, a) landed on it whenever the first
sample was > 1 ms after fault onset, and a drop-only LOC read 0.0. Fix (wrapper only, g3_checks.py untouched): put a ground row at a - 1 ms,
then, if the first window sample is later than a, an onset row at exactly a with z interpolated from the full truth. i0 is then the onset
row (true height at onset), whatever the sample alignment. Limits unchanged.
- New test_drop_misaligned: 5 m hover, 3 m drop in window, grid offsets 0, 2, 3.7, 4 ms -> drop 3.0 m, item 1 FAIL (all); a 1 m drop passes.
- Break-check (scratch copy, previous wrapper from git HEAD): test_drop_misaligned fails at offset 2 ms (height_drop_m 0.0, pass True). 5/5 ok with the fix.
- Re-score (same commands, cwd build/g3p6): probe of 010 tilt 4.4 deg, drop 0.0225 m, excursion 0.068 m, PASS; 010 rebuilt 47.8 deg, 0.0318 m,
  0.070 m, PASS; 015 rebuilt (--wind --sag) 48.3 deg, 0.0002 m, 0.046 m, PASS. Same verdicts; drops unchanged to 4 digits (real truth was dense).
- MINORs: drop/contact/excursion/misalignment coverage now in the test (drop); excursion check stays live (sp passed; excursion_sp_nan_frac 0.0 on the
  three runs). The z_rest rule on a vehicle already on the ground at onset is not changed (not trivial; not a flight case here).
