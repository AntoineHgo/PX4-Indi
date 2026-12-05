# Key 2 chatter scorer: INDI window + entry skip (S325 task b)

File: bench/g4_chatter_skip_key2.py (not pinned in any chain_freeze.sha256). Written without reading key1.

Flags (default off, output unchanged without them):
- `--indi-window T0,T1`  seconds on the ulog clock; keeps samples with T0+skip <= t <= T1.
- `--entry-skip-s N`    default 3.0, only effective together with `--indi-window`.
- `--break-entry`       self-test only: disables the entry skip.

Self-test (`--self-test`): 18 PASS, 0 FAIL (11 old + 7 new: restrict identity, line before window, line after window,
transient in first 3 s, line after skip counted, no-flag equals plain chatter). Test file: 3 tests (+2 new:
test_window_cases, test_entry_break_is_caught), run as script, all OK (pytest not installed in the venv).

Break-check: with `--break-entry` (skip disabled) "transient in first 3 s of window -> not counted" FAILs, as required;
restored (flag defaults False).

Unverified:
- Flag value format: `grep add_argument` on key1 returned nothing (key1 parses argv by hand), so `T0,T1` is a guess; key1's
  actual format may differ (check before step c).
- CLI on a real .ulg not run (no pyulog in venv, no sims allowed). The window is not derived from vehicle_status here.
- Venv path is /indi_interval/.venv at repo root, not indi_flight/indi_interval.
