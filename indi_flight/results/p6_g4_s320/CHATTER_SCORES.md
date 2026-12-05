| Run | profile | seed | mode | window (s, log time) | key1 worst line (flag) | key2 worst line (flagged motors) | threshold | verdict (strict, 33.3 Hz counts) | flagged freq (key1) | verdict excl. 33.3 Hz | key1-key2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cruise_harsh_s1 | harsh | s1 | cruise | 48.133,92.672 | 33.3 Hz, RMS 6.90e-04, flagged=yes | 33.25 Hz, RMS 0.000679, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.3-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_harsh_s2 | harsh | s2 | cruise | 51.107,95.657 | 33.3 Hz, RMS 7.33e-04, flagged=yes | 33.25 Hz, RMS 0.000757, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 32.8-33.5 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_harsh_s3 | harsh | s3 | cruise | 48.457,92.737 | 33.3 Hz, RMS 7.11e-04, flagged=yes | 33.25 Hz, RMS 0.000679, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.3-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_quiet_s1 | quiet | s1 | cruise | 47.989,92.639 | 33.3 Hz, RMS 7.92e-04, flagged=yes | 33.25 Hz, RMS 0.000813, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.0-33.5 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_quiet_s2 | quiet | s2 | cruise | 48.064,92.664 | 33.3 Hz, RMS 8.07e-04, flagged=yes | 33.25 Hz, RMS 0.000806, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.3-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_quiet_s3 | quiet | s3 | cruise | 48.244,92.734 | 33.3 Hz, RMS 8.03e-04, flagged=yes | 33.25 Hz, RMS 0.000799, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.3-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_typical_s1 | typical | s1 | cruise | 48.034,92.594 | 33.3 Hz, RMS 7.36e-04, flagged=yes | 33.25 Hz, RMS 0.000775, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.3-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_typical_s2 | typical | s2 | cruise | 48.700,92.730 | 33.3 Hz, RMS 7.95e-04, flagged=yes | 33.25 Hz, RMS 0.000807, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 33.0-33.5 Hz | PASS (flagged 33.x Hz only) | agree |
| cruise_typical_s3 | typical | s3 | cruise | 48.126,91.806 | 33.3 Hz, RMS 7.50e-04, flagged=yes | 33.25 Hz, RMS 0.000787, motors m0,m1,m2,m3 | RMS >= 5e-4, ratio > 20, >=3 windows | FAIL | 32.8-33.3 Hz | PASS (flagged 33.x Hz only) | agree |
| hover_harsh_s1 | harsh | s1 | hover | 48.280,116.950 | 32.0 Hz, RMS 1.13e-04, flagged=no | 70.0 Hz, RMS 9.91e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_harsh_s2 | harsh | s2 | hover | 48.232,117.082 | 31.5 Hz, RMS 1.04e-04, flagged=no | 70.0 Hz, RMS 9.91e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_harsh_s3 | harsh | s3 | hover | 48.496,117.196 | 32.0 Hz, RMS 1.12e-04, flagged=no | 70.0 Hz, RMS 9.65e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_quiet_s1 | quiet | s1 | hover | 48.343,117.112 | 21.3 Hz, RMS 3.85e-05, flagged=no | 32.5 Hz, RMS 9.91e-06, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_quiet_s2 | quiet | s2 | hover | 47.925,116.056 | 20.5 Hz, RMS 2.89e-05, flagged=no | 20.0 Hz, RMS 2.24e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_quiet_s3 | quiet | s3 | hover | 47.847,116.037 | 20.3 Hz, RMS 2.42e-05, flagged=no | 20.5 Hz, RMS 1.83e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_typical_s1 | typical | s1 | hover | 48.560,117.065 | 20.0 Hz, RMS 1.17e-04, flagged=no | 70.0 Hz, RMS 4.04e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_typical_s2 | typical | s2 | hover | 48.124,117.124 | 20.0 Hz, RMS 1.14e-04, flagged=no | 70.0 Hz, RMS 4.1e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |
| hover_typical_s3 | typical | s3 | hover | 48.439,117.109 | 20.0 Hz, RMS 1.22e-04, flagged=no | 70.0 Hz, RMS 3.66e-05, motors - | RMS >= 5e-4, ratio > 20, >=3 windows | PASS | - | PASS | agree |

## PID guard (whole flight, no window)

| Run | key1 | key2 | threshold | verdict |
|---|---|---|---|---|
| pid_guard_cruise_harsh_s1 (`indi_flight/results/p6_g4_pretest_s319/cruise_harsh_s1_pid/flight.ulg`) | worst 20.3 Hz RMS 5.82e-04 (ratio 24), flagged windows: 33.3 Hz (5.1e-4, 5.0e-4) and 20.0-20.3 Hz (5.8e-4); sustained flag = no | worst 20.25 Hz RMS 5.72e-04 (ratio 27), chatter motors none | RMS >= 5e-4, ratio > 20, >=3 windows | no sustained chatter on either key; 33.3 Hz line also in PID (see LINE33_PID_S322.md) |

The PID guard's 20 Hz line reaches RMS 5.8e-4 without 3 consecutive windows, so neither key flags it. It is close to the 5e-4 threshold.

## Verdict

- Strict (GATES G4 chatter, 33.3 Hz counted): key1 PASS 9/18, key2 PASS 9/18. The 9 cruise logs FAIL on both keys, all on the 33.3 Hz line. The 9 hover logs PASS.
- Excluding the 33.3 Hz driver line: key1 PASS 18/18 (its flagged windows in cruise are all 32.8-33.5 Hz). Key2 does not report per-window frequency, so its 33.3 Hz exclusion is unverified (its worst line is 33.25 Hz in all 9 cruise logs).
- Key1 and key2 agree on all 18 logs (flagged vs not flagged), and on the PID guard.

## Commands

Python used: `indi_interval/.venv/bin/python` with `PYTHONPATH=<scratchpad>/pyl`, where `<scratchpad>/pyl/pyulog` is a symlink to `/home/ahugo/.local/lib/python3.12/site-packages/pyulog`. The venv has scipy but no pyulog; the system python3 has pyulog but no scipy. Neither had both.

Run dirs: `indi_flight/results/p6_g4_s320/chatter_runs/NAME/` with `flight.ulg` and `run.json` symlinked to `build/p6_g4_s320/NAME.{ulg,run.json}` (PID guard: symlinks into `results/p6_g4_pretest_s319/cruise_harsh_s1_pid/`).

Windows: `<scratchpad>/win.py` (pyulog one-liner over vehicle_status, nav_state 23 = INDI, entry = first 23 edge, end = next leave-23 edge or last sample). Raw output in `chatter/windows_raw.txt`. Entries match `SCORES.md` t_entry (e.g. hover_quiet_s1 48.343).

Per log:
    PYTHONPATH=<scratchpad>/pyl indi_interval/.venv/bin/python indi_flight/bench/g4_chatter_skip_key1.py --indi-window START,END --entry-skip-s 3.0 chatter/key1_NAME.md chatter_runs/NAME
    PYTHONPATH=<scratchpad>/pyl indi_interval/.venv/bin/python indi_flight/bench/g4_chatter_skip_key2.py --indi-window START,END --entry-skip-s 3.0 chatter_runs/NAME > chatter/key2_NAME.json
PID guard: same commands without `--indi-window`.

Outputs: `chatter/key1_NAME.md`, `chatter/key1_NAME.stdout`, `chatter/key2_NAME.json`, `chatter/key2_NAME.err` (all err files empty, all rc=0). Table generator: `<scratchpad>/mk.py`. No Docker, no script or firmware edits.

## Notes

- Both scorers ran on the host (their docs suggest docker for key1 and the venv for key2). The host run was the only run.
- The key1 flag column is the sustained-detector result after skip. Key2's `chatter` field is the flagged motor list (m0-m3).
