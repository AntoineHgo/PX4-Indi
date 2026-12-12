# Key 2 (g3_checks_key2.py): G3 amendments T1-T3, implemented from SPEC.md alone

Independence: key 1 source, README_KEY1.md and the key-1 commits were not opened. Key 1 was only run as a black box after the key-2 code
and tests were done (command and outputs in /tmp/p96k2/, scratch only).

## What changed (indi_flight/bench/g3_checks_key2.py, tests in bench/tests/test_g3_q62_key2.py; g3_checks_key2_early_exit.py untouched)

- Default = the amended rules for runs with run.json `g3_timeline`; `--pre-q62` (CLI) / `pre_q62=True` (analyse, load_run) = the old rules.
  Runs without g3_timeline and early-exit runs (items 2-5 NOT REACHED) are unchanged. The early-exit wrapper forwards `--pre-q62` to
  key 2 for normal draws. With `--pre-q62` the output JSON is byte-identical to the original key 2 on all 7 sanity draws (cmp, see below).
- T1: new `osc_rates_q62()`. Window W = [event_t0, g3_timeline.hold_end]; stack indi also capped at the first `vehicle_status.nav_state`
  change after t_a (nav_state 23 segment end). Only truth samples with t_a <= t <= t_b enter. Detector, 3 s nav skip, fault/gust step
  skips, limits unchanged. The position limit cycle, item 1, items 3-6, chatter are unchanged.
- T3: grid origin = first truth sample of W (so at or after t_a); resampling at 1/median(dt) (800 Hz here); window k = [t_k, t_k+4 s),
  t_k = origin + k s, while t_k + 4 <= last sample of W. Airborne height no longer enters item 2 (still in item 1 / chatter / old flag).
  `psd_windows` now rounds n and step to integers (`int(round())`, identical at 800 Hz) and has a `step_tol` argument (0 = old).
- T2: `recovery()` for stack indi, position mode (not pre-q62): the tilt-vs-q_d term is dropped from the part A band and from B.
  B = position error <= 0.3 m on every valid (finite) sample of [te+5, te+10] (no valid sample = fail) AND truth-tilt settledness
  max |tilt - mean tilt| <= 3 deg over the same window. Position reference unchanged (key 2 Q33 static hover setpoint = median of
  trajectory_setpoint over the event hover). Checked on draws 10, 26, 75: the time-matched interpolated reference gives the same B
  position maximum (0.056, 0.151, 0.072 m), so the SPEC wording and the key-2 reference agree here.
  Truth stamps: `timestamp_sample` if logged, else `timestamp` (new mode only; equal on the sanity logs).
- New JSON fields. item2_oscillation: `window_rule`, `window_s` (key-2 clock = run.json t_us*1e-6), `window_ulog_s` (minus ulog
  start_timestamp), `nav_cap_s`, `grid_origin_s`, `n_windows`, `fs_hz`, `n_samples`, `ulog_start_s`, `stack`, `lines` (per axis: sustained,
  line_hz, line_start_s, max_ratio, max_rms_dps, n_flagged_windows) and `rates[a].line_hz/line_start_s/flagged_windows`.
  item5 per event: `pass_a`, `pass_b`, `b_max_pos_err_m`, `b_truth_tilt_max_deg`, `b_truth_tilt_mean_deg`, `b_tilt_dev_max_deg`,
  `q62_indi_rule`, and for the indi rule `b_tilt_settled`, `pass_a_with_qd`, `t_back_with_qd_s`, `a_changed_by_dropping_qd`
  (A verdict under the new band differs from A under the old band). Truth-tilt fields are reported for PID too (not gated).
- Break-check hooks (env `KEY2_BREAK`): `t1` (airborne span enters item 2), `t3` (grid phase 0.75 s late), `t2` (tilt vs q_d kept),
  `t2settle` (settledness off), `notol` (strict step-start containment, variant only).

## SPEC readings where the text was ambiguous

1. First window and the step start. T3 puts the origin at the first truth sample at or after t_a, which can be up to one sample (1.25 ms)
   after t_a; strict containment `ta <= t_step < ta + 4` then does not hold the step start. SPEC's consequence says the first window
   "holds the fault step start t_a and is skipped". Reading used: a step start up to one sample period before a window start counts as
   held (`step_tol = 1/fs`, new rule only). Same tolerance for the gust step and its windows. Effect on the sanity draws: up to 2 extra skipped
   windows (k = 0 and the one starting at gust time) on draws 26, 75, PID 10, PID 21, none had flagged_if_unskipped true, no verdict
   changes (`KEY2_BREAK=notol` gives the strict variant, all verdicts equal). Strict containment is also float-fragile when the origin equals
   t_a to rounding.
2. "3 s nav_state skip applied inside W": implemented as the old skip intervals (every nav change in the log, not only those in W)
   evaluated on the windows of W. A nav change shortly before t_a would skip into W. No such case in the sanity draws.
3. Stack missing in run.json: treated as non-indi (no nav cap, T2 off). B150 and PID60 runs carry `stack`.
4. T2 for stack indi in attitude (stick) mode: no position reference exists, so SPEC's "when a position reference exists" is read as
   position mode only; attitude mode keeps the old tilt-vs-q_d rule (not exercised by the sanity draws).
5. "Truth covers [e+5, e+10]": fail closed if the flight ends before e+10 (as before); samples with NaN position error are excluded in
   B, but the old fail-closed rule (< 50 % valid samples in the 10 s window) is kept.
6. Part A for indi: "back in band" = position <= 0.3 m only; the existing re-excursion rule (position > 0.3 m) is already position only.

## Tests

`bench/tests/test_g3_q62_key2.py` (15 tests, new file in the style of test_g3_q33_key2.py / test_g3_q34_key2.py; no existing key-2 test
file was edited). Command: `PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /usr/bin/python3 -m pytest <files> -q`.
All key-2 test files together: 70 passed (55 pre-existing + 15 new); `g3_checks_key2.py --self-test` 17 PASS.

| rule | tests | break-check (KEY2_BREAK=) | tests failing under the break |
|---|---|---|---|
| T1 | takeoff burst, burst after hold end, burst in window + fields, nav cap indi vs pid, nav skip inside W | t1 | 5 (all four T1 window tests, plus origin test) |
| T3 | 3 s burst decided by grid phase (both directions), origin at first sample >= t_a + first window skipped, airborne height not used | t3 | 4 (grid phase, origin, airborne height, fields) |
| T2 | steady lean passes for indi / fails for PID, old and no-stack; unsettled tilt; settledness limit about mean; position term kept; part A band + a_changed; PID/attitude unchanged; --pre-q62 fields | t2 | 5 |
| T2 settledness | unsettled tilt, limit about mean | t2settle | 2 |

Each break was applied once, the listed tests failed, and the break was removed (all 15 pass without KEY2_BREAK).

## Sanity on real logs (B150 draws 10, 26, 75 INDI; 21 added for B150; PID60 draws 10, 21, 26)

Logs decompressed to /tmp/p96k2/z, staged as dirs with flight.ulg + run.json symlinks (g3p6_final_score.sh scheme); key 2 through
g3_checks_key2_early_exit.py with `--wind`/`--sag` from run.json, key 1 as g3_checks_early_exit.py ... --skip-nav-change (black box), both
with and without `--pre-q62`. Times in ulog s.

Pre-q62 reproduction: key 2 `--pre-q62` output is byte-identical to the original code's output (original copy run from /tmp/p96k2/orig_bench)
on all 7 draws.

| draw | key | item-2 window (ulog s) | grid origin | n win | p / q / r sustained | lines (Hz) | item 2 | item 5 A / B / B pos max / tilt max / dev | overall new | overall pre-q62 |
|---|---|---|---|---|---|---|---|---|---|---|
| B150 10 (indi) | 2 | 45.1137 - 120.9437 | 45.1137 | 72 | T / F / F | p 2.0 | FAIL | T / T / 0.056 / 0.519 / 0.318 | FAIL | FAIL |
| | 1 | 45.1137 - 120.9437 | 45.1137 | 72 | T / F / F | p 2.0 | FAIL | T / T / 0.056 / 0.519 / 0.318 | FAIL | PASS |
| B150 21 (indi) | 2 | 45.0487 - 120.8707 | 45.0487 | 72 | F / F / F | - | PASS | T / T / 0.090 / 0.803 / 0.429 | PASS | PASS |
| | 1 | same | same | 72 | F / F / F | - | PASS | T / T / 0.090 / 0.803 / 0.429 | PASS | PASS |
| B150 26 (indi) | 2 | 46.0592 - 121.8892 | 46.0600 | 72 | F / F / F | - | PASS | T / T / 0.151 / 3.445 / 1.889 | PASS | FAIL (item 5) |
| | 1 | same | same | 72 | F / F / F | - | PASS | T / T / 0.151 / 3.445 / 1.889 | PASS | FAIL |
| B150 75 (indi) | 2 | 44.7105 - 120.5295 | 44.7112 | 72 | F / F / F | - | PASS | T / T / 0.072 / 0.414 / 0.204 | PASS | FAIL (item 2) |
| | 1 | same | same | 72 | F / F / F | - | PASS | T / T / 0.072 / 0.414 / 0.204 | PASS | FAIL |
| PID60 10 | 2 / 1 | 44.733 - 120.556 | 44.7337 / 44.7338 | 72 | F / F / F | - | PASS | T / T / 0.055 / 0.337 / 0.108 (key 1 tilt not reported) | FAIL (item 4) | FAIL |
| PID60 21 | 2 / 1 | 44.761 - 120.591 | 44.7612 | 72 | F / F / F (q has 5 flagged windows, no 3-chain) | - | PASS | T / T / 0.057 / 0.452 / 0.204 | FAIL (item 4) | FAIL |
| PID60 26 | 2 / 1 | 45.915 - 121.745 | 45.915 | 72 | F / F / F | - | PASS | T / T / 0.049 / 0.610 / 0.344 | FAIL (item 4) | FAIL |

`a_changed_by_dropping_qd` is false on B150 10, 26, 75, 21 (pass_a_with_qd true everywhere; t_back differs only on 26: 0.001 s vs 0.153 s).
PID60 pre-q62 item 2: key 2 PASS, key 1 FAIL on draw 21 only (the known grid-phase disagreement of ITEM2_KEYS_S395; both PASS under T3).
Draw 10 item 2: FAIL in both keys under the new rule: p axis 2.0 Hz line, 3 consecutive windows from 49.1 ulog s (line rms 18.9 dps,
inside the event hover before the gust), unaffected by T1 (inside W); the 2.0 Hz line sits at the lower band edge (bin 8 of 0.25 Hz).
Draw 26 item 5 passes via the settled steady lean (tilt 3.4 deg max, deviation 1.9 deg). Draw 75 item 2 group C no longer flagged.

## Agreement verdict

Keys agree on every draw for: item-2 window start/end (to 0.1 ms), grid origin (to 0.1 ms), number of windows (72), per-axis sustained
verdicts, line frequency and flagged-window counts, item-5 A, B, B position max, truth tilt max, deviation, items 1, 3, 4, 6 and overall,
new and `--pre-q62` alike. Disagreements:
- Skipped-window list only (no verdict effect): on draws 26, 75, PID 10, PID 21 (first sample >= t_a lies 0.1-1 ms after t_a) key 2 also
  skips the window starting at the origin (holding t_a within one sample) and the one starting at gust time; key 1 does not (4 skipped
  windows against key 2's 5-6). On PID 26 key 1 lacks only window 0 although origin == t_a to 0.1 ms (rounding), key 2 lists it. This is SPEC
  reading 1; strict containment (`KEY2_BREAK=notol`) gives key 1's lists on the draws with origin after t_a. None of the extra windows was
  flagged_if_unskipped. SPEC says window 0 is skipped in both keys, so key 1 deviates from that sentence on these 5 draws, unless the intended
  rule is strict containment. No change to the key-2 code was made after the comparison.
- Cosmetic: key 1 does not report truth-tilt numbers for PID; max line rms agrees to 0.01 dps (e.g. 2.275 vs 2.27, 7.99 vs 7.98), not investigated.

## Not verified

- Behaviour on early-exit draws (unchanged code path, not run), on draws with a nav_state change after event_t0 earlier than hold end (none in
  the 7 draws: nav cap 136.7 s > hold end), on indi attitude-mode draws, and on the rest of B150/PID60 (only draws 10, 21, 26, 75 scored).
- The `.zst` decompressed copies live in /tmp/p96k2/z (about 1.4 GB); delete when done.
