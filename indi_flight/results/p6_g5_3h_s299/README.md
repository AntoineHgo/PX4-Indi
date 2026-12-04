# P6 G5.3 hold in wind, INDI flight mode, 3 seeds (S299)
Row: MODE_GATE_AMENDMENTS.md "G5.3 hold in wind" (enter INDI at hover, constant setpoint, same wind and limits) and "Stack and validity". v1 limit: hold RMS <= 0.3 m (GATES.md G5.3 exact test, S139).

## Setup
- Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt), quad5in, nominal plant SIM_GZ_GPS_DLY 110 / SENS_GNSS0_DELAY 110, MC_INDI_EN 1, MC_INDI_W_MAX 2700, speed factor 1, seed = Gazebo seed 1/2/3.
- `drive.py` (from p6_g5_n3_s297/drive.py): take-off 3 m, POSCTL 20 s, DO_SET_MODE INDI (nav_state 23), schedule `0 anchor nav_state=23` + `500000 sp_hold` (constant trajectory_setpoint = entry point), wind 2.0 s after entry, window 28 s, POSCTL, land. Writes run.json (`disturbance.onset_us`) and copies the post-logger-restart ulg to flight.ulg.
- Wind = v1 mechanism unchanged: `bench/disturbance.py --profile gust_x --wind-steady 5 --wind-peak 8 --wind-dir 0` (same call as run_scenario.py for scenario `hold_wind`: 2 s ramp, 10 s hold, 1 s gust, 15 s tail), spawned idle after PX4 start, trigger file = onset. CdA 0.012 m^2 is the repo's assumed value (not measured). v1 differs only in the vehicle mode.
- Scorers: `bench/g53_hold_check.py` (key 1) and `bench/g53_hold_key2.py` (key 2), both with the new optional `--nav-state 23`. Validity extras: `validity.py` (MC_INDI_EN, indi_control_status rows, truth rate, wind force vs analytic).

## Scorer diff (needs a second key before gate use)
Only the accepted nav_state was hard-coded (4). Added optional argument, default 4 = old behaviour:
- g53_hold_check.py: `evaluate(t0, nav, pos, nav_state=4)`, `check(d, nav_state=4)`, CLI `[--nav-state N] RUN_DIR...`; the `== [4]` test, the invalid_reason text and the hold-edge search use `nav_state`.
- g53_hold_key2.py: `run(run_dir, nav_hold=NAV_HOLD)`, CLI leading `--nav-state N`; the all-equal test and first-edge diagnostic use it.
- New self-test bench/tests/test_g53_hold_check.py (no self-test existed for this scorer): old default cases pass/fail/refuse nav 23, new argument accepts 23, mixed 4/23 window INVALID. `git diff bench/g53_hold_check.py bench/g53_hold_key2.py` shows the exact diff. The self-test was not run on the pre-change code beyond the default cases (none existed); key 2 has no self-test (its change is the 3 lines above, exercised by the runs).

## Results (limit hold RMS <= 0.3 m over [onset, onset+28 s], reference = truth mean 1 s before onset)
| seed | validity | RMS m | max m | key 1 | key 2 | verdict |
|---|---|---|---|---|---|---|
| 1 | valid: nav [23] whole window, MC_INDI_EN 1, 2800 indi_control_status rows, truth 679 Hz | 0.0562 | 0.0931 | PASS | PASS (0.0562/0.0931) | PASS |
| 2 | valid, 2800 rows, truth 693 Hz | 0.0526 | 0.0879 | PASS | PASS | PASS |
| 3 | valid, 2800 rows, truth 683 Hz | 0.0479 | 0.0854 | PASS | PASS | PASS |
INVALID / NOT-COMPUTED: none. No limit failure, so no PID reference flown. Wind applied as intended: disturbance.csv fx mean 0.1837 N during the steady phase (analytic 5 m/s 0.1838 N), peak 0.464-0.466 N (analytic 8 m/s 0.470 N), 0 vel-None ticks. Score files: score_key1.txt, s<N>/g53_hold_check.json, key2_g53_hold.txt, s<N>/validity.json.

## Not verified
- Margin is large (RMS about 0.05 m vs 0.3 m); one wind direction (+x), CdA assumed, GPS delay nominal only. Driver ran to OK on all seeds, landed and disarmed.
- Key 2 and the scorer change have not had a second reviewer.

## Reproduce (repo root)
    indi_flight/bench/run_wt_control.sh -n s299_g53h_<N> -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_3h_s299/drive.py 1 s<N> <N>   # N = 1,2,3
    cd indi_flight/results/p6_g5_3h_s299 && python3 ../../bench/g53_hold_check.py --nav-state 23 s1 s2 s3 && python3 ../../bench/g53_hold_key2.py --nav-state 23 s1 s2 s3 && python3 validity.py s1 s2 s3
    python3 indi_flight/bench/tests/test_g53_hold_check.py
