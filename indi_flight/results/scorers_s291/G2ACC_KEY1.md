# G2 acceleration-input cell scorer, key 1 (S291)

Scorer: `indi_flight/bench/g2_accel_cell.py`. Self-test: `indi_flight/bench/tests/test_g2_accel_cell.py` (host python3, about 4 s).
Reuses `g2_key2_outer_s164.py` (`frf`, `margins`, `dft`, `schroeder`, `analytic`) by import, unchanged. New code: the d/c adapters only.

## 1. Finding that changes the task text: `indi_control_status` does NOT carry the commanded acceleration
`/tmp/indi_pr_control/msg/IndiControlStatus.msg` has: mode/outputs/hold/allocator flags, rpm masks, motor_measured/command[4],
torque_measured[3], thrust_measured, torque_increment[3], thrust_increment, three priority scales, saturated, thrust_unachieved.
No acceleration field. The value exists inside the module: `IndiPositionLoop.cpp:157` (`_output.acceleration_setpoint_m_s2 = accel_output.a_c`),
`indi_accel_control.hpp:121` (`a_c` commanded acceleration, NED). `McIndiControl::publishStatus` (McIndiControl.cpp:454-489) does not copy it, and the module
publishes no other topic with it (publications: actuator_motors, indi_control_status, registration/arming/setpoint_config only), so the stock
`vehicle_local_position_setpoint` is not published in this mode either.
Consequence: with the firmware as it stands c cannot be read from any log. Two ways, both implemented (`--c-source`):
- **status (preferred, needs a one-line firmware change, not done: worktree read only):** add `float32[3] acceleration_setpoint  # [m/s^2] [@frame NED]`
  to IndiControlStatus.msg and fill it from `output.acceleration_setpoint_m_s2` (the cycle output already has it, IndiPositionLoop.hpp:116).
  The scorer reads `indi_control_status.acceleration_setpoint[0..2]` (field name constant `STATUS_FIELD`) and refuses with a clear message while it is absent.
- **recon (works on today's log, approximate):** replay of the stock PositionControl law the module runs (`accel_only = true`: a_c = a_ref;
  position P gains, velocity P gains, velocity I and D set to zero, IndiPositionLoop.cpp:56-58, params MC_INDI_XY_P/Z_P/XY_VP/Z_VP, McIndiControl.cpp:100-101):
  a_c = Kv (Kp (p_sp - p) + v_sp - v) + a_sp, with p, v from `vehicle_local_position` on its own `timestamp`, and a trajectory_setpoint that must be constant over the
  injection window (G2 hover holds one; the scorer refuses otherwise). Not modelled: velocity clamps (MC_INDI_XY_VMAX etc.; check |v_sp| stays below), and the module's use of the
  last position sample vs the logged sample. A recon result is a key-1 estimate only; it should not close the gate without the status field or a cross-check on a log that has it.

## 2. Fields used
| quantity | source | frame / unit | time base |
|---|---|---|---|
| c (preferred) | `indi_control_status.acceleration_setpoint[3]` (to be added) | NED, m/s^2 | `timestamp` (publish time, us -> s) |
| c (fallback) | recon from `vehicle_local_position` x,y,z,vx,vy,vz + constant `trajectory_setpoint` + params | NED, m/s^2 | `timestamp` of vehicle_local_position |
| d | `disturbance.csv` (bench/disturbance.py: `sim_time_s,px4_time_s,fx,fy,fz,tx,ty,tz`), force columns / mass | gz world ENU, N -> NED m/s^2 | `px4_time_s` (+ `--clock-offset`, default 0 = CLOCK_OFFSET_S of disturbance.py) |
| mass | `--mass`, else `mass X kg` of `disturbance.log` (disturbance.py line "airframe ...: mass M kg", sum of SDF link masses) | kg | - |
| frame/sign plausibility | `sim_ground_truth` vx,vy,vz (every sim step), differentiated | NED | `timestamp` |

No field is taken from `timestamp_sample`. d is linearly interpolated onto the c sample times; c is never resampled or held. The scorer marks a run invalid when
c is slower than 8 x fmax (64 Hz) or has a gap > 3 median periods (flag).

## 3. Convention
- x = c + d (plant input as the loop sees it), y = c, L = -G_yd/G_xd = -c/(c+d) per excited bin (MODE_GATE_AMENDMENTS rows 12-14; margins_est.py docstring).
- Force frame: gz world is ENU (`Tools/simulation/gz/worlds/default.sdf` world_frame_orientation ENU; GZBridge.cpp:843 position ENU -> NED). NED = (fy, fx, -fz):
  x axis = North <- fy, y axis = East <- fx, z axis = Down <- -fz. d = F / mass (force applied at the CoM, one-step wrench at each clock tick, so csv = applied).
- A force along +Down adds to the acceleration, x = c + d with d > 0 down; a controller that rejects the disturbance has c = -d at low frequency (L large).
- Sign of d alone does not change L (linear), the sign of d relative to c does: the test below detects it.
- Windows/excitation: periods 2..NP of the multisine (first discarded), NP default 5, Tp default window/NP (checked: d must repeat with period Tp to 5 %), bins found from the
  period-averaged DFT of d, `FMIN 0.2, FMAX 8 Hz`, keep bins with coherence of x and y >= 0.8, GM/PM/DM/plateau-GM exactly as key 2 of the old outer cells.
  Extra validity: coherence >= 0.9 within one decade of each crossover, else the run is invalid (re-fly), not failed (GATES G2 estimator).
- Pass: GM and plateau-GM (smaller) >= 6 dB, PM >= 45 deg, DM >= 2/rate_hz + latency (`--rate-hz` default 800, `--latency-ms` default 0; set both from run.json; GATES G2 text:
  "2 control periods + telemetry latency"). A missing crossover is reported (checks.no_gain_crossover / no_phase_crossover) and counts as no violation, as in the old cells.
  Outputs: JSON (`--out-json`) per axis: pm_deg, gm_db, plateau_gm_db, gm_eff_db, dm_s, ms, crossover_hz, phase_crossing_hz, coherence (min over kept, median, min), n_kept/n_excited, valid, flags, pass; markdown (`--out-md`).

## 4. Self-test (python3 tests/test_g2_accel_cell.py)
Synthetic loops L(z) = K Ts(1-a)z^-m / ((1-z^-1)(1-a z^-1)) at 100 Hz, x = c + d + process noise, c measured with noise, c on its own off-grid timestamps, d from a gz-ENU
force csv at 800 Hz with a mass, three different loops on N, E, D (distinct amplitude/phase per axis), 3 noise seeds, medians compared with the analytic margins (1 deg, 0.5 dB, 5 % DM),
plus the ground-truth frame line (about +1). Also: ENU->NED mapping, recon-law value, refusal without the status field, wrong mass / flipped d rejected, decimated c refused, verdict thresholds.
```
PASS test_decimated_c_not_scored
PASS test_frame_mapping
PASS test_mass_and_sign_matter
PASS test_recon_law
PASS test_status_field_absent_refused
  axis x: PM est 70.95 ana 70.76 | GM/pl est 14.67 ana 14.68 | DM est 211.4 ana 208.3 ms | frame 1.00 | valid True [] -> ok
  axis y: PM est 89.04 ana 88.83 | GM/pl est nan ana nan | DM est 517.0 ana 516.8 ms | frame 1.00 | valid True [] -> ok
  axis z: PM est 67.16 ana 67.09 | GM/pl est 16.13 ana 16.07 | DM est 151.4 ana 150.7 ms | frame 1.00 | valid True [] -> ok
PASS test_three_axis_closed_loop
  verdict case PM ana 88.8 est 88.9 pass True valid True []
  verdict case PM ana 39.9 est 39.7 pass False valid True []
PASS test_verdict_thresholds
7/7 passed
```
Estimator repeatability seen while building the test (single seed, case N, same as the key-2 self-test): PM within about 1 deg, GM within about 0.3 dB, but single seeds have reached 1 dB on the
plateau GM; that is why the test compares the median of 3 seeds. Per-run scores carry that spread (the gate already uses 2 seeds).

## 5. Break-check (each break applied once to g2_accel_cell.py, test run, file restored from backup and re-run: 7/7)
| break | result |
|---|---|
| `-np.asarray(fz)` -> `+np.asarray(fz)` (Down sign) | FAIL test_frame_mapping, FAIL test_three_axis_closed_loop (z: PM NaN, GM 5.9 vs 16.1, frame line -0.01) |
| N/E swap (`fy, fx` -> `fx, fy`) | FAIL test_frame_mapping, FAIL test_three_axis_closed_loop (x and y: PM NaN, frame 0.24 and -0.44). First version of the test used the same d on N and E and did NOT catch this; amplitude and phase now differ per axis. |
| `x = c + d` -> `x = c - d` | FAIL test_mass_and_sign_matter, FAIL test_three_axis_closed_loop (all axes) |

## 6. Unverified / open items
1. **c is not logged** (section 1). Decide: add `acceleration_setpoint[3]` to IndiControlStatus (preferred) or accept recon. No flown log with either exists; the ulog reader was only
   smoke-tested on an old ulog (`results/g3_pilot_s118_v0_run000/flight.ulg`: topics and parameters load; recon correctly refuses because that setpoint is not constant).
2. **Logging rate.** `logged_topics.cpp:347`: `indi_control_status` is in the DEBUG_TOPICS profile at 50 ms (20 Hz); the module publishes it every 10 ms (McIndiControl.hpp:118, 100 Hz). At 20 Hz the scorer
   rejects the run (below 8 x fmax = 64 Hz; 8 Hz excitation would also alias). The bench runner writes its own logger_topics list (`run_scenario.py` LOG_TOPICS, line 294 writes `<topic> 0 0` = full rate):
   `indi_control_status` is not in LOG_TOPICS yet and must be added (runner change, not done here). `sim_ground_truth` is already in LOG_TOPICS; `vehicle_local_position` too (88.9 Hz, G1 declared rate).
   `trajectory_setpoint` at the stock profile rate (200 ms) would be fine for recon only because it must be constant.
3. **d is not in the ulog.** There is no sim wrench uORB topic in the worktree (msg/ has SimGroundTruth and SimScheduleApplied only); d comes from `disturbance.csv` written by the injector
   (applied wrench per clock tick). Needs the injector output copied with each run and the same time base (CLOCK_OFFSET_S = 0 assumed, `--clock-offset` if not; the S291 flight must check the first d sample against the schedule row time).
4. **No force multisine profile exists in disturbance.py** (profiles: torque_steps, gust_x, payload_add, gust_diag, com_shift). A `force_multisine` profile (Schroeder, 0.2-8 Hz, Tp 10 s z / 20 s xy, NP 5, per axis, ENU force at CoM) must be added;
   the scorer assumes the csv force window is exactly NP*Tp and starts on the multisine start.
5. **ENU -> NED mapping of the wrench** rests on default.sdf (ENU world) and the gz_bridge position conversion; the quad5in spawn yaw does not matter for a world-frame force. The runtime frame line (`frame_check`, median Re(a_gt/(c+d)) below 1 Hz about +1 from sim_ground_truth) is
   there to confirm it on the first real flight; it is a plausibility line (the true acceleration follows c + d only below the loop bandwidth), not a pass criterion.
6. **Mass** for variants (G3 mass scale) must match the flown mass; disturbance.log carries the SDF mass without variant scaling. Use `--mass` for variant runs.
7. **Recon**: gains are read from ulog parameters as MC_INDI_XY_P/Z_P/XY_VP/Z_VP; velocity clamps and the exact position sample the module used are not modelled.
8. **DM threshold** inputs (rate_hz, telemetry latency) are CLI defaults 800 Hz / 0 ms, not read from run.json; mc_indi_control's own loop rate (angular_velocity driven) should be confirmed.
9. Interpretation: L measured here is the gain seen at the physical force-disturbance point, so it includes the acceleration INDI loop, the position/velocity P loops and the whole attitude/rate/allocator chain (as MODE_GATE_AMENDMENTS row 14 intends), but the estimator was validated only on synthetic loops.
