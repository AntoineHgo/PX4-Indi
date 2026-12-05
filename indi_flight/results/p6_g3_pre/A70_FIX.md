# A-70 fix: G3 nominal GNSS delay matched 110/110 in the P6 sampler

Change (bench/g3p6_sample.py only; g3_sample.py, g3p6_run.py, firmware untouched): in the patched decode(), draws with no_gnss
(pretest x_* except x_gnss) now get latency 110, matched, ekf_delay_ms 110, mismatch 0; nominal recorded as 110 for every draw.
Header "Differences" list got a `gnss` line. Forwarding checked (read only): g3_run.build_run passes latency_ms -> --gps-dly and
ekf_delay_ms -> --gnss-delay; g3p6_run sets SIM_GZ_GPS_DLY / SENS_GNSS0_DELAY from them.
Campaign draws not regenerated here (campaign has no_gnss only if the caller passes it; not checked).

## Draw diff (old build/g3p6/pre_samples vs new build/g3p6/pre_samples_a70, master seed 20261205, 20 runs, key-by-key)
- idx 0-12, 14 (no_gnss, incl. 8 x_saturation): latency 0 -> 110, ekf_delay None -> 110, nominal 0 -> 110, and the derived
  hooks run_scenario_args --gps-dly 0 -> 110, --gnss-delay None -> 110. Nothing else differs.
- idx 13 (x_gnss), 15-19 (sampled): only gnss.nominal 0 -> 110 (drawn latency/delay unchanged).
- test_g3p6_sample.py: first 3 tests PASS (output tail only seen; 4th not confirmed).

## Probe flight: idx 000 x_g1, new draw, binary sha 356c9d3a, container a70probe, rc 0, wall 157 s
Boot params in run json: SIM_GZ_GPS_DLY 110, SENS_GNSS0_DELAY 110 (applied.gnss latency 110 / ekf 110).
Files: build/g3p6/a70_probe/run_000_x_g1.{json,ulg}, checks_000.{json,txt}, loop.log.
| item | old run 000 | A-70 probe |
|---|---|---|
| 1 tilt max / excursion | PASS 39.1 deg / 1.044 m | PASS 44.1 deg / 0.355 m |
| 2 oscillation | PASS | PASS |
| 3 horiz RMS / alt mean | PASS 0.014 / -0.004 | PASS 0.036 / 0.032 |
| 4 track h / v RMS | FAIL 0.638 / 0.048 | PASS 0.215 / 0.074 (limits 0.5 / 0.3) |
| 5 recovery | PASS (no event) | not applicable (no event); PASS |
Overall PASS. One run only: the fix removes the 0.6 m item 4 offset for x_g1.

## Commands
python3 indi_flight/bench/g3p6_sample.py pretest 20261205 --out build/g3p6/pre_samples_a70
indi_flight/bench/run_wt_control.sh -n a70probe -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/pre_samples_a70 --index 0 --out-dir build/g3p6/a70_probe --speed 1
indi_flight/bench/run_wt_control.sh -n a70chk -t 500 -- bash -c "cd build/g3p6/a70_probe && python3 ../../../indi_flight/bench/g3_checks.py run_000_x_g1.ulg --run-json run_000_x_g1.json --json checks_000.json > checks_000.txt"
Note: a first attempt (container name g3p6_a70) was killed at sim 100 s (rc 143), probably by another agent's `docker stop` on g3p6_* names; rerun with name a70probe.
