# P8.4.a comparison pre-test (INDI vs tuned PID), seed 1, 2026-12-10

Raw: build/p84a_pretest/<cell>/ (flight.ulg, px4.log, run.json, driver.log). Metrics: m_<cell>.json (track_metrics.py, sim ground truth vs analytic reference over the traj window).
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 7dd93a74...0f06 (checked before flying, matches). Driver drive.py = p82e4_heldout/drive.py with the MC_INDI_* gain overrides removed (only MC_INDI_EN set; INDI gains from airframe 4040: ROLL/PITCH_P 9, XY_P 0.6, K 8.5, W_MAX 2700; ulg shows XY_VP 2.4). PID: MC_INDI_EN 0, stock OFFBOARD, PID_PARAMS=bench/params/quad5in_pid_tuned.params. fly.sh = launcher.
Lengths m, tilt deg.

| flight | stack | scenario | h_rms | h_max | z_rms | z_max | tilt_max |
|---|---|---|---|---|---|---|---|
| 1 h1_indi | INDI | traj_lemniscate | 0.189 | 0.318 | 0.071 | 0.115 | 38.6 |
| 2 h1_pid  | tuned PID | traj_lemniscate | 0.414 | 0.701 | 0.024 | 0.046 | 35.1 |
| 3 h3_indi | INDI | o1_lemniscate + 3 m/s wind | 0.226 | 0.360 | 0.044 | 0.088 | 43.3 |
| 4 h3_pid  | tuned PID | o1_lemniscate + 3 m/s wind | 0.548 | 0.889 | 0.036 | 0.085 | 38.3 |

Checks
- All 4: run.json exit_status ok, error null, driver.log ends "disarmed ... OK", px4.log has no failsafe/crash line; flight 1 flown and scored first.
- PID loaded the tuned set: driver.log has 23 "PID param ... readback" lines (rate P 0.025, D 0.0009, MC_ROLL_P 12, XY_P 0.8, XY_VEL_P_ACC 3.0, Z_P 0.8, Z_VEL_P_ACC 6.0 plus the matched MPC limits); flight.ulg initial parameters confirm, MC_INDI_EN 0. px4.log has no param lines (params set over MAVLink).
- Setpoint stream: trajectory_setpoint in the traj window 33.3-33.4 Hz, median dt 30 ms, identical for all 4 (same driver and sim_t-driven stream).
- Wind (H3): run.json wind block in both, disturbance.csv/summary present. Wind effect not checked in ulg velocity.
Observations: PID h_rms is 2.2x (H1) and 2.4x (H3) the INDI value; z is better with PID on H1 (INDI z_rms 0.071 here vs 0.020 in the p82e4 seed-3 B flight, one flight each, noise level unknown).

Payload hook: exists. bench/model_variant.py scales base_link mass (quad5in: plus rotor masses, so total x factor) in a per-run SDF copy; run_scenario.py uses --model-variant mass=1.2 (Sim.apply_model_variant). drive.py does not call it: P8.4.b needs one line (sim.apply_model_variant({"mass": 1.2}) before sim.start_gz, env MASS). Not tested here. Alternative: disturbance.py payload_add (force step, 25 % weight, 30 s), not a mass change.

Proposed P8.4.b/c cells (same drive.py, both stacks, same seed list)
1. Lemniscate at 3 speeds: LEMNISCATE (traj_lemniscate ~39 deg), LEMNISCATE_O1 (~43 deg, 6 m/s), one slower; needs new scenario entries for ~40 deg tilt calibration (trajectory_setpoint pva stream).
2. Vel step: offb_vel_step (2 m/s, velocity setpoint stream); scorer branch exists (rise, overshoot, settle).
3. Corner path: no scenario in drive.py; bench/ has G3 corner scenario (g3_wind_corner) not wired to this driver; needs a pva or position-step path and a scorer branch. Unverified.
4. Steady wind + gusts, 2-3 levels: WIND=1 gives 3 m/s steady, peak 4.5 (hard-coded); levels need --wind-steady/--wind-peak from env.
5. Hover step gust: scenario gust_x (position mode, disturbance in dist segment); track_metrics has a hover branch, no gust-specific metric.
6. Payload +20 %: mass=1.2 variant on a lemniscate or hover, hook above.
Flights: 8 cells (3 lem + vstep + corner + wind at 2 extra levels... counted as: 3 lem, 1 vstep, 1 corner, 3 wind, 1 gust, 1 payload = 10 cells) x 2 stacks x 3 seeds = 60 flights, ~2 min each (about 2 h serial).

Blockers: none for the pre-test. P8.4.b needs the driver additions above (corner, wind levels, gust and payload scoring, mass hook). Whether seed changes anything: SIM_GZ_SEED is pinned 0 in the driver, so the seed only goes into run.json and Sim args (not verified that it alters noise); needs checking before 3 seeds are meaningful.
