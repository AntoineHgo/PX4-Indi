Keyed commit: 1877c78f19

Verdict: AGREES (0 BLOCKER, 0 MAJOR, 2 MINOR). The MAJOR from CHECKER_EXIT_KEY2.md is fixed.

Q1 Drop reference. evaluate() (g3_checks.py:398-399) takes i0 = searchsorted(tt, a) and drop = h[i0] - min(h[i0:] up to tl), h taken relative to h[0].
- First sample exactly at a: no onset row added (strict `>` at g3_checks_early_exit.py:~54); i0 = first real row. OK.
- First sample after a (any gap, 2/3.7/4 ms, a 0.7 s gap in truth): onset row at exactly a with np.interp height from full truth; i0 lands on it. Gap case probed: drop 3.0.
- Onset between samples: interpolated linearly. OK.
- Ground row at a-1 ms is always < a, so it can never be i0. Pre-onset fall (already low at onset): drop 0.0, correct.
- Duplicate timestamps (every 50th sample doubled): drop 3.0, no break (searchsorted left, interp tolerates non-decreasing xp). No dup at a is created since onset row is added only when tt[k][0] > a.
- Extrapolation: none. If a < tt[0], np.interp clamps to the first height (not extrapolated); acceptable.
- NaN z around onset: interp uses finite rows only; NaN in window gives nan flag/drop nan -> pass False (fail closed).

Q2 Other behaviour. Diff touches only the prefix-row construction in score(). Limits, evaluate() call args, items 2-5 NOT REACHED, fall-through to G.main() unchanged. Non-early-exit path untouched (not in the diff).

Q3 Tests (scipy only in ../indi_interval/.venv; system python3 has no pytest/scipy):
 new wrapper: ok test_window / test_loc_inside_window_fails / test_items_2_to_5_not_reached_never_pass / test_drop_misaligned / test_normal_run_not_early
 pre-fix wrapper (copy in scratch, new test): test_drop_misaligned FAILS at off=0.002, height_drop_m 0.0, item1 pass True.

MINOR g3_checks_early_exit.py:~39 and ~44: z_rest computed twice (dead duplicate line); the first comment block above it is stale.
MINOR test_g3_checks_early_exit.py:~56: drop_case covers only drop with aligned/offset grids; no case for onset before truth start, duplicate timestamps or NaN z (probed by hand here, all fine). Also real-log re-score (telloss_probe) still to be done by the author.
