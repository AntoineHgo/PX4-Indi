# G3 item 2: key 1 re-scored with --skip-nav-change (S395)

Scope: finished P6 draws in build/g3p6/b150 (status.txt draws 0-79) and build/g3p6/pid60 (status.txt draws 0-28). Draw b150 80 and pid60 29 were flying and are excluded.
Outputs only under build/g3p6/rescore_navskip/{b150,pid60}/checks/. No existing scorer, status file, or build/g3p6 output was changed. Plain logs were used; the .ulg.zst logs were decompressed to build/g3p6/rescore_navskip/tmp/<stack>/ and deleted after each draw.

## Command

Per draw (run_NNN_lhs, from the post step's own invocation in indi_flight/bench/g3p6_post.sh, plus the flag):

```
PYTHONPATH=/tmp/indi_pr_pydeps python3 indi_flight/bench/g3_checks.py <LOG> --run-json build/g3p6/<stack>/run_NNN_lhs.json $FLAGS --skip-nav-change --json build/g3p6/rescore_navskip/<stack>/checks/run_NNN_lhs.key1.json >build/g3p6/rescore_navskip/<stack>/checks/run_NNN_lhs.key1.txt
```
<LOG> is build/g3p6/<stack>/run_NNN_lhs.ulg, or the decompressed copy of run_NNN_lhs.ulg.zst. $FLAGS is --wind if the run json has `disturbance`, --sag if it has `thrust_sag` (same rule as the post step). Loop driver: /tmp/claude-1001/-home-ahugo-Documents-Drotek-Codes-PX4-Indi/1696d05a-c0d3-4c9e-b6be-519cac99e56c/scratchpad/rescore.sh (scratch, not in repo).

Key 2 column: existing build/g3p6/<stack>/checks/run_NNN_lhs.key2.json (not re-run). Key 2 always skips nav-change windows.

Skipped-window columns: the flag adds windows to item2_oscillation.<axis>.skipped, reported as merged time spans (s since ulog start, per axis, with window count). The scorer reports no frequency or amplitude for skipped windows, so none are tabled. Key 1 detector: 4 s windows, 1 s step, peak > 20x band median and line RMS >= 5 dps (rates only).

Early-exit draws: the plain scorer exits with `run.json has no hold event of >= 20 s` (rc 2). These are recorded as early-exit, not re-scored. Key 2 is also n/a for them.

## Stack b150 (80 finished draws)

| draw | item 2 before (key 1 orig) | item 2 after (key 1 +skip-nav) | key 2 item 2 | nav windows skipped by flag (axis: merged spans, count) |
|---|---|---|---|---|
| 0 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 1 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 2 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 3 | FAIL | FAIL | FAIL | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 4 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 5 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 6 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 7 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 8 | n/a | early-exit, not re-scored | n/a | - |
| 9 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 10 | PASS | PASS | FAIL | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 11 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 12 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 13 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 14 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 15 | n/a | early-exit, not re-scored | n/a | - |
| 16 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 17 | FAIL | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 18 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 19 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 20 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 21 | FAIL | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 22 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 23 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 24 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 25 | n/a | early-exit, not re-scored | n/a | - |
| 26 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 27 | n/a | early-exit, not re-scored | n/a | - |
| 28 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 29 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 30 | FAIL | FAIL | FAIL | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 31 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 32 | PASS | PASS | PASS | p: 24-38s, 40-50s, 121-133s (27 win); q: 24-38s, 40-50s, 121-133s (27 win); r: 24-38s, 40-50s, 121-133s (27 win) |
| 33 | n/a | early-exit, not re-scored | n/a | - |
| 34 | FAIL | FAIL | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 35 | FAIL | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 36 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 37 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-130s (25 win); q: 23-35s, 37-47s, 118-130s (25 win); r: 23-35s, 37-47s, 118-130s (25 win) |
| 38 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 39 | n/a | early-exit, not re-scored | n/a | - |
| 40 | n/a | early-exit, not re-scored | n/a | - |
| 41 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 42 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 43 | n/a | early-exit, not re-scored | n/a | - |
| 44 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 45 | FAIL | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 46 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 47 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 48 | n/a | early-exit, not re-scored | n/a | - |
| 49 | PASS | PASS | PASS | p: 24-38s, 40-50s, 121-133s (27 win); q: 24-38s, 40-50s, 121-133s (27 win); r: 24-38s, 40-50s, 121-133s (27 win) |
| 50 | n/a | early-exit, not re-scored | n/a | - |
| 51 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 52 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 53 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 54 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 55 | FAIL | PASS | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 56 | n/a | early-exit, not re-scored | n/a | - |
| 57 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 58 | n/a | early-exit, not re-scored | n/a | - |
| 59 | FAIL | PASS | PASS | p: 23-36s, 38-48s, 119-132s (27 win); q: 23-36s, 38-48s, 119-132s (27 win); r: 23-36s, 38-48s, 119-132s (27 win) |
| 60 | FAIL | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 61 | n/a | early-exit, not re-scored | n/a | - |
| 62 | n/a | early-exit, not re-scored | n/a | - |
| 63 | PASS | PASS | PASS | p: 23-36s, 38-48s, 120-132s (26 win); q: 23-36s, 38-48s, 120-132s (26 win); r: 23-36s, 38-48s, 120-132s (26 win) |
| 64 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-130s (25 win); q: 23-35s, 37-47s, 118-130s (25 win); r: 23-35s, 37-47s, 118-130s (25 win) |
| 65 | FAIL | FAIL | FAIL | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 66 | n/a | early-exit, not re-scored | n/a | - |
| 67 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 68 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 69 | PASS | PASS | PASS | p: 24-37s, 39-49s, 119-132s (27 win); q: 24-37s, 39-49s, 119-132s (27 win); r: 24-37s, 39-49s, 119-132s (27 win) |
| 70 | n/a | early-exit, not re-scored | n/a | - |
| 71 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 72 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 73 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 74 | FAIL | FAIL | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 75 | FAIL | FAIL | FAIL | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 76 | n/a | early-exit, not re-scored | n/a | - |
| 77 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 78 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 79 | n/a | early-exit, not re-scored | n/a | - |

b150: key1-after vs key2 item 2 disagreements: 3 -> draws [10, 34, 74]
b150: not re-scored / errors: [8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 76, 79]

## Stack pid60 (29 finished draws)

| draw | item 2 before (key 1 orig) | item 2 after (key 1 +skip-nav) | key 2 item 2 | nav windows skipped by flag (axis: merged spans, count) |
|---|---|---|---|---|
| 0 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 1 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 2 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 3 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 4 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 5 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 6 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 7 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-130s (25 win); q: 23-35s, 37-47s, 118-130s (25 win); r: 23-35s, 37-47s, 118-130s (25 win) |
| 8 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 9 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 10 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 11 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 12 | PASS | PASS | PASS | p: 23-36s, 38-48s, 120-132s (26 win); q: 23-36s, 38-48s, 120-132s (26 win); r: 23-36s, 38-48s, 120-132s (26 win) |
| 13 | FAIL | PASS | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 14 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 15 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 16 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 17 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 18 | PASS | PASS | PASS | p: 23-35s, 37-47s, 118-130s (25 win); q: 23-35s, 37-47s, 118-130s (25 win); r: 23-35s, 37-47s, 118-130s (25 win) |
| 19 | FAIL | PASS | PASS | p: 23-36s, 38-48s, 119-132s (27 win); q: 23-36s, 38-48s, 119-132s (27 win); r: 23-36s, 38-48s, 119-132s (27 win) |
| 20 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |
| 21 | FAIL | FAIL | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 22 | FAIL | PASS | PASS | p: 23-35s, 37-47s, 118-131s (26 win); q: 23-35s, 37-47s, 118-131s (26 win); r: 23-35s, 37-47s, 118-131s (26 win) |
| 23 | PASS | PASS | PASS | p: 23-36s, 38-48s, 119-131s (26 win); q: 23-36s, 38-48s, 119-131s (26 win); r: 23-36s, 38-48s, 119-131s (26 win) |
| 24 | PASS | PASS | PASS | p: 24-36s, 38-48s, 120-132s (25 win); q: 24-36s, 38-48s, 120-132s (25 win); r: 24-36s, 38-48s, 120-132s (25 win) |
| 25 | PASS | PASS | PASS | p: 24-37s, 39-49s, 121-133s (26 win); q: 24-37s, 39-49s, 121-133s (26 win); r: 24-37s, 39-49s, 121-133s (26 win) |
| 26 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-133s (27 win); q: 24-37s, 39-49s, 120-133s (27 win); r: 24-37s, 39-49s, 120-133s (27 win) |
| 27 | PASS | PASS | PASS | p: 23-35s, 37-47s, 119-131s (25 win); q: 23-35s, 37-47s, 119-131s (25 win); r: 23-35s, 37-47s, 119-131s (25 win) |
| 28 | PASS | PASS | PASS | p: 24-37s, 39-49s, 120-132s (26 win); q: 24-37s, 39-49s, 120-132s (26 win); r: 24-37s, 39-49s, 120-132s (26 win) |

pid60: key1-after vs key2 item 2 disagreements: 1 -> draws [21]
pid60: not re-scored / errors: []

