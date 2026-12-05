# Key-2 check of hole_report uint8 fix (keyed commit e7ab756da0)

Verdict: AGREES.

- Diff scope: one code line in `indi_windows` (`np.asarray(nav_state).astype(np.int64)`) plus self-test cases S338a/b. No window, threshold, limit or verdict logic touched. G2 hole clause (GATES.md, evidence limit 1) unchanged.
- Other hazards: none. The only `np.where` with a negative sentinel is that line. `arming_state == 2` compares uint8 with a non-negative Python int (safe). Timestamps are cast to int64 before every `np.diff`/comparison (`load_ulog_ex`, `indi_windows`). No other uint8 column is used.
- Tests (numpy 2.5.4, Docker scorer image): new code, full self-test ALL PASS. Parent code (`git show e7ab756da0^:...`), same test: S338a raises `OverflowError: Python integer -1 out of bounds for uint8`. Repro: uint8 nav_state with uint8/list/int64 arming_state raises on old code, returns [(0,20),(40,60)] on new.
- Semantics: for int64/list inputs old and new give identical windows; for in-range uint8 values the cast preserves values (0..255 exact in int64), so armed/nav_state selection is identical. Disarmed samples map to -1, never equal to a target >= 0.
- Findings: BLOCKER none, MAJOR none, MINOR none.
