# P9.5 F5 fix probe: G3 B150 draws 18, 100, 113 (INDI, one flight each)

Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 f9ac044fd2e82fa3d3aaf4956bbb7ef4b0d7fa55ceec660c21422e00dd711050 (checked before flying; pr/indi-control-f5 51552f0957 per task, git log not re-read).
Samples: build/g3p6/b150_samples (master seed 20261207). Raw logs: build/g3p6/f5probe/ (untracked).
Runner: /tmp/run_wt_f5.sh = indi_flight/bench/run_wt_control.sh with only the mounted path /tmp/indi_pr_control -> /tmp/indi_pr_control_f5. Wrapper /tmp/f5probe_loop.sh, per draw I (2 loops in parallel: 18 then 113, and 100):
`timeout 900 /tmp/run_wt_f5.sh -n f5probe_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control_f5/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/f5probe --speed 1`
Score as g3p6_final_score.sh: g3_checks_early_exit.py (key 1, --skip-nav-change, --wind per run json) and g3_checks_key2_early_exit.py (key 2); PYTHONPATH=/tmp/f1_pydeps. Output: probe_checks/. Old = build/g3p6/final_partial/b150/checks.

Item 5 fault event (key 1; quiet window max xy err m / peak pos m in B window / peak tilt deg / re-entered band s; "0.0" = never in band). Key 2 gave the same item pass/fail pattern.
| draw | | fault event | gust event 12 s later | items 1/2/3/4/5 (key 1 = key 2) |
|---|---|---|---|---|
| 18 | old | 0.54 / 0.57 / 1.0 / never | 0.11 / 0.53 / 1.0 / 28.8 s, FAIL | P/P/P/P/F |
| 18 | new | 0.51 / 0.41 / 0.9 / never | 0.09 / 0.09 / 0.9 / PASS | P/P/P/P/F |
| 100 | old | 0.75 / 0.77 / 1.2 / never | 0.11 / 0.75 / 1.0 / 28.8 s, FAIL | P/P/P/F/F |
| 100 | new | 0.69 / 0.53 / 0.6 / never | 0.52 / 0.37 / 0.9 / 7.5 s, FAIL | P/F/P/F/F |
| 113 | old | 0.68 / 0.69 / 0.8 / never | 0.09 / 0.63 / 0.8 / 28.8 s, FAIL | P/P/P/P/F |
| 113 | new | 0.55 / 0.38 / 0.7 / never | 0.20 / 0.20 / 0.8 / PASS | P/F/P/P/F |

Verdict: offset removed NO. The fault-event quiet-window error stays 0.5-0.7 m (limit 0.3) and the vehicle never re-enters the band on all three draws; item 5 still FAILS. The gust-event
offset (old: held 0.5-0.75 m) is gone on 18 and 113 (pass), not on 100 (0.52 m, band re-entered at 7.5 s). Peak offsets are lower (0.38-0.53 vs 0.57-0.77 m).
New item 2 failures on draws 100 and 113 (both keys; draw 18 passes), item 4 on 100 fails as before.

Unverified: one flight per draw (sim not bit-repeatable); item 2 flag details (axis/Hz) not read, so whether the new item 2 fails are the 2 Hz mode is unknown; xy offset time series was not plotted, so whether the integral
is slowly converging vs not acting was not examined; no early-exit occurred (full scorer ran).
