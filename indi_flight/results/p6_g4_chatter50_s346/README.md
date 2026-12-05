# S346 G4 chatter probe: setpoint stream rate 33 Hz vs 50 Hz (owner directive 2026-12-05 evening, item 5)

Verdict unchanged (P6.G4.CHATTER FAILED, written as in SCORES_G2_G4.md). One flight per cell, cruise typical, seed 2, single seed: indications, no spread known. No firmware change, nothing committed.

## What was flown
- Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 prefix 356c9d3a (chain.sh refuses otherwise; sha 356c9d3af351 verified), same as the frozen cells.
- Stream rate: `INDI_SP_PERIOD` (env, exists in bench/run_scenario.py since S178) = 0.02 s, plus `sim.sp_grid = True` (fixed sim-time grid). Default (no grid, period 0.02) lands on every 3rd ~15 ms sim tick = ~33 Hz; the grid gives 50 Hz average (jittered, ticks are ~15 ms). Bench files untouched: the only change is a copy of results/p6_g4_pretest_s319/drive.py as drive.py here, 2 lines: `S346_MODE` env (indi|pid; PID = MC_INDI_EN 0 + stock OFFBOARD, nav_state 14) and `S346_GRID` env (sets sim.sp_grid); run.json records sp_period and sp_grid. bench/ is not pinned by a chain_freeze for these files and was not edited.
- Same params/noise as frozen G4 (drive.py: GPS dly 110, GNSS dly 110, imu-noise-scale 4.0, vib-acc 10, vib-gyr 0, ACT params of the binary), lemniscate 4 laps.
- Commands (repo root): `indi_flight/results/p6_g4_chatter50_s346/chain.sh` (3 serial flights, each `run_wt_control.sh -t 420`, outer timeout 510 s): `drive.py cruise typical 2 NAME` with env S346_MODE/S346_GRID/INDI_SP_PERIOD=0.02. Raw logs flat in build/p6_g4_chatter50_s346/{indi_sp50,pid_sp50,pid_sp33}.ulg (copies also in each flight folder here). All three exit_status ok.
- Scoring: `score.sh` = same call as score_g2_g4_s340.sh: `g4_chatter_skip_key1.py --indi-window START,END --entry-skip-s 3.0` (window = first nav_state edge, 23 INDI / 14 PID offboard). Supplementary `spec.py` (output spec.txt): Welch amplitude of the motor collective at 33.3 and 50 Hz, not a verdict scorer.

## Results (key 1 worst non-skipped line | collective Welch RMS from spec.py)
| stack | stream | key-1 line Hz | level | sustained / flagged | coll. @33.3 Hz | coll. @50 Hz | source |
|---|---|---|---|---|---|---|---|
| INDI | ~33 Hz (frozen) | 33.3 | 7.91e-04 | CHATTER, 54.0-85.0 s | 5.80e-04 | 3.2e-05 | frozen g4_cruise_typical_s2 |
| INDI | 50 Hz | 39.0 | 4.68e-04 (x550) | no (0 windows) | 8.4e-05 | 2.68e-04 | indi_sp50 |
| PID | ~33 Hz (control, flown now) | 33.3 | 4.96e-04 (x3723) | no (0 windows) | 3.64e-04 | 8.8e-06 | pid_sp33 |
| PID | 50 Hz | 88.8 | 4.78e-04 | no (0 windows) | 2.55e-04 | 1.9e-05 | pid_sp50 |
Frozen PID reference (harsh s1, 33 Hz stream, CHATTER_SCORES.md): 20.3 Hz 5.8e-04; PID cruise 33 Hz line 5.0-5.1e-4 as in the directive, matches pid_sp33 (4.96e-4).

## Reading
For INDI the 33.3 Hz line is gone at a 50 Hz stream (collective 5.8e-4 -> 8e-5) and a 50 Hz component appears (2.7e-4, from 3e-5), so the line does move with the stream: cause = setpoint stream passed through, not a fixed plant/controller frequency. It is weaker (2.7e-4 collective, not flagged; key-1 worst is a 39 Hz line at 4.7e-4, not at 50 Hz, so the key-1 table alone does not show the move; the 50 Hz evidence is the spec.py band). The PID control shows the same 33 Hz line at the default stream and loses it at 50 Hz without a 50 Hz line appearing (PID path attenuates it), so the PID 33 Hz value is also stream-linked.

Unverified: single seed/flight per cell; 50 Hz is a jittered grid (15 ms ticks), not an exact 20 ms period; the 39 Hz INDI line (and PID 88.8 / 16.8 Hz) were not traced; spec.py bands (+-0.7 Hz, collective only) are my own supplementary measure.
