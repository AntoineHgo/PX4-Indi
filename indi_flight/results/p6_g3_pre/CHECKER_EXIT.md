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
