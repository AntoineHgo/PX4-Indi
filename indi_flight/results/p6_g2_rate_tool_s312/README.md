# P6 G2 rate cell: torque injection profile and key-1 scorer (S312, tool only, nothing flown)

## Files
- `bench/disturbance.py` (edited, additive): profile `torque_multisine`, `make_torque_multisine`, `log_bins`, `rotate_body_to_world`; the other profiles are untouched. Its current sha (6d84aee1...) is in no `chain_freeze.sha256` (older shas are pinned by finished G3 dirs only); the orchestrator should re-pin if a new chain starts.
- `bench/g2_rate_cell.py` (new): key-1 scorer. `bench/tests/test_g2_rate_cell.py` (new): self-test. `bench/tests/test_disturbance_multisine.py`: profile list updated (still 6/8, the 2 failures predate this: `test_g2_accel_cell.lagint` missing).

## Conversion chain
d [N m, gz ENU world, `disturbance.csv` tx..tz at px4_time_s] -> NED (N=ty, E=tx, D=-tz) -> body FRD with R(q)^T, q = `vehicle_attitude` (lerped to the csv ticks) -> axis component -> d_n = d / (I_axis * G1_axis) [-]. I = base-SDF inertia from `disturbance.log` (not scaled by a run.json variant: the controller's nominal view), G1 = `MC_INDI_G1_R/P/Y` of the log. c [-] = `torque_measured + torque_increment` of `indi_control_status` (100 Hz, stamped `timestamp_sample`); v = c + d_n; L = -c/v = -G/(1+G), G = C/D per excited bin (joint least-squares phasors per period, periods 2..NP, coherence min(c, v) >= 0.8, >= 0.9 within a decade of each crossover). PM/DM/crossovers `g2_key2_outer_s164.margins`; GM per Q13 A (`g2_plateau_key2_s175.analyse`: classic, plateau, gain reduction, worst >= 6 dB). DM limit 2/rate + `--latency-ms`.
Rotation choice: the injector rotates the body torque to the world with the current gz pose at every tick (so the torque is body-axis even when yawed) and logs the applied WORLD torque; the scorer rotates it back with the logged attitude (exact, independent of the injector's pose lag).

## Fly one cell (later driver)
Same start as `p6_g2_accel_s297/drive.py` (injector idle until the onset trigger):
`python3 indi_flight/bench/disturbance.py --profile torque_multisine --out OUT --model quad5in_0 --tq-axis roll|pitch|yaw [--Tp 10 --np 3 --tq-amp 0.003 --fmin 1 --fmax 40] --stop-after 5`
Score: `python3 indi_flight/bench/g2_rate_cell.py OUT --axis roll --rate-hz 800|400|267 [--latency-ms L --out-json F]` (reads `flight.ulg` or the single `*.ulg`, `disturbance.csv`, `disturbance.log`, `disturbance_summary.json` for Tp/np). Exit 0 PASS, 1 FAIL, 2 INVALID; last stdout line is JSON. Log needs `indi_control_status` (full 100 Hz), `vehicle_attitude`, `vehicle_status`, `vehicle_land_detected`. Hole reporter runs on the whole log and is reported (`--no-holes` skips); the cell's own rule is the c-gap check.

## Self-test (`python3 indi_flight/bench/tests/test_g2_rate_cell.py`: 11/11)
Known loop L(z) = z^-5 Ts K (Ts/tau)/((z-1)(z-1+Ts/tau)) at 800 Hz, d = the real injector profile rotated by a yawed (70 deg), moving attitude, c sampled at 100 Hz: PM 58.34 vs 58.34 true, GM 17.5 vs 18.0, DM 64.56 vs 64.50 ms, |L| error < 2 % where |L| > 0.1 (noise floor above ~20 Hz). 50 ms delay variant: PM 18.7 vs 18.8, valid FAIL. Roll/pitch/yaw, 800/267 Hz, DM latency flip, c-source cross-check, INVALID cases (nav_state leaves 23, 100 ms status gap, wrong axis, 25 Hz status, saturation, NP < 3), main() exit codes 0/1/2. Profile equals `margins_est.log_bins` + `multisine` x I G1. Mutations killed: L sign, no rotation, c without increment.

## Unverified / for the owner
- Band is 1..40 Hz, not v1's 1..60: the status is a plain 100 Hz sample (Nyquist 50). Amplitude default 0.003 per sine (v1 ident value; the v1 freeze used 0.001; hover c noise is about 0.013 rms), so the two-amplitude linearity pre-test is still to be run.
- d scale rests on G1 x base inertia equalling the real N m per unit torque of the allocator: not checked on a flight (diagnostic `|c/d|` at 1 Hz is printed; `--g1`/`--inertia` override).
- c = torque_measured + torque_increment is assumed to be the module setpoint. With d entering after the actuator, the series-injection signal is the actuator output (torque_measured); the scorer reports that variant as a cross-check (`--c-source measured`). Not flown, so the difference is unknown.
- `timestamp_sample` vs publish stamp: accel cell uses publish; the rate cell defaults to the sample stamp (`--c-time publish` available).
- Injector not run in gz (no sim allowed): the pose-orientation read and rotation are covered by the self-test arithmetic only.
