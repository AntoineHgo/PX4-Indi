# N1 / N4 edge scorer, key 1 (S290)

Files: `indi_flight/bench/n1n4_edges.py`, `indi_flight/bench/tests/test_n1n4_edges.py`. Real-log output: `n1n4_s287.md` (rows), `n1n4_s287.json` (all values) in this directory.
Run: `python3 indi_flight/bench/n1n4_edges.py LOG.ulg... [--mode-id N] [--hover X] [--grace-ms T] [--md] [--out F.json]`; one JSON line per edge (or `--md` row), a summary line per log, `{"overall": ...}`. Exit 0 PASS, 1 FAIL, 2 nothing scored.

## Design choices
- Mode id: the `vehicle_status.nav_state` value held at the `indi_control_status.mode_active` true samples (most common value, warning if several). `--mode-id` overrides. hole_report.py takes it from a CLI default of 23 instead; S287 `ana2.py` hard-codes 23.
- Edge = nav_state change to (entry, N1) or from (exit, N4) that id, at the `vehicle_status.timestamp` of the new value. Scored only if a `mode_active` sample lies within 1 s after (entry) / before (exit); the disarm fallback 18 -> 23 at the end of the S287 flights is listed as "skipped", not scored.
- Collective thrust = mean of `actuator_motors` control[0..3] (the only thrust signal on both sides of an edge: `vehicle_thrust_setpoint` is silent while the module flies). Step = |mean over [e, e+0.1] - mean over [e-0.1, e]| (g57 windows), no zero-order hold, NOT-COMPUTED if either window has < 3 samples.
- Hover reference = `MPC_THR_HOVER` from the log parameters (G5.4 / g59d convention, 0.137 here), not the pre-edge mean; `--hover` overrides. Limits: 10 % entry (G5.4), 20 % exit (G5.7).
- Altitude and tilt from simulator ground truth (`vehicle_local_position_groundtruth`, `vehicle_attitude_groundtruth`, time = `timestamp_sample` if present, as g57_check `_t`); falls back to the estimate and records `"source": "estimate"`.
- Dip = max(0, mean h over [e-0.1, e) - min h over [e, e+1.0]) <= 0.3 m. Differs from g59d only in the reference (pre-edge, so a step exactly at the edge is not hidden; the self-test found this).
- Tilt jump = max angle between the truth body z axis and its mean over [e-0.1, e), over samples in [e, e+0.3], <= 5 deg. The [e+0.3, e+1.0] value is reported (`tilt_later_deg`), not gated, because G5.7's gated window compares with an attitude setpoint that the module does not publish.
- LOC (N1) = truth tilt >= 80 deg, or h < 0.2 m when airborne (h > 0.5 m) at the edge, over [e, min(e+5 s, next nav_state edge, log end)].
- N4 silence, two checks, both must hold: (a) 0 `indi_control_status` samples with `outputs_published` true and timestamp > e + grace (grace default 0; the module sees the nav_state change before it publishes anything in its next cycle, `McIndiControl.cpp` lines 534-541, 578); (b) motor proxy, see next section.
- Verdict per edge: all criteria pass = PASS, any fail = FAIL, a criterion without data = NOT-COMPUTED; overall FAIL beats NOT-COMPUTED beats PASS.

## Module vs control_allocator actuator_motors: what I used
Not separable in the log. Both publish `actuator_motors` instance 0 (`McIndiControl.hpp:158`, `ControlAllocator.hpp:214`), same fields; the module fills control[4..11] with NAN and so does the allocator log (control[4]=NAN in both windows), `reversible_flags` is 0 in both, `timestamp_sample` is the same gyro stamp. The module publishes only while `vehicle_control_mode.flag_control_allocation_enabled` is false (`McIndiControl.cpp:439`), and only while `_cycle_running`. So: status `outputs_published` (= `!flag_control_allocation_enabled`, line 466) is the direct check (a); for (b) the proxy is the `actuator_motors` rate over [e+0.05, e+1.05] against the log's nominal rate (median 1/dt, 800 Hz): ratio <= 1.10 and 0 intervals < 0.5 nominal. A second publisher doubles the rate; a logger gap lowers it and does not fail. Limit of the proxy: a module that publishes exactly in the allocator's gaps is not seen; a module that keeps publishing but with the allocator stopped (rate 1.0) is seen only by check (a) if status continues.

## Self-test
`python3 indi_flight/bench/tests/test_n1n4_edges.py`: 20 tests ok (pytest is not installed here, the file is plain asserts and pytest-compatible). Synthetic run: hover 0.137, motors 800 Hz, truth 700 Hz, status 100 Hz. Known answers and a failing case for each criterion: entry thrust 9 % pass / 12 % fail (also: 12 % passes at exit), dip 0.25 m pass / 0.40 m fail (and a dip after 1 s ignored), tilt 4.5 pass / 7.0 fail, LOC (85 deg) fail; exit status samples after the edge fail (and `--grace` removes them), second publisher fail via rate (ratio > 1.4), 10 ms motor gap is not a second publisher, exit thrust 18 % pass / 25 % fail, exit tilt 4.0 pass / 6.5 fail; mode id 31 detected, disarm-fallback edge skipped, no INDI status / missing hover / too few motor samples give NOT-COMPUTED (never PASS), CLI exit codes 0 / 1 / 2.

## Real S287 logs (hover edges, truth source, mode id 23 detected, hover 0.137)
| log | edge | thrust step % hover | tilt jump deg | dip m | LOC | exit: status after / motor rate ratio | verdict |
|---|---|---|---|---|---|---|---|
| flight/02_56_43 | N1 4>23 @62.147 | 0.048 | 0.473 | 0.0006 | no | | PASS |
| flight/02_56_43 | N4 23>18 (land) @97.137 | 6.28 | 0.107 | (0.45 descent, not gated) | | 0 / 1.000 | PASS |
| flight2/03_01_25 | N1 2>23 @61.754 | 0.306 | 0.506 | 0.0005 | no | | PASS |
| flight2/03_01_25 | N4 23>2 @86.754 | 1.26 | 0.298 | | | 0 / 1.000 | PASS |
| flight2_s4/03_05_40 | N1 2>23 @61.961 | 0.297 | 0.063 | 0.0 | no | | PASS |
| flight2_s4/03_05_40 | N4 23>2 @86.921 | 2.64 | 0.464 | | | 0 / 1.000 | PASS |
| 03_03_36 (top level) | N1 2>23 @61.701 | 0.732 | 0.594 | 0.0019 | no | | PASS |
| 03_03_36 (top level) | N4 23>2 @86.671 | 2.93 | 0.365 | | | 0 / 1.000 | PASS |
Overall PASS, exit code 0. Truth speed at every edge 0.00-0.03 m/s (hover only). The short 0.7-2.3 s logs (`02_56_41`, `03_01_23`, `03_05_38`, `03_03_34`) have no INDI edge: NOT-COMPUTED (exit 2 if passed on the command line).

Comparison with the README of the first flight (entry 0.3 % thrust, 0.27 deg, 0.011 m): flight 1 gives 0.048 %, 0.47 deg, 0.0006 m, all well inside the limits and the same order or smaller, but not the same numbers, because the definitions differ: README used medians of the motor mean over 0.45 s windows (vs the 0.1 s mean here), the estimated tilt magnitude (vs the angle of the truth body z axis to its pre-edge direction, which includes the roll/pitch noise of the hover, hence 0.47 > 0.27), and a height median over 1 s vs min over 3 s (vs 0.1 s pre-edge mean and 1 s window). The 0.3 % figure is close to what flights 2 and 2_s4 give here (0.31 %, 0.30 %). Exit of flight 1 is -13.5 % (median, 0.45 s windows) in the README against 6.28 % here (0.1 s windows); it is a landing command, not a hover-to-hover exit.

## Unverified
- Thrust is taken as linear in the motor command (THR_MDL_FAC 1.0 matched per the airframe comment, derive_g1.py). Not checked against the simulated thrust curve; a quadratic curve would make the real thrust step up to 2x the reported percentage.
- Nothing was tested at 3 m/s entry (the N1 spec case): no such log exists. The tilt-jump metric would flag a legitimate deceleration tilt inside [e, e+0.3] at that speed; speed at the edge is printed so that can be read.
- Check (b) is a proxy (above); a true per-source count needs a logged publisher id or a module-side counter.
- The exit tilt/thrust limits are applied to exits into land (18) as well; the exit target (`to`) is in every row.
- Real-log edge time is the `vehicle_status` log timestamp; this is the commander publish time (vehicle_status sample count per flight not checked), the module may react a few ms later.
- Run on one SITL build (pr/indi-control 746546e2fd logs); nothing from hardware.
