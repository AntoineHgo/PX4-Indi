# P6 G3 pre-test: checker results (19 flights)

Command (one Docker call, looped over runs; per run `python3 indi_flight/bench/g3_checks.py run_III_TAG.ulg --run-json run_III_TAG.json [--wind] [--sag] --json checks_III.json > checks_III.txt`, wrapper `indi_flight/bench/run_wt_control.sh -n g3p6_checks -t 900 -- bash -c "..."`):
`--wind` on runs 14-19, `--sag` on runs 6, 15, 16. Outputs: `build/g3p6/pre/checks_III.{json,txt}`. Checker not modified.

Runs 10 and 15 could not be checked with `--run-json` (no `g3_timeline`, the checker raises). Their item 1 was checked over a window (fault onset to exit + 5 s) with `--t0/--t1`: `checks_010_fault_window.json`, `checks_015_fault_window.json`. Items 2-5 are NOT COMPUTED for them.

INDI time = `INDI entered` to `back posctl` in the driver log (run 19 has an `INDI EXIT` line at the end, 81.03 s from entry). Runs 10 and 15 never returned to POSCTL.

| idx | draw | INDI (s) | 1 tilt max / excursion | 2 osc (p/q/r/pos) | 3 horiz RMS / alt mean | 4 track h / v RMS | 5 recovery | overall |
|---|---|---|---|---|---|---|---|---|
| 000 | x_g1 | 80.84 | PASS 39.1 / 1.044 m | PASS | PASS 0.014 / -0.004 | FAIL 0.638 / 0.048 | PASS (no event) | FAIL |
| 001 | x_tau | 80.84 | PASS 40.7 / 1.060 m | PASS | PASS 0.040 / 0.073 | FAIL 0.638 / 0.144 | PASS (no event) | FAIL |
| 002 | x_asym | 80.85 | PASS 39.7 / 1.048 m | PASS | PASS 0.031 / 0.016 | FAIL 0.648 / 0.060 | PASS (no event) | FAIL |
| 003 | x_delay | 80.83 | PASS 39.5 / 1.025 m | PASS | PASS 0.033 / 0.032 | FAIL 0.632 / 0.045 | PASS (no event) | FAIL |
| 004 | x_mass | 80.83 | PASS 42.4 / 1.041 m | PASS | PASS 0.049 / 0.061 | FAIL 0.602 / 0.101 | PASS (no event) | FAIL |
| 005 | x_inertia | 80.84 | PASS 40.1 / 1.062 m | PASS | PASS 0.050 / -0.017 | FAIL 0.644 / 0.042 | PASS (no event) | FAIL |
| 006 | x_sag | 80.85 | PASS 45.4 / 1.003 m | PASS | PASS 0.043 / 0.000 | FAIL 0.584 / 0.053 | PASS (no event) | FAIL |
| 007 | x_weak | 80.85 | FAIL 171.3 / 92.384 m | PASS | FAIL 95.261 / -2.815 | FAIL 95.330 / 2.815 | FAIL (quiet err 41.8 m, B pos 95.3 m, B tilt 180 deg) | FAIL |
| 009 | x_tel_lat_drop | 80.85 | PASS 39.7 / 1.048 m | PASS | PASS 0.061 / 0.005 | FAIL 0.640 / 0.055 | PASS (no event) | FAIL |
| 010 | x_tel_loss | 60.64 (EARLY EXIT) | PASS 47.8 / 0.076 m (window 45.90-51.92 s ulog) | NOT COMPUTED | NOT COMPUTED | NOT COMPUTED | NOT COMPUTED | FAIL (checker error) |
| 011 | x_tel_frozen | 80.86 | PASS 39.6 / 1.044 m | PASS | PASS 0.032 / 0.008 | FAIL 0.644 / 0.074 | PASS (no event) | FAIL |
| 012 | x_vib | 80.85 | PASS 40.3 / 1.043 m | PASS | PASS 0.042 / -0.015 | FAIL 0.639 / 0.055 | PASS (no event) | FAIL |
| 013 | x_gnss | 80.85 | PASS 46.1 / 1.145 m | PASS | PASS 0.054 / -0.023 | FAIL 0.624 / 0.034 | PASS (no event) | FAIL |
| 014 | x_wind | 80.85 | PASS 38.9 / 1.013 m | PASS | PASS 0.039 / 0.062 | FAIL 0.634 / 0.079 | PASS 0.0 s | FAIL |
| 015 | sampled | 61.77 (EARLY EXIT) | PASS 48.3 / 0.081 m (window 47.71-53.07 s ulog) | NOT COMPUTED | NOT COMPUTED | NOT COMPUTED | NOT COMPUTED | FAIL (checker error) |
| 016 | sampled | 80.85 | PASS 46.6 / 1.479 m | FAIL (q, sustained at 52 s) | PASS 0.027 / 0.010 | FAIL 0.804 / 0.054 | PASS 0.0 s | FAIL |
| 017 | sampled | 80.85 | PASS 45.3 / 0.555 m | FAIL (p and q, sustained) | PASS 0.050 / -0.066 | PASS 0.336 / 0.043 | PASS 0.0 s | FAIL |
| 018 | sampled | 80.85 | PASS 44.7 / 1.016 m | FAIL (p, sustained) | FAIL 0.456 / 0.016 | FAIL 0.586 / 0.115 | FAIL (gust 45.1 s quiet err 0.49 m; 57.1 s not recovered, 66.8 s) | FAIL |
| 019 | sampled | 80.85 | PASS 43.1 / 0.296 m | PASS | PASS 0.030 / 0.022 | PASS 0.163 / 0.079 | PASS 0.0 s | PASS |

Limits: tilt <= 60 deg for 60 s, excursion checked per run, item 3 horizontal RMS <= 0.30 m, altitude mean <= 0.10 m (0.20 m for run 16, sag), item 4 horizontal <= 0.5 m and vertical <= 0.3 m, item 5 quiet error <= 0.3 m within 5 s. The checker field `g4_command_chatter_sustained` is true on all 19 runs; it is not part of the item pass/fail and was not used.

### Early exits (runs 10 and 15)

Both are ESC RPM telemetry loss faults (`erpm_loss`, 2 s), not MAVLink loss. Run 10: loss on motor 0 from 1.0 s into the event (59.62 s PX4 clock); INDI exited at 60.64 s (sub-mode 5), about 1.0 s after the fault onset. Run 15: loss on motor 3 at 1.65 s (61.41 s); exit at 61.77 s, about 0.36 s after the onset. The driver ended each flight 6 s after the exit and landed (wall 79 s and 81 s). The item 1 check over fault onset to exit + 5 s passes in both (tilt 47.8 deg and 48.3 deg, excursion 0.08 m). Items 2-5 cannot be evaluated because the flight does not reach the event hold or lemniscate.

### Summary

1/19 pass all items (run 19).

Failing or NOT-COMPUTED items, verbatim by run:
- 000-006, 009, 011-014: item 4 (tracking) FAIL, horizontal RMS 0.58-0.65 m against 0.5 m limit (12 runs; systematic, not investigated).
- 007 x_weak: item 1 FAIL (tilt 171.3 deg, excursion 92.384 m); item 3 FAIL (horizontal RMS 95.261 m); item 4 FAIL (95.330 m); item 5 FAIL (quiet error 41.785 m, B pos 95.301 m, B tilt 180.0 deg).
- 010 x_tel_loss: items 2, 3, 4, 5 NOT COMPUTED (checker error: no g3_timeline); item 1 window PASS.
- 015 sampled: items 2, 3, 4, 5 NOT COMPUTED (checker error: no g3_timeline); item 1 window PASS.
- 016 sampled: item 2 FAIL (q sustained, 52.0 s); item 4 FAIL (horizontal RMS 0.804 m).
- 017 sampled: item 2 FAIL (p and q sustained).
- 018 sampled: item 2 FAIL (p sustained); item 3 FAIL (horizontal RMS 0.456 m); item 4 FAIL (horizontal RMS 0.586 m against 0.5 m; vertical 0.115 m passes); item 5 FAIL (gust at 45.05 s quiet error 0.490 m; event at 57.05 s not recovered, t_recover 66.81 s).
