# P17 freeze: 8 roll/pitch shaped step cells, model origin

- Commit ac424d5c20 (pr/indi-control, worktree /tmp/indi_pr_control, not pushed). px4 sha256 prefix 47b8d27a.
- Tests (/tmp/run_p16.sh): ctest 11/11 binaries passed, 329 TEST cases in module sources excluding IndiRateControlTest
  (not built or run by the wrapper). astyle on changed .cpp/.hpp and git diff --check: clean.
- Raw build/p17_step/freeze/, status step_status_freeze.txt, score output build/p17_step/score_freeze/key{1,2}.txt.
- Gate used by the scripts: overshoot <= 5 %, settle <= 450 ms. Filtered values; "u" = unfiltered settle.

| cell | rc | OS % k1/k2 | settle ms k1 (u) | settle ms k2 (u) | gap % k1/k2 |
|---|---|---|---|---|---|
| roll j4 s1 | 0 | 7.68/7.68 | never (602) | 604 (602) | -6.56/-6.48 |
| roll j4 s2 | 0 | 7.28/7.28 | never (580) | 583 (581) | -6.92/-6.82 |
| roll j4 s3 | 0 | 7.14/7.14 | never (623) | 621 (623) | -7.03/-6.93 |
| roll j8 s1 | 0 | 29.85/29.85 | 701 (834) | 704 (834) | -7.23/-7.14 |
| pitch j4 s1 | 0 | 6.59/6.59 | never (657) | 653 (657) | -6.91/-6.80 |
| pitch j4 s2 | 0 | 7.10/7.10 | 604 (610) | 610 (610) | -6.91/-6.83 |
| pitch j4 s3 | 0 | 6.42/6.42 | never (609) | 608 (609) | -6.64/-6.53 |
| pitch j8 s1 | 0 | 28.61/28.61 | never (692) | 690 (691) | -6.37/-6.26 |

Script status: all 8 runs FAIL in both keys.

Not resolved:
- Filtered settle: key 1 gives "never" on 6 runs where key 2 gives a time. Cause not investigated.
- Key 1 reports "ramp ms" about 54000 (its t_rs is far before the step; key 2 ramp is about 660 ms, jerk 4). Overshoot agrees.
- Centre-of-gravity values not computed: the two key scripts do not give them.
