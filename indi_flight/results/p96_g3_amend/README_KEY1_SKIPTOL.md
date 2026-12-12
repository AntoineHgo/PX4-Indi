# Key 1 skip tolerance (D-P96-K2-SKIPTOL, S441)

Scorer conformance to SPEC T3 / key 2; no limit or threshold change.

## Change (`bench/g3_checks.py`)
- `line_detector(..., step_tol=False)`: with `step_tol` a fault/gust step start `tp` skips window `[w0, w1)` when
  `w0 - 1/fs <= tp < w1` (was `w0 <= tp < w1`). `1/fs` = one truth sample period of the T3 grid, computed from the data
  (x (1 + 1e-6) against float noise). Applies to the event-start and the gust-start skip alike.
- `evaluate` passes `step_tol=True` only on the Q62 T1/T3 path (`item2_win` given), as key 2 does (`step_tol` only on its
  T1/T3 rule). The old whole-airborne path and `--pre-q62` are unchanged (grid origin there is the step start, and
  test_g3_checks_s226 encodes the strict count of 4 skipped windows).

## Test
`bench/tests/test_g3_q62_key1.py::test_skiptol_step_start_one_sample_before_origin_skips_window0`: item2 window starts
0.5 ms after the event start, so the grid origin is the first truth sample (T0 + 1/800 s), one sample after the step start;
window 0 must be skipped with reason "step start". Second half: a start 3 samples before the origin is not held.
Full key-1 set (test_g3_checks, _early_exit, _s226, q33, q34, q62, align_s227): 43 passed.

## Break-check
Tolerance disabled (`step_tol=False` at the call): the new test FAILED (1 failed, 8 passed in the q62 file). File restored
(43 passed again).

## Sanity, B150 draws 75, 26, 10 (same commands as README_KEY1.md, rule new, tolerance off -> on)
| draw | overall | item 2 p/q/r | item 5 | skipped window starts (s) before -> after |
|---|---|---|---|---|
| 75 | PASS -> PASS | none | PASS | 52.7..55.7 -> 44.7, 52.7..55.7, 56.7 |
| 26 | PASS -> PASS | none | PASS | 54.1..57.1 -> 46.1, 54.1..57.1, 58.1 |
| 10 | FAIL -> FAIL | p 2.0 Hz, 4.0 s, 3 windows (unchanged) | PASS | 45.1, 54.1..57.1 (unchanged; origin on grid) |
Verdicts and detector lines unchanged on all three. On 75 and 26 the extra skips are window 0 (event start) and the window
starting at the gust (gust start is one sample before the window start); neither held a flagged line.
Raw: /tmp/p96k1/out_tol/NNN_new.json (scratch).
