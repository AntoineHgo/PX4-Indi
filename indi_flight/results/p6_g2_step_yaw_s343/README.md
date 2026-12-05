# P6.G2.STEP_YAW, yaw 45 deg step on the frozen binary (S343)

Spec: GATES.md "G2-STEP" (yaw: overshoot <= 5 %, 2 % settle <= 1350 ms, every seed; truth overshoot <= 5 % also a pass condition), MODE_GATE_AMENDMENTS.md row 22 ("Yaw step in trajectory_setpoint; limits unchanged").

Binary `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 `356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2` (step_fly.sh checks the prefix 356c9d3a before every flight; re-checked after the three flights: unchanged). Shipped 4040 params, no TUNE.

## Commands
```
indi_flight/results/p6_g2_step_yaw_s343/step_fly.sh SEED        # SEED 1..3; run_wt_control.sh -t 420, ~40 s wall; raw output build/p6_g2_step_yaw_s343/step_yaw_s<seed>/
python3 indi_flight/bench/g2_step_metrics.py --sp-source trajectory_setpoint indi_flight/results/p6_g2_step_yaw_s343/g2_step_key1.json build/p6_g2_step_yaw_s343/step_yaw_s{1,2,3}   # key 1 (table in score_key1.txt)
python3 indi_flight/bench/t127_step_metrics_key.py --sp-source trajectory_setpoint build/p6_g2_step_yaw_s343/step_yaw_s<seed> indi_flight/results/p6_g2_step_yaw_s343/key2_step_yaw_s<seed>.md   # key 2
python3 indi_flight/bench/g7_defaults_diff.py --flown-ulg build/p6_g2_step_yaw_s343/step_yaw_s1/flight.ulg --allow MC_INDI_EN
python3 -c <run the 8 test functions of indi_flight/bench/tests/test_g2_step_metrics.py>   # pytest is not installed on the host; all 8 PASS
```
Driver `step_drive.py` = the STEP_RP driver with the step rows replaced and a run.json written (scenario step_yaw, t_window_start_us = anchor + 8 s, so t_on is scheduled 2 s after it).

## Step as flown (checked in trajectory_setpoint of all three logs)
Frozen-binary player rows (after the nav_state=23 anchor): `0.5 s sp 0 0 -9.9 91 deg`, `10 s sp 0 0 -9.9 136 deg`, `14 s sp 0 0 -9.9 91 deg`. So trajectory_setpoint yaw steps 91.0 -> 136.0 deg (+45.000 deg) at anchor + 10.000 s, position (0, 0, -9.9) unchanged, velocity and acceleration NaN, held 4.0 s, then back; both edges logged as applied (edges_logged_as_applied true, edge = scheduled time). Anchor = nav_state 23 (INDI mode), as in the roll/pitch runs. Vehicle heading 90.98 deg just before the step and 135.95-136.01 deg at the end of the hold; position within 0.03 m xy and 0.02 m z of the setpoint.
Why absolute rows: the frozen player's `sp_hold`/`pva` keep the captured heading and its yaw-capable row is only `sp x y z yaw` (absolute NED). Hover point differs by <= 0.07 m xy and 0.1 m z between runs, so the pre-step row commands a correction of <= 0.1 m / 0.5 deg at 0.5 s, 9.5 s before the step (settled; est-truth pre-step bias below is the stock estimator's). A first attempt with `sp_hold` as the pre-step row gave a step of 44.77 deg (heading at entry 91.23 deg, not 91.0); it was discarded and seed 1 re-flown with the absolute pre-step row (so the setpoint step is 45.000 deg and key 2's nominal-45 band matches). Not in the results below.

## Scorer conformance change (needed: yes)
The INDI mode (mc_indi_control) does not publish `vehicle_attitude_setpoint`: in the flown log the topic has no sample between anchor + 0.0 s and anchor + 19.2 s (only the stock modes before entry and after exit publish it), so both scorers failed with "no setpoint step found" on the unchanged code. Smallest change, default behaviour unchanged, no limit/window/metric rule touched:
- `indi_flight/bench/g2_step_metrics.py`: new `--sp-source trajectory_setpoint` option (default `vehicle_attitude_setpoint`); new helper `traj_yaw_deg()` (drop NaN yaw, unwrap, deg); `load_flight(path, sp_source)` and `measure_flight(path, sp_source)` take the setpoint axis from `trajectory_setpoint.yaw` (yaw step only; refuses roll/pitch). t_on, step size, return step and window then come from it through the unchanged `find_steps`/`step_metrics`.
- `indi_flight/bench/t127_step_metrics_key.py`: same option via module global `SP_SOURCE`; setpoint = finite `trajectory_setpoint.yaw` (rad -> deg, then the existing unwrap/offset code).
- `indi_flight/bench/tests/test_g2_step_metrics.py`: new `test_trajectory_yaw_source_nan_and_wrap` (synthetic 160 -> 205 deg step logged wrapped in rad, NaN gaps, 50 Hz: NaN drop, unwrap, t_on, step 45.0, pass, settle = 0.2*ln 50). Result: 8/8 pass.
Key-2 path test added by the key-2 reviewer: bench/tests/test_t127_trajectory_yaw.py (break-checked); review YAW_SCORER_KEY2.md AGREES.

## Results (frozen binary, 4040 defaults, step 45.000 deg, window 3950 ms = hold minus the 50 ms margin; limits OS <= 5 %, settle <= 1350 ms)
| seed | est OS % (k1/k2) | est settle ms (k1/k2) | truth OS % (k1/k2) | est rise 10-90 ms (k1/k2) | truth settle ms, reported (k1/k2) | est-truth pre/end deg (k1) | verdict |
|---|---|---|---|---|---|---|---|
| 1 | 0.18 / 0.18 | 1012.5 / 1012.5 | 0.00 / 0.00 | 586.8 / 588.8 | 1151.3 / 1150.0 | 0.40 / 0.83 | PASS |
| 2 | 0.20 / 0.20 | 1035.0 / 1035.0 | 0.00 / 0.00 | 587.7 / 588.8 | 2913.8 / 2916.2 | 1.10 / 0.84 | PASS |
| 3 | 0.21 / 0.21 | 998.8 / 998.8 | 0.00 / 0.00 | 587.5 / 588.8 | 1118.8 / 1120.0 | 0.33 / 0.84 | PASS |
Verdict: 3/3 PASS (all pass conditions: est OS, est settle, truth OS). Margins: settle 315-351 ms under 1350, OS <= 0.21 % against 5 %.
Key 1 and key 2 AGREE on every pass metric (OS and est settle identical, truth OS identical; rise and truth settle within 2.5 ms, one 800 Hz-grid or interpolation step). Seed 2 truth settle 2.9 s is a reported-only metric: est-truth is +0.84 deg at the end (est reads high, estimator yaw bias as in GATES.md), so truth sits at 44.2 deg, outside its 2 % band (0.9 deg) for longer in that seed; truth overshoot is 0.
Scorer outputs here: `score_key1.txt`, `g2_step_key1.json`, `key2_step_yaw_s{1,2,3}.md`.

## Flown vs shipped (G7)
`g7_defaults_diff.py --flown-ulg ... step_yaw_s1/flight.ulg --allow MC_INDI_EN`: "flown check ok", 34 MC_INDI_* params, only MC_INDI_EN 0 -> 1 (allowed). Its static part prints "G7(c) fails on 12 class (i) mismatches", stale, ignored as in G7_ALL_S340.md. Only seed 1 diffed (as asked).

## Unverified
- Seeds 1-3 differ only in the run seed passed to the harness (SIM_GZ_SEED stays 0); what the seed randomises was not inspected (same as the roll/pitch runs).
- Seed 2 truth settle (above) not analysed further; not a pass condition.
- nav_state was checked from the anchor (the player anchors on nav_state 23) and mode_active only through that anchor; the step window was not separately scanned for nav_state changes beyond the status samples near it.
- Position of the step row is absolute (0, 0, -9.9), not the captured hover point (see above); yaw coupling from the <= 0.1 m correction at 0.5 s is assumed negligible.
