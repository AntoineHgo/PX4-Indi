# 15 unscored B150 draws (S394)

Draws: 008 015 025 027 033 039 040 043 048 050 056 058 061 062 066.

## Cause (same for all 15)
All have _work_run_III_lhs/, a valid run json and a plain .ulg. The scorers ran (the .key1.txt/.key2.txt files were
written by g3p6_post.sh) and rejected the run:
- key 1 (g3_checks.py): `error: run.json has no hold event of >= 20 s: no S214 window`
- key 2 (g3_checks_key2.py): `ValueError: run.json has no 'hold' event` (windows_from_run, line 220)
Every one of these draws is an early exit: run.json g3_timeline.early_exit = true ("firmware left INDI mode on rpm
telemetry fault (exit to stock)", exit about 8 s after entry), events = settle + event only, items 2-5 not reached.
g3p6_post.sh calls g3_checks.py, not the early-exit wrapper bench/g3_checks_early_exit.py (GATES "Scorer conformance
2026-12-05, rule B (iii)"), which routes these draws. No scorer was patched.
(Draw 070 is also an early exit; not in this list, likely the next post-step failure.)

## Done
Key 1 re-run with the repo wrapper, same flags and output paths as the script (--wind for all, plus --sag for 008 033 040):
`PYTHONPATH=/tmp/indi_pr_pydeps python3 indi_flight/bench/g3_checks_early_exit.py build/g3p6/b150/run_III_lhs.ulg --run-json build/g3p6/b150/run_III_lhs.json [--wind] [--sag] --json build/g3p6/b150/checks/run_III_lhs.key1.json`
Key 1 (item 1 only; items 2-5 "NOT REACHED", never PASS):
- PASS: 008 015 025 027 033 039 040 043 048 050 056 061 062 066
- FAIL: 058 item 1 (tilt_max 85.7 deg, >60 deg for 0.375 s; drop 0.04 m, excursion 0.57 m, no ground contact)

Key 2: NOT scored for any of the 15. g3_checks_key2.py has no early-exit path (D-AUTO-B-G3EXIT: "Key 2 pending before
first gate use (B150)"). Not run again (it raises on the missing 'hold' event, traceback above).
Compression: NOT done (script rule: only when both keys exist). All 15 plain .ulg kept.

## Open
Both keys on these 15 need an early-exit key 2 (owner/author of the scorer), or an owner rule that item 1 alone
decides early-exit draws. Then rerun g3p6_post.sh (it keeps valid key1.json and scores key 2).
