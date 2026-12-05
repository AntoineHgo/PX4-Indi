# Key-1 chatter scorer: INDI-window extension

File changed: indi_flight/bench/g4_chatter_skip_key1.py (not pinned; no chain_freeze.sha256 exists).
Test extended: indi_flight/bench/tests/test_g4_chatter_skip_key1.py (section 6).

New optional args (after `--extend`, before `<out.md>`):
- `--indi-window START,END` (s, log time base): detector span becomes
  [max(airborne_start, START + entry_skip), min(span_end, END)]. The Q18 A touchdown skip still applies.
- `--entry-skip-s X` (default 3.0): entry-edge transient skipped after START; only used with --indi-window.
Without --indi-window the code path is unchanged (apply_window returns ta, te as given).

Usage: python3 indi_flight/bench/g4_chatter_skip_key1.py [--extend] --indi-window 20,80 out.md <run dir>...

Test: indi_interval/.venv/bin/python indi_flight/bench/tests/test_g4_chatter_skip_key1.py (system python3 lacks scipy) -> prints "ok" (pass).
Checks: line inside window after skip detected; line in first 3 s after START, after END, before START not counted;
no-window path detects whole-span line as before.
Unverified: --indi-window CLI on a real flight log (no docker/logs run).
