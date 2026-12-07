# Decisions

Each entry: decision, alternatives, reason, what would overturn it. Owner decisions (F-, O-) are not re-opened by
the orchestrator; if one looks like the cause of a bad result, ask the owner (`QUESTIONS.md`).

## Owner decisions (from MISSION.md and review section 0, 2026-11-15)

- **F-1 No PID fallback.** INDI runs alone. Robustness is shown by measured margins (G2) and the robustness
  campaign (G3). An oscillation detector that logs and reports is allowed as an instrument only.
- **F-2 Every mode.** The INDI stack serves manual, acro, altitude, position, hold, mission, return, land,
  take-off, offboard and their failsafes. Offboard-only is not the end state.
- **F-3 Generic design, one reference airframe.** Architecture for any quadcopter with eRPM telemetry plus a short,
  justified requirements list. Development and gate evidence on one 5-inch quadcopter of about 600 g, simulated
  from sourced data (stage 1). Other airframes (x500, ~1 kg, >5 kg) flown once at the end as an outlook (G6).
- **F-4 Archive.** `indi_project/` is never modified. Corrections go to `results/errata.md` and the new report.
- **F-5 PID is a reference, never a pass condition.** No gate is a ratio to PID.
- **F-6 The outer loop replaces `mc_pos_control`**, started instead of it by parameter, serving every mode it serves.
- **O-5** Actuator state from measured rotor speed, modelled fallback when telemetry is missing.
- **O-6** Inversion on u = omega^2.
- **O-11** Separate modules behind Kconfig, started from `rc.mc_apps` by parameter; `mc_rate_control`,
  `mc_att_control`, `mc_pos_control`, `control_allocator`, the control-allocation library and commander at zero
  diff against `main`.
- **O-12** Prune bad candidates early, abort bad runs.
- **O-13** A scenario is flown once with the reference controller before it enters a validation set.
- **Identified, never tuned:** physical parameters come from identification.

## Orchestrator decisions

Open, to be written before code (MISSION "Decisions that are yours"):
1. Outer-loop architecture (design project, `design/outer_loop_*`, owner confirmation before stage 5).
2. Steady command/output gap remedy per loop (also absorbs battery sag).
3. Identification concept on an unknown airframe, and behaviour before identification (owner question).
4. Airframe-independent defaults.
5. Yaw from measured rotor acceleration (after the simulator rotor inertia fix).
6. Filter matching at real rates.

### D-1 Reference airframe is a new gz model, not a re-parametrised x500 (2026-11-15)
- Alternatives: scale the x500 SDF parameters in place; use an existing PX4 small-quad model if one fits.
- Reason: every gate result is on this airframe; a separate model with its own sourced values table keeps the
  x500 untouched for the G6 outlook and makes each value traceable.
- Overturn: if an existing PX4 gz model already matches the 5-inch class within 20 % on every value of the table.

### D-2 Reference-airframe model lives in `indi_flight/sim/models/`, served via `PX4_GZ_MODELS` (2026-11-15)
- Alternatives: add it to `Tools/simulation/gz/models` (a submodule: PX4-gazebo-models, a change there is an
  upstream PR to another repo); generate it per run from x500 (the archive's `model_variant.py` approach).
- Reason: no submodule diff, versioned with the evidence, and the runner already overrides `PX4_GZ_MODELS` per run.
  A SITL airframe file (`ROMFS/.../init.d-posix/airframes/4xxx_gz_<name>`) is still needed to start it; it carries
  the `CA_*` geometry and is part of the firmware-side branch only if it is offered upstream (decide at stage 7).
- Overturn: if the overlay path breaks model resolution for nested includes, or upstream later wants the model.

### D-3 Reference-airframe simulation values after the second key (2026-11-15, session 2)
- Values: those of `design/ref_airframe_data.md` with the corrections of `design/ref_airframe_check.md`:
  maxRotVelocity 2700 (14.8 V loaded; battery sag is a later scale on it); rollingMomentCoefficient 5e-8
  (inertia-scaled from x500, keeps the effect at x500 relative size); rotor link izz 5e-5 (= 10 x J_r 5e-6, compensates
  rotorVelocitySlowdownSim 10 so the reaction torque is the physical J_r dw/dt), ixx=iyy 2.5e-5, subtracted from
  base_link; legs and collision box resized to a 5-inch frame; `SIM_GZ_EC_MIN` 0, `THR_MDL_FAC` 1 (exact
  linearisation since w = w_max s), `MPC_THR_HOVER` ~0.13.
- Alternatives: keep x500 rolling moment 1e-6 (20x larger relative disturbance); slowdown 1 (rejected: 446 Hz joint
  speed aliases at a 4 ms physics step); EC_MIN 150 or 600 (idle thrust 36 % of weight at 600, an ESC property the
  INDI loop sees only through telemetry; idle is added later as a plant variant if needed).
- Overturn: a gz run showing the rotor reaction torque does not scale as izz x d(w/10)/dt (sign or size), or J_r
  sources disagreeing by more than 2x once the web re-check is done (J_r is ASSUMED today).

## D-start-fallback (session 12, from review r3 R3-8)
- Decision: `rc.mc_apps` starts `mc_indi_rate_control` / `mc_indi_pos_control` with no `|| mc_*_control start`
  fallback when the INDI parameter is set. If an INDI module fails to start, the vehicle refuses to arm and reports why.
- Alternatives: stock fallback pattern (rejected: a silent PID fallback and a mixed INDI/PID stack, against F-1);
  announced fallback (rejected: F-1 forbids an escape route).
- Overturn: only by the owner (F-1).

## D-G1.6 (session 13): determinism criterion
- Decision: same-seed spread is bounded in absolute terms, against the gate thresholds that consume each metric, and every later verdict must exceed the measured spread (GATES.md G1.6 a-d).
- Alternatives: 2 % relative (rejected: ill-conditioned at the noise floor, 10-25 % on 3 cm deviations); bit-exact replay (needs lockstep between gz and PX4 and wall-clock-free MAVLink sends; out of reach unless T23 shows a cheap cause).
- Overturn: T23 (`design/determinism_s13b.md`) finds a single fixable cause that makes runs bit-identical, or the measured spread exceeds 10 % of a gate threshold.

## D-outer-arch (session 13): architecture A confirmed by the owner (Q1), plus A18 flatness feed-forward
- Decision: A (A1-A17, `design/outer_loop_candidates_r2..r4.md`). Owner asked to consider differential flatness
  (arXiv 1809.04048): A18 = jerk -> omega_ff side channel to the INDI rate module (`design/flatness_r1.md`, F-c).
  It is implemented after base A and kept only if a measured tracking gain exceeds the same-seed spread.
- Alternatives: F-a (no feed-forward), F-b (outer module runs the attitude loop, rejected: mode-dependent rate
  setpoint publishers).
- Overturn: review r5 finds a mode or edge that A18 breaks; tracking test shows no gain.

## D-G1.6-speed (session 14): batch speed factor = 4
- Choice: campaigns run at PX4_SIM_SPEED_FACTOR 4 (~40 s wall per 95 s sim run, one container).
- Alternatives: 1 (2.5x the wall time); 8+ (not tested, gz RTF on this host unknown).
- Reason: 30 same-seed runs (`design/g16_s13.md`): s4 means within the s1 same-seed spread on step and trajectory
  metrics, spreads of the same order.
- Overturned if: INDI runs show a speed-factor effect beyond the same-seed spread (A-4), or the s4 hover outlier
  (max_dev 0.063 m, run r5) turns out to be a speed-factor artefact.

## D-SIM-STEP (session 15): one physics step for every run, 1.25 ms, IMU 800 Hz
- Problem (`design/imu_rate_plan_s15.md`): the runner world has a 4 ms step, so the IMU (and the rate loop) cannot
  exceed 250 Hz; G2 needs 400 and 800 Hz. `run_scenario.py:182-186` sets the step to 1/imu_rate (breaks the rule
  "variants do not change the physics step with the IMU rate"). PX4 decimates the gyro by round(sensor/RATEMAX).
- Choice: a fixed 1.25 ms step (800 Hz) world for all runs, IMU 800 Hz. 800 Hz and 400 Hz are exact (decimation 1, 2).
  The G2 "250 Hz reported" point runs at 800/3 = 267 Hz and is labelled so. The runner's step/IMU coupling is removed.
- Alternatives: 1 ms step, IMU 1 kHz (250 exact, 400 -> 333 Hz, 800 -> 1 kHz: the two pass rates not exact,
  rejected); 0.25 ms step, IMU 4 kHz (all exact, 5x physics and 5x IMU messages at speed 4, CPU unmeasured: kept as
  the fallback); per-rate step (rejected, rule).
- Consequence: 4 ms-step results (G1.6 set, PID references) are not comparable with later runs; the PID baseline and a
  short G1.6 repeat (5 runs x 3 scenarios, speed 4) are re-flown on the new world. Cycle-count parameters
  (MC_INDI_DELAY, MC_INDI_ERPM_DLY, MC_INDI_DT_MAX) are converted to time or scaled per rate in stage 3.
- Overturned if: the 1.25 ms world does not reach speed factor 4 on this host, or a pre-test shows a step-size effect on
  the plant (rotor dynamics, contact) beyond the same-seed spread; then measure the 0.25 ms option.

## D-SCHED (session 23): G1.6(a) remedy = sim-time scenario player inside PX4 (sim-only module)
- Problem: G1.6(a) NOT MET (mode-instant spread 7.5-11 ms vs 2.5 ms); cause known (G1.6 c): arm, mode commands and
  the offboard setpoint stream go over MAVLink/UDP from the runner, so each lands on a different IMU tick. The same
  path also carries G1.5 injections (applied time must be within one physics step of the commanded sim time) and
  will carry G5 events (mode switches in motion, RC/data-link loss, kill, false maybe_landed).
- Choice: a sim-only PX4 module (`src/modules/simulation/`, own Kconfig, SITL only, not in the upstream firmware
  branch) that plays a schedule file written by the runner: rows `t_sim_us, kind, fields` for arm/disarm and mode
  (vehicle_command on uORB, commander unchanged), offboard_control_mode + trajectory_setpoint, manual_control_setpoint
  (stick modes), parameter steps, and injector triggers. It runs on the gyro callback and publishes the row on the
  first tick with hrt >= t_sim; each applied row is logged (new sim topic) with its applied time. The runner keeps
  MAVLink only for start-up checks and as a fallback for archived scenarios.
- Alternatives: (1) lockstep gz with PX4 (gz waits for actuator outputs): makes runs closer to bit-exact but touches
  the gz/PX4 timing contract of every run and does not fix the wall-clock MAVLink sends; kept as a later option if
  (b) spreads stay above 10 % of a threshold. (2) Restate G1.6(a) as "window anchored on the logged mode change":
  rejected for now, it weakens the test and leaves G1.5 applied-time unmet anyway. (3) Mode switch only, setpoints
  still over MAVLink: rejected, the 50 Hz setpoint stream has the same jitter and G5 needs stick inputs in sim time.
- Cost estimate: one sonnet implementation session (module + runner writer + 1 pre-test), one second-key session.
- Overturn: the player cannot be built in two sessions, or with it the mode-instant spread is still > 2 IMU periods
  (then the residual comes from gz/PX4 timing, and lockstep is next).
- Outcome S24: built in one session (b2dab14759); 2 hovers gave 0 us spread on arm and offboard instants (second key
  agrees). hrt is the gz clock in SITL (lockstep scheduler). Commander adds a fixed 6.25/16.25 ms after the applied row.

## D-A17 Commander loop phase: start gz paused, unpause after PX4 start-up (S25, 2026-11-16)
- Problem: A-17. Commander (zero diff, O-11) runs a 10 ms sleep loop whose phase is set when it starts. gz is
  started running (`gz sim -r`), so PX4 modules start while the sim clock already advances: the phase is a
  wall-clock race (2500/3750/6250 us over 5 runs). G1.6(a) asks mode instants within 2.5 ms across runs.
- Choice: the runner starts gz paused (no `-r`), waits until PX4 start-up is complete (all modules started in
  frozen sim time), then unpauses through the world control service. Every module then begins its loop at the
  same sim time in every run. Sim and runner only; no firmware diff.
- Alternatives: (1) player waits for a Commander publish before a mode row: moves the trigger, not the response,
  so instants still differ in absolute sim time; (2) restate G1.6(a) relative to a phase-aligned scenario origin:
  a test change after first test (owner question), kept as fallback; (3) lockstep gz: larger change, not needed
  for this cause.
- Overturn: PX4 start-up blocks while time is frozen (rcS sleeps are px4_usleep in lockstep) and no unpause
  point exists after commander start; or with it the phase still differs across runs.
- Outcome S25 (T52, `results/a17_paused_s25/README.md`): start-up completes in frozen sim time and all modules
  start at t=0, yet the arm/offboard spread is 8.75/6.25 ms over 5 runs and r3 shifts phase within the run.
  Overturned. Cause from source: `Commander.cpp` skips its 10 ms `px4_usleep` while a vehicle_command is pending and
  sleeps relative to the end of variable work; gz runs free (not lockstepped), so that wall time becomes a random
  sim-time shift in 1.25 ms steps. Only lockstep gz removes it. A-17 parked (2-session rule), owner Q3.

## D-A14 Sim baro consistent with the world altitude (S28, 2026-11-16)
- Problem: A-14. The gz `air_pressure` sensor of `quad5in_base` uses reference altitude 0, so it reads sea-level
  pressure while `default.sdf` puts the origin at 488 m. PX4's on-ground baro/GNSS autocal (`SENS_BAR_AUTOCAL`,
  `VehicleAirData.cpp:273`) steps the baro by ~488 m after EKF2 started fusing it; the EKF2 baro-bias estimate is
  still converging at arm, and the gate accepts the residual in some same-seed runs (EKF z 2.3 m off, hold 7.2 m).
- Choice: `<reference_altitude>488</reference_altitude>` in the model's air_pressure sensor (sim only, no firmware
  diff). The raw baro then agrees with GNSS from boot, autocal changes almost nothing, the bias starts near its value.
- Alternatives: (1) `EKF2_BARO_CTRL 0` on the bench: removes the baro from every test, so baro-related failsafes and
  estimator resets of G5 would not be exercised; kept as fallback. (2) Player arms only when |z_est - z_truth|
  < 0.1 m: bounds the symptom, keeps the 488 m transient in every run. (3) `SENS_BAR_AUTOCAL 0`: the baro keeps a
  488 m offset to GNSS, a configuration no real vehicle has.
- Coupling: the value must equal the world elevation; a different world needs its own value (stated in the SDF).
- Overturn: the closing test (`bench/a14_close.sh`, 15 same-seed hovers speed 4) shows raw pressure not ~95600 Pa,
  a baro fault, EKF z error >= 0.1 m in 15-35 s or hold spread >= 0.05 m; then take alternative (1).
- Outcome S28 pretest (`results/a14_close_s28/pretest_check.md`): raw pressure unchanged (101324 Pa), bias -488 ->
  baro fault: the edit did not reach the simulated sensor. Not yet overturned: check model load path first.

## D-EFFORT-BW Motor effort metric at a fixed bandwidth (S29, 2026-11-16)
- Context: `motor_rate_rms_per_s` was a raw first difference at the logged rate (defect 2 of
  `design/g13_g14_matrix_s28.md`, A-11): its value moves with the log rate and with noise above any motor response.
- Choice: `actuator_motors` resampled on a uniform 400 Hz sim-time grid, zero-phase 2nd-order Butterworth low-pass
  at 50 Hz, RMS of the derivative per motor and mean. 400 Hz is the lowest G2 controller rate whose Nyquist (200 Hz)
  still leaves the filter a decade of roll-off; 50 Hz is about ten times the reference motor bandwidth (tau ~30 ms,
  ~5 Hz), so the metric keeps every command change the rotor can follow plus the band where ESC heating and audible
  ripple come from, and drops sensor noise the motor cannot reproduce. The raw value is kept for errata.
- Alternatives: (1) raw derivative at a fixed log rate: still noise-dominated; (2) filter at the motor bandwidth
  (~5 Hz): hides command chatter that heats ESCs; (3) true rotor-speed ripple only: kept for G4 as a separate limit.
- Overturn: G4 sources (stage 1 noise profiles) show command content above 50 Hz that matters on a vehicle, or the
  250 Hz controller rate must be scored with the same metric (then 250 Hz grid, 50 Hz cut still below Nyquist).
- S29 (T60, `design/a14_refalt_s29.md`): SDF choice OVERTURNED. gz-sensors 8 `AirPressureSensor::Load` never reads
  `reference_altitude` (set only by `SetReferenceAltitude()`, which gz-sim 8 `Sensors.cc` never calls); pressure is
  ISA at `0 + pose.z`, world elevation unused. New choice: in the sim-only `gz_bridge` (already modified on this
  branch, not an O-11 zero-diff module), re-express the gz pressure at the world origin altitude (ISA altitude of
  the gz value + world elevation from the spherical coordinates -> ISA pressure), two keys (simulator hook). Fallback
  unchanged: alternative (1) `EKF2_BARO_CTRL 0`. Closing test unchanged (`bench/a14_close.sh` minus the SDF swap).

## D-RATE267 (S35): G2 "250 Hz reported" is flown at 266.7 Hz
- Choice: the third controller rate of G2 (reported only, not a pass condition) is 266.7 Hz = 3 physics steps of
  1.25 ms (D-SIM-STEP), the rate `bench/run_scenario.py:37` already offers.
- Alternatives: 250 Hz exactly (4 ms = 3.2 physics steps: the controller period would jitter between 3 and 4 steps,
  adding a non-physical delay variation to a margin measurement); a 1 ms physics step (changes every G1.6 result).
- Overturn if: a reviewer or the owner needs the exact 250 Hz figure, or the physics step changes.

## D-G2-BREAK (S36): INDI rate-loop margins are measured at the torque-setpoint break
- Choice: for INDI the primary G2 rate-loop break is M3a in `mc_indi_rate_control` (our module, O-11 allows it):
  a bench-only injection d added to the controller's torque output c, with u = c + d sent to BOTH the publish and
  the stored previous torque setpoint (`McIndiRateControl.cpp:329` and `:331`), so every feedback path (gyro, measured
  rotor speed, modelled actuator) closes through u. L = -G_cd/G_ud. The gyro break (M1) is kept for INDI as a
  secondary result, reported as the gyro-path gain L_o/(1+L_i), not as the loop gain. PID keeps M1 (gyro) as
  primary and M2 as cross-check (its loop has a single feedback path; `mc_rate_control` stays at zero diff).
- Alternatives: M1 for both stacks (review r1 finding 1: misses the model and rotor-speed paths of INDI, so its
  margins are not the loop's); M2 actuator break (leaves the model path closed); injecting in the allocator
  (breaks the zero-diff rule).
- Overturn if: the M3a injection changes the controller's behaviour with d = 0 (bit-identical check on one flight),
  or M3a and the linear model of section 4.1 disagree by more than the G2 tolerance with no explained cause.

## D-G2-INJ (S39): M3a excitation is generated inside `mc_indi_rate_control`, bench parameters, off by default
- Choice: parameters `MC_INDI_INJ_AX` (0 off, 1 roll, 2 pitch, 3 yaw), `MC_INDI_INJ_AMP` (normalised torque per
  sine component), `MC_INDI_INJ_TP` (period s), `MC_INDI_INJ_FMIN/FMAX`, `MC_INDI_INJ_NP` (number of periods).
  The module generates a Schroeder-phase multisine on the 1/Tp grid with the bin selection of
  `bench/margins_est.py:log_bins` (10 per decade), clock = the module's cycle timestamp (sim time in SITL), origin =
  first cycle with the axis set, airborne and armed; d = 0 outside [0, NP*Tp] and whenever landed (r2: c does not
  depend on u while landed). u = c + d goes to both the publish and the stored previous setpoint (D-G2-BREAK).
  c, d and u are logged in `indi_rate_status` (new fields, one sample per cycle); `indi_rate_status` and
  `actuator_torque_measured` are logged at interval 0. With AX = 0 the code path adds exact zero (d is not computed).
- Alternatives: injection from gz_bridge into the torque topic (would have to sit between module and allocator, a
  second publisher of `vehicle_torque_setpoint`, racy, and does not reach the stored setpoint); the stock
  `mc_autotune_attitude_control` signal (injects on the rate setpoint, i.e. M-type outer break, not M3a, and its
  signal is not periodic on a fixed grid); a Kconfig compile guard (adds a build variant; deferred to G7, where the
  firmware-only PR branch either keeps it as a documented system-identification feature or removes it).
- Overturn if: AX = 0 changes any logged output against the previous build on the unit tests, or the G7 review
  finds a bench feature unacceptable upstream (then a Kconfig option, default n, enabled in SITL only).

## D-G1-DERIVE (S45): rate-loop G1 is derived from airframe data, never regressed from a closed-loop log (provisional, part of decisions 3 and 4)
- Choice: G1_R/P/Y are computed from the allocator's normalisation and physical data: roll/pitch
  G1 = sum_i |p_i| T_max,i / (sqrt(2) I) with T_max = m g / (n x_hover) (`results/stage2_s44/a22_links.md` closed form),
  yaw G1 = n km T_max / Izz (`results/stage2_s45/g1y_derivation.md`). Inputs: CA_ROTORn_* geometry and KM, mass,
  inertia, hover thrust fraction from a non-saturated hover. Until identification (decision 3) exists, the bench
  sets the derived values for quad5in (1756 / 1599 / 215) on every INDI flight; the firmware defaults (320/210/30)
  are not a validated configuration and must change before G6.
- Alternatives: regression of alpha on u from a flight (S42/S43: returns the delivered fraction under saturation,
  0.19x the plant, and drove A-23); online adaptive estimate (deferred to decision 3, needs a saturation gate:
  `torque_setpoint_achieved`, motor pin fraction); tuning (forbidden, lesson 8).
- Evidence: S44 derived R/P removed the rate oscillation (32x); S45 derived Y removed motor pinning (46 % -> 0 %),
  second key AGREE.
- Overturn if: a small-signal regression on a clean (unsaturated) hover differs from the derived value by > 15 %
  on any axis, or the stage-4 identification gives a different value with an explained cause.
- Update S46 (two keys): inertia is the TOTAL about the CoG (base_link + 4 rotor links with parallel-axis terms):
  Ixx/Iyy/Izz 1.400e-3/1.500e-3/2.700e-3; S45 had scaled Iyy by the base_link ratio (1.533e-3, G1_P 2.3 % low). Bench
  values now 1757 / 1640 / 205 (`bench/params/quad5in_indi_g1.params`, `results/stage2_s46/`). Yaw counts the rotors' own
  spin Izz because gz prescribes rotor joint speed relative to the body (222 without it, 7 % apart, within the G3 G1 range);
  a yaw step identification in stage 4 settles it.

## D-G2Y-DERIVE (S47): yaw spin-up term G2_Y derived from rotor inertia, not left at 0
- Choice: MC_INDI_G2_Y = G1_Y * J_r / (2 k_m w_h), with J_r the rotor spin inertia that reacts on the body, k_m the
  yaw torque constant (momentConstant x motorConstant) and w_h the hover rotor speed. quad5in: J_r 5e-6 (gz slowdown 10),
  k_m 1.9e-8, w_h 999 -> tau 0.132 s, G2_Y 27 (bench params). This is decision 5 of the mission, taken early because
  G2_Y 0 left a bistable 41 Hz yaw limit cycle (A-25) once G1_Y had its true value.
- Alternatives: G2 0 with a lower yaw bandwidth (rejected: the plant has the spin-up term whatever the bandwidth, and
  the loop gain at 41 Hz is ~34x the model's); G2 from measured rotor acceleration only (stage 3 option, same number at
  hover); G2 scheduled with measured w (G2 ~ 1/w; stage 3 decides).
- The firmware parameter description ("about G1_Y x loop period, 0.02") is wrong for this airframe; fix in stage 3.
- Overturn if: a yaw step or injection identification gives G2 more than 30 % away with an explained cause, or the
  second key (`results/stage2_s47/g2_second_key.md`) disagrees.

## D-RATE-LEAD (S48, PROPOSED for stage 3, not implemented): rate-prediction lead in the INDI rate law
- Finding (`results/stage2_s48/README.md`): with matched INDI the loop at the torque break is ~ K A(s)(1+P_att/s)/s; the
  motor lag (tau 33 ms) caps K_R near 20 rad/s and, with MC_ROLL_P 8 (stock cascade), PM is 29 deg; G2 is unreachable by
  gains alone (needs P_att <= 2.5). Model matches the S47 measurement within 1.3 deg PM / 0.6 dB GM.
- Choice proposed: nu = K (rate_sp - w) - K tau_c a_f with tau_c = MC_INDI_ACT_TC (identified), i.e. rate prediction one
  actuator time constant ahead, cancelling the actuator pole: model PM 56-61 deg, GM 11-16 dB at K 20-40, 800 Hz, P_att 8.
- Alternatives: (a) lower MC_ROLL_P for INDI airframes (slow attitude loop, ~0.4 Hz, rejected for F-2 manual/acro feel);
  (b) higher K_R (worse, see sweep); (c) full actuator-dynamics inversion in the reference model (more parameters);
  (d) leave as is and fail G2 (no).
- Open before code: two keys on the model (T101), flight check that the model predicts parameter changes (m3a_check),
  noise cost on motor command (G4), interaction with the measured-rotor-speed path and the blend, yaw axis with G2_Y.
- Overturn if: the flight check disagrees with the model by > 10 deg PM, or the lead's motor-command noise exceeds the G4
  limit at the K that meets G2.
- S49: design note drafted (`design/rate_lead_note.md`, new param MC_INDI_LEAD 0..1). Delay-calibrated model sweep
  (`results/stage2_s49/lead_delay_README.md`, unkeyed): K20 400 Hz PM 57/GM 10.5 dB; K40 fails. Default K_R stays 20.
  Also overturn if: the measured loop delay at 400 Hz is >= 5 ms (K20 GM 7.8 dB in the model).

## D-G1.7 Provenance check (S50, 2026-11-17, from owner answer Q4)
Choice: `bench/provenance.py`, used by `run_scenario.py --gate`: refuses on a dirty tracked tree, on a SITL binary whose
generated version header (PX4_GIT_VERSION_STR) is not HEAD, or whose header is newer than the binary; records binary
SHA-256 and SHA-256 of world, model files and params file in run.json (`provenance`, `gate_bearing`). Self-test
`bench/tests/test_provenance.py` break-checked (3 mutations caught). Alternatives: compare only firmware paths between
binary commit and HEAD (fewer rebuilds, but weaker than the owner's wording); hash-only (no refusal). Known limit:
the header holds the commit hash without a dirty flag, so a binary built from a dirty tree at HEAD passes; the binary
hash in run.json lets a reader detect it afterwards. Overturn if: a gate run is found with a binary hash that differs
from the one rebuilt from its commit. Gate analysis scripts must ignore runs with `gate_bearing` false.

### D-RATE-LEAD addendum (S51, review r1 NOT BLOCKING)
Opus review `design/rate_lead_review_r1.md`: law verified against code for roll/pitch. Overturn evidence added: GM < 6 dB
at K_R 20 with ACT_TC overestimated by 40 % (model predicts ~5 dB at K40) -> default MC_INDI_LEAD < 1 or a lower bound
on identified tau_c. Lead is feedback-only (setpoint path keeps the actuator lag); feedforward is a separate later option.

### D-RATE-LEAD addendum 2 (S53): defaults MC_INDI_LEAD 1, MC_INDI_ACT_TC 0.05; identification errs high [(c) OVERTURNED S208, D-OWNER-Q27]
Evidence: `results/stage3_s53/act_tc_sweep/README.md` (roll M3a, 800 Hz, plant tau 0.033): ACT_TC x0.5 PM 36/GM 5.1,
x0.6 PM 42/GM 7.9 (fail G2); x1 PM 59/GM 14; x1.5 PM 86/GM 11; x2 PM 75/GM 10 (2 seeds). Tolerance is one-sided.
Choice: (a) MC_INDI_LEAD default 1 (lead 0 gives PM 26 at the stock MC_ROLL_P 8). (b) MC_INDI_ACT_TC default 0.05:
covers any plant tau in [0.025, 0.05] within the measured safe band [x1, x2]; on the reference airframe it is x1.5.
(c) Stage-4 identification reports an upper bound of tau_c (estimate + its uncertainty, never the point estimate
alone), and the user procedure says: if unsure, round ACT_TC up. Applied to firmware with the stage-3 defaults item
(`design/stage3_items_note.md` item 6), not before.
Alternatives: keep 0.02 (fails G2 on the reference airframe); default = plant 0.033 (no margin for an under-estimate,
and plants slower than the reference fail); lead < 1 (lowers PM at matched tau, does not fix the under-estimate side).
Overturn if: pitch/yaw or 400 Hz margins at ACT_TC x1.5 fall below G2; a plant with tau < 0.025 s (default > x2)
shows GM < 6 dB; G6 outlook airframes with slow motors (tau > 0.05) are flown before identification (then the
pre-identification behaviour of decision 3 must cover it).

## D-YAW-INV (S54, IMPLEMENTED S56): yaw inversion consistent with the actuator lag
- Finding (A-27, `results/stage3_s54/yaw_m3a_lf/README.md`): step 8 divides the yaw increment by the static G1 + G2/dt
  (21600 + 205 at 800 Hz) and adds (G2/dt)(t_f - t_f,prev). This is dead-beat spin-up: it assumes the rotor reaches
  the command within one sample. With tau 33 ms the nu and a_f terms are ~1/105 of the G1 law, t_cmd ~ a one-step
  extrapolation of t_f, and M3a reads L ~ -H A_m (-1 at DC). Flight and model agree within ~3 dB / 20 deg to 20 Hz.
  The G2_Y value (D-G2Y-DERIVE) is not in question, the form of the inversion is; the gain depends on dt.
- Option (c), proposed: increment = (nu - (1+c) a_f) / (G1 + G2 (1 - z^-1)/dt), i.e. a first-order low pass with
  time constant G2/G1 on (nu - a_f)/G1 (backward Euler: Delta_k = (nu - (1+c) a_f + (G2/dt) Delta_k-1)/(G1 + G2/dt)),
  no t_f difference term. The plant spin-up (G1 + G2 s) is inverted dynamically, not at the sample rate. Model
  (`bench/yaw_break_model_s54.py`, UNKEYED): with matched G2 the yaw M3a loop becomes K A/s, crossover 1.4 Hz, Ms 1.3 dB,
  as for roll; independent of dt.
- Alternatives: (a) keep the coded law and measure yaw at a plant-only break (does not fix the dt-dependent yaw gain);
  (b) subtract G2 dt_f/dt from a_f and invert on G1 only (closed loop alpha/nu = (1 + tau2 s) A: high-frequency gain
  x34 at 41 Hz, the A-25 limit cycle); (d) G2 0 (A-25).
- Model mismatch (plant G2 x0.5/x2, plant tau x1/x2, `results/stage3_s54/yaw_model/model_out.txt`): option (c) Ms
  1.6-8.1 dB at M3a, worst G2 x0.5 with tau x2; coded law Ms 22-28 dB at M3a. The script's PM read-out is crude
  (phase wrapping, gives negative PM for the coded law that flies): compare Ms only until keyed.
- Keyed S54 (T111, `results/stage3_s54/yaw_model/second_key.md`): AGREE within 0.1 dB after a key-2 denominator fix.
- S55 ACT_TC mismatch and 250/400/800 Hz (`results/stage3_s55/yaw_model/README.md`, UNKEYED extension): option (c)
  dt-independent; inside tau_m >= plant tau and plant G2 x0.5..2, M3a Ms <= 5.9 dB, GM >= 8.2 dB. Outside (tau_m
  under plant and law G2 above plant) down to GM 0.6 dB: stage 4 reports an upper bound of tau_c and a lower bound of G2.
- S55 opus review r1 (`design/yaw_inv_review_r1.md`): NOT BLOCKING; code per its majors (applied-increment state, zero when
  landed/reset, G2_Y text).
- Open before code: (review done), then unit test with the parametrised plant and yaw M3a 2 seeds.
- S56 IMPLEMENTED: 23e9d30cc0 (law, state = applied increment, 0 landed/reset, G2_Y text, 4 tests) + 296766019a (state
  gated by landed on the first landed cycle, haiku second key T114 finding, test break-checked). Yaw M3a 2 seeds
  (`results/stage3_s56/yaw_m3a/README.md`): f_c 1.24 Hz, PM 88, DM 197 ms, Ms 1.6 dB (model 1.4 Hz / 1.3 dB);
  5-40 Hz re-fly GM 18.4 dB at 22 Hz (`results/stage3_s57_pre/yaw_m3a_hf/README.md`).
  Overturn: a yaw M3a with Ms > 6 dB inside the stage-4 tau/G2 bounds, or a yaw limit cycle with G2_Y > 0.
- Overturn if: the model with G2 x0.5..x2 shows a limit cycle or GM < 6 dB, or the flight disagrees with the model by
  more than the G2 tolerance.

## D-G2-DEFER (S57): rate-loop margin table stops at anchors until the stage-6 freeze
- Decision: the stage-3 G2 rate-loop evidence is roll M3a at 800/400/267 Hz (model-only path), yaw 800 Hz, and one
  measured-rotor anchor (roll 800 Hz). Remaining rows (pitch, measured path at 400/267 Hz, linear-model cross-check of the
  measured path) are flown in stage 6 on the frozen pair, where G2 is passed.
- Alternatives: finish the full table now (re-bought at each law change: four law revisions S44-S56 voided earlier rows);
  no anchor at all (risk: a law change breaking margins unseen).
- Reason: route check 57 (`design/route_check_57.md`); every gate is validated on the frozen pair.
- Overturn if: a later inner-loop change moves an anchor by more than 10 deg PM or 3 dB GM, or any anchor drops below
  G2 thresholds -> re-measure the full table before continuing.

## D-G2-OUTER-DEFER (S58): outer-loop break measurements wait for stage-5 code
- Decision: `design/g2_outer_breaks_note.md` stays UNKEYED as a plan; its second key, the A-26 model script and any
  attitude/velocity/position M3b flight are done against the stage-5 outer loop, not the archived `indi_accel_control`.
  Stage-3 safety items (route check 57 rec 2) and the stage-5 hover slice (rec 3) go first.
- Alternatives: key and model now (6-9 sessions on a loop that stage 5 replaces; the M3b injection point
  indi_accel_control.cpp:273 moves with it); drop the note (loses the PID reference-break plan).
- Reason: route check 57 b/c (gate evidence bought before the law is frozen is re-bought); outer breaks depend on the
  stage-5 loop structure (S41 lesson: model contains every loop the break closes around).
- Open point for the key: the reference breaks L = T/(1-T) are ill-conditioned where |T| ~ 1 (below the crossover);
  prefer an additive-input break (velocity/acceleration feed-forward) wherever one exists.
- Overturn if: stage 5 keeps `indi_accel_control` unchanged at the injection point (then key the note at once).

## D-S3-LANDED (S58): landed vs maybe_landed in the INDI rate law (stage-3 item 1)
- Decision: split the flag. `maybe_landed` alone = like the stock PID freezing its integrator: the law runs in full
  (t_fb, lead, yaw state kept), only slow adaptive states (blend integrator) freeze; NO output slew limit in flight.
  `landed` = hard: today's zeroing of t_fb, lead and yaw state; on both edges of `landed` the feedback torque t_fb is
  ramped (not stepped) with slew MC_INDI_LND_SLEW (normalised torque/s, default 5.0, i.e. full scale in 0.2 s).
- Alternatives: note option (slew-limit the published torque while maybe_landed): removes authority during a hard
  descent when the flag toggles falsely in flight; zero everything on either flag (today): trim-sized kick per edge;
  ignore landed: increment winds up against ground contact.
- Overturn if: a G5 false-maybe_landed or touchdown test shows a rate transient beyond its limit, or a ground wind-up.

## D-S3-FROZEN (S58): frozen rotor-speed detection (stage-3 item 4)
- Decision: per motor, frozen iff the reported rpm is bit-identical for MC_INDI_ERPM_FRZ (default 0.5 s) while armed
  AND the motor's commanded u varied by more than 0.02 (max-min over the same window). Frozen motor = offline for the
  measured path (existing invalid -> modelled fallback with hysteresis); mask logged.
- Alternatives: rpm must change every sample (false trips under eRPM quantisation); all four identical (misses one
  frozen motor); DShot error counter (does not see frozen values); note's thrust-setpoint-std condition (indirect).
- Reason: a spinning rotor whose command moves 2 % of range changes speed by far more than one eRPM step; disarmed or
  constant command can never trip.
- Overturn if: a false trip in any G3/G4 run (vibration x1..5, harsh noise) or a frozen-value injection not caught.

## D-S3-SPTO (S58): rate-setpoint timeout (stage-3 item 3, coded later)
- Decision: on vehicle_rates_setpoint older than MC_INDI_SP_TO (default 0.5 s, PX4 offboard minimum 2 Hz), use zero
  rate setpoint, HOLD thrust, flag + rate-limited warning; no thrust decay (descent policy belongs to commander/outer loop).
- Alternatives: note's 0.2 s + thrust decay at 0.5/s (trips a legal 3 Hz offboard rate stream; a controller-level
  descent policy at unknown attitude); hold everything (stock behaviour).
- Overturn if: G5 shows a stale-setpoint case where held thrust causes loss of control before a commander failsafe.
- S59 note: an offboard body-rate stream at exactly 2 Hz sits at the 0.5 s limit and can trip for 1-2 cycles (rates
  zeroed briefly, recovers on the next message); G5 offboard test flies >= 10 Hz. Coded S59 (T119), see `design/t119_s3_items_s59.md`.

## D-S5-SLICE (S60): stage-5 hover slice scope, parameter name, archive pointer
- Decision: first stage-5 code is a hover slice of architecture A: A1 (in-place rewrite, start by parameter), A2, A3
  (tracking/bypass outside FLIGHT, RAMPUP under bypass = A8), A5, A6, A7, A9 (shell copy of MulticopterPositionControl,
  stock PositionControl/Takeoff libraries), A13/A14 (LIB entry at a_ref). Deferred to the next slices: A4 XY-margin
  port (slice uses tilt limit + collective clamp), A10/A15 acceleration-only groups, decision-2 remedy (A11: chosen
  after the thrust-gap flight on this slice).
- Last commit of the archived external-mode module before the rewrite: 41326ec474 (A1 record).
- Parameter: `MC_INDIP_EN` renamed `MC_INDI_POS_EN` (A12 N6, archive meaning differs).
- Alternatives: full A in one step (too large for a $3 session, lesson 21); keep the archived module and test the
  thrust gap on it first (buys evidence on a loop that A replaces, route check 59).
- Overturn: slice hover fails the pre-test gate for a structural reason (not a parameter), or take-off shows the A8
  overturn signs (A12 N5) -> design A8' before continuing.

## D-S3-ATT-STEP (S61): attitude step overshoot under INDI -> rate-setpoint lead (owner note N1 B)
- Finding (`results/stage3_s61/README.md`, 3 seeds): INDI roll/pitch overshoot 12.6-14.2 %, settle 655-870 ms (PID 0 %,
  380-412 ms). Cause: D-RATE-LEAD is feedback-only (addendum S51 said so); closed rate loop tau s^2 + (1 + K tau_c) s + K,
  dominant pole 12.6 rad/s = 79 ms (flight fit 80 ms, a_f = 0.48 nu); MC_ROLL_P 8 on it -> zeta ~0.6 + delay.
- Choice: put the same prediction on the setpoint path: nu = K (r - w) + c r_dot_f, numerator nu - (1 + c) a_f as
  coded, i.e. nu_eff = K (1 + tau_c s)(r - w) with c = lead_scale K tau_c as coded (same bound kMaxLeadGain), r_dot_f = derivative of the rate setpoint through a first-order
  filter (tau ~ 10 ms) and a magnitude clamp, off when landed or when the setpoint path is reset (mode switch, timeout,
  first cycle) to avoid an impulse. Closed rate loop -> K/(s + K) with tau_c = plant tau. Feedback loop unchanged, so the
  G2 rate-break margins (M3a) are unchanged; only the setpoint path and the attitude loop change.
  Model prediction (attitude step, P 8): overshoot 0.6 %, settle 388 ms; full r_dot feedforward (gain 1 + K tau_c) 0 %,
  705 ms (slower, rejected). No new parameter: gain follows MC_INDI_LEAD, K, ACT_TC (generic, F-3).
- Alternatives: (a) lower MC_ROLL_P under INDI: settle ~600 ms, fails G2-STEP, rejected; (b) raise K_R: rate margins fall
  (S49 sweep, K40 fails); (c) reference model / prefilter on the attitude setpoint: removes setpoint overshoot only, the
  disturbance response stays underdamped; (d) full r_dot feedforward: slower (model 705 ms) and more setpoint-noise gain.
- Open before freeze: second key of the model and of the code; noise of r_dot_f in acro (stick) and in attitude modes
  (G4); attitude-break margin (G2) with the new setpoint path; yaw (G2_Y spin-up term, same form with K_Y).
- S62: coded da64bc26b3 (+ b8866cd4b1). The term sits in the INDI numerator, not in nu: logged nu excludes it, the
  derivative is logged as rate_sp_dot. Flight seeds 1-3: OS 0.2-1.0 %, settle 358-394 ms (model 0.6 % / 388): agrees.
- Overturn if: flight on >= 2 seeds disagrees with the model prediction by > 5 points of overshoot, or r_dot_f raises
  motor-command RMS in hover beyond the G4 limit, or a mode switch shows a setpoint impulse that the reset does not catch.

## D-GAP (S70, PROPOSED; S71 opus r1 BLOCKING `design/dgap_review_r1.md`, amended below; sonnet r2 `design/dgap_review_r2.md` OPEN on wording, fixed S71 -> ACCEPTED for implementation): decision 2 for the outer loop
- Evidence: `results/stage5_s70/README.md` (T156, 1 flight each, seed 1). Position hold, 4 motors x0.85 thrust:
  INDI outer loop standing z error 0.31 m (HTE on) / 0.37 m (HTE frozen); prediction (1-s)g/(Z_P Z_VEL_P_ACC) 0.368;
  stock mc_pos_control 0.01 m (HTE on), 0.06 m (HTE frozen, vel integrator on), 0.37 m (both off). Single motor 0.8:
  INDI 0.19 m. A11 mechanism confirmed: measured collective (mean_u from eRPM) cancels the implicit integral.
- Choice: (d) the rate loop's complementary blend applied to the measured collective: coll_f = coll_meas +
  LP_tb(coll_model - coll_meas), so measured at high frequency, modelled at DC (integral action restored; sag and
  weak motors appear as omega drop and are absorbed). One mechanism in both loops (rate: `setActuatorBlendTimeConstant`).
  tb set from the measured outer-loop margin (G2), not tuned for the gap metric.
- Alternatives: (a) slow per-motor command-to-omega^2 correction applied to the measured state of both loops (more
  machinery, motor-health side benefit; fallback if (d) costs margin); (b) integrator on the acceleration error in the
  module (new state, outer only); (c) stock MPC_*_VEL_I_ACC integrators (stock-tuned, absent in acceleration-only
  setpoint groups A10/A15, leaves a standing acceleration error).
- Overturn: (d) gives < 45 deg phase margin on the INDI acceleration/velocity break at a tb that removes the gap within
  10 s, or the blend reproduces the stage-1 0.1 s blend failure in the collective channel.
  S71 r1 replaced this criterion (item 3 below): the phase cost at crossover is bounded by asin((1-k)/(1+k)) (k = thrust
  scale, ~4.7 deg at 0.85) whatever tb is, so the 45-deg test could not fire. Real risk: a lightly damped HF mode,
  because the model path has no motor lag.
- S71 amendment (answers r1 items 1-5; the r1 BLOCKING finding was that the rate-loop blend, `indi_rate_control.cpp`
  :336-345, SNAPS its state to the instantaneous gap when landed / blend off / telemetry invalid, against A16):
  1. Blend state b = LP_tb(coll_model - coll_meas), kept in u units, bounded (|b| <= 0.3), logged in indi_pos_status.
     Edges: b is FROZEN (held, not reset) on ground (landed / maybe_landed), at A3/A8 bypass and e7 edges (A16);
     the module's reset() does not touch b; while mean_u is invalid (telemetry loss or frozen) b is frozen and
     coll_f = coll_model; while the collective is clamped (module limit or allocator collective-saturation flag) b
     is frozen (anti-windup; if the allocator exposes no collective-saturation flag, the module's own clamp and
     the measured mean_u at its limit are used). b starts at 0 at boot only (S153: at every arm, D-PREFREEZE-R1 F2). Recovery: when the freezing condition
     clears, b resumes integrating from its held value (no snap, no reset), and coll_f switches back to
     coll_meas + b on the first valid mean_u sample. The rate-loop snap is NOT copied; whether the rate loop
     itself should freeze is filed for the stage-3 safety review (ANOMALIES/STATE).
  2. coll_model = previous clamped collective command (no actuator model), passed through a second delay/LPF path
     parallel to the measured one in `indi_accel_control` so both sides are time-aligned.
  3. Overturn: (d) is reverted to (a) if the measured acceleration-loop response at tb and at tb/3 shows a lightly
     damped HF mode (resonance peak > 3 dB or step overshoot > 25 %), or the G2 velocity-break PM is < 45 deg, i.e.
     if NO tb in the window passes both tests. Window: ~0.3 s (HF mode) to ~2.5 s (gap removed within 10 s). tb is the default 1.0 s unless
     the margin measurement moves it.
  4. MPC_XY/Z_VEL_I_ACC stay 0 under INDI (no double integrator); (d) runs in acceleration-only setpoint groups
     (A10/A15) too, since it acts on the collective, not on the velocity error.
  5. Lesson-20 tests: unit test on a plant with thrust scale 0.85: steady collective error after 10 tb is
     < 0.01 (u units) with tb = 1 s, and >= 0.9 (1-k) with tb = 0 / blend disabled (negative control). Freeze
     tests, each asserting b unchanged (|db| < 1e-6) across the edge and resuming without a step afterwards: landed
     edge, telemetry-loss edge and its recovery, module reset() call, collective clamp, A3/A8 bypass, e7. Each test
     is checked by breaking the rule once (snap or reset b) and seeing it fail. Flight check: gap085_indi_htoff and
     loss08_indi standing |dz| < 0.06 m (the stock result with its integrator); land/re-take-off with the gap
     present: |b| after re-take-off within 10 % of its pre-landing value and max |dz| in the first 5 s after
     take-off < 0.15 m.

## D-RATE-BLD (S73, ACCEPTED S79; precondition 2 settled S75 by D-RATE-BLD-EDGE): decision 2 for the rate loop = the existing complementary blend, ON by default
- Evidence: A-33 (`results/stage5_s73/README.md`). With MC_INDI_ACT_BLD = 0 (firmware default) one motor at 0.8
  holds a 10.4 deg standing attitude error (rate error ~1 rad/s) because measured actuator state removes the
  integral action (lesson 9). Blend 0.3 s and 1.0 s both remove it (sp-vs-actual 0.05 / 0.06 deg).
- Alternatives: (i) blend ON (one mechanism with D-GAP, `setActuatorBlendTimeConstant`); (ii) slow per-motor
  correction of the command-to-omega^2 map (learns the weak motor directly, also absorbs sag, but a new estimator
  with its own margins and landed/telemetry-loss edges); (iii) an explicit rate integrator on nu (duplicates the
  attitude-loop job, windup under saturation). Choice (i): already coded, tested, and shared with D-GAP.
- Value: proposed default 1.0 s (same tb as D-GAP; smaller post-event transient than 0.3 s, 0.046 vs 0.107 m, one
  seed). Before the firmware default changes: (1) rate-loop M3a margins at tb 1.0 and 0.3 (lesson 10: stage-1 0.1 s
  crash unexplained; margins must show why 0.1 fails or that it does not); (2) the snap-vs-freeze edge of the rate
  blend (D-GAP r1: `indi_rate_control.cpp` snaps its state to the instantaneous gap when landed / off / telemetry
  invalid) settled and break-tested; (3) a unit test with a weak-motor closed-loop plant that fails with tb = 0.
- Overturn: margins at tb 1.0 below the G2 thresholds, or a G3 pre-test where the blend's DC model path diverges
  (G1 error x2, telemetry loss) -> option (ii).
- S76: precondition 1 met at 800 Hz roll (`results/stage3_s76_bld/README.md`): PM 68 deg, GM 16 dB, DM 43-46 ms at
  tb 1.0/0.3/0.1, no tb effect (blend corner below the 4 Hz crossover); the stage-1 0.1 s crash is not a rate-loop
  margin at hover on this airframe. Open: 400 Hz, D-GAP velocity-break items, A-34 (PM shift vs S57).
- S77: preconditions 2 and 3 met: edge break tests and a weak-motor closed-loop test (tb 0: 0.25 rad/s standing
  error, tb 1: 1.6e-5) committed 499e1df991, each break-checked (`results/stage3_s77_tests/README.md`). A-34 traced
  to the setpoint lead da64bc26b3, not the blend (`results/stage3_s77_a34/README.md`). Left before the default
  changes: the D-GAP velocity-break items. 400 Hz flown S77 (`results/stage3_s77_400/README.md`): PM 70 deg,
  GM 13.3 dB, DM 51 ms at tb 0 and 1.0: precondition 1 met at 400 and 800 Hz (roll).
- S79: ACCEPTED, firmware default MC_INDI_ACT_BLD 1.0 s (a94d5c181a). The D-GAP velocity-break items concern the
  outer loop's own blend, not this rate-loop default (route check 79); they stay a D-GAP precondition.

## D-RATE-BLD-EDGE (S75, DECIDED): rate blend restarts at the instantaneous gap; D-GAP keeps its freeze
- Question (D-RATE-BLD precondition 2): the rate blend (`indi_rate_control.cpp` 5d) sets `_blend = t_gap` whenever
  it is not active (measurement not in use, tb = 0, landed) and `reset()` zeroes it; D-GAP freezes its bias `b` on
  every edge. Should the rate blend freeze too?
- Analysis (code read S75, survey `design/rate_blend_survey_s74.md`): the two states are different objects. The
  rate `_blend` is the low-pass part of a complementary filter, output `t_f_meas + LP(t_model - t_meas)`; its correct
  initial value is the current gap, which already contains any steady gap (weak motor, sag), so restarting there is
  bumpless (output = model at the switch) and loses nothing. D-GAP's `b` is a learned bias of the thrust model that
  cannot be re-derived from one sample, so it must be held. While the blend is inactive the output is the model path
  (or pure model when landed: `t_f_meas + t_gap`), which keeps the integral action of model-feedback INDI.
  `reset()` zeroing `_blend` is harmless: `resetStates()` also zeroes `_meas_valid_cycles`, so the next 20 cycles
  track the gap before the measurement is used. Frozen-but-valid telemetry is a separate item (stage-3 frozen
  detection), not a blend edge.
- Choice: keep the current semantics (track/snap when inactive, freeze the integrator on maybe_landed, hold on the
  fault path). No firmware change. Alternatives: freeze on loss/landed (D-GAP style: a bump of the high-frequency
  gap at recovery, no benefit since the steady gap is re-captured at once); one shared helper with D-GAP (would force
  one semantics on two different states).
- Remaining for D-RATE-BLD: break tests of these edges in the unit tests (recovery after loss with a steady gap:
  no step in t_f; landed->airborne: no step) and the weak-motor closed-loop test that fails with tb = 0.
- Overturn: a flight or unit test showing a torque step at telemetry recovery or take-off larger than the
  high-frequency gap, or a G3 telemetry-loss run whose post-recovery transient exceeds the G3 limits.

## D-G2-PINJ (S82): outer-loop break injected at the INDI stage input, bench parameters MC_INDI_PINJ_*, off by default
- Choice: d (Schroeder multisine, generator copied from the rate module's module-local IndiInjection) is added to
  the stock position-loop acceleration output c; u = c + d is the INDI stage's a_ref, so the thrust vector, previous
  thrust command, D-GAP blend model path and jerk difference all use u. L = -G_cd/G_ud is the velocity/position loop
  with the INDI acceleration loop closed (serves the D-GAP velocity-break overturn test). With AX = 0, u == c.
- Alternatives: d at the stage output (thrust/collective): that is the INDI acceleration-loop break, still needed
  for G2 as a second injection point; injection in mc_pos_control (O-11 zero diff, excluded).
- Overturn if: the AX = 0 flight is not bit-identical to the build without injector, or the measured L disagrees
  with the linear model beyond the G2 tolerance without an explained cause.
- S84 addendum (D-G2-PINJ-OUT): MC_INDI_PINJ_PT 1 moves d to the stage output (u_o = t_c + d to the attitude
  setpoint; library previous command set from the applied collective, setAppliedThrust). This break closes every
  path through the plant input, so with a matched actuator model the INDI incremental terms cancel and L is
  dominated by the outer loops; the INDI-specific part (mismatch, D-GAP blend) is read above ~3 Hz. Alternatives:
  break inside the library between t_f and t_c (isolates INDI's mismatch loop but is not a physical loop-break
  point), or none (G2 would lack the plant-input cell). Overturn if: the output-break L at crossover differs from
  the input-break L by more than the G2 tolerance without an explained cause, or the second key finds the applied
  command and the library state inconsistent.

## D-HOLE-EXCESS (S88): log-hole limit per topic, as excess over the nominal period (tool-spec fix, G1/G2 evidence)
Max hole per topic from RAW timestamp gaps, before duplicate cancelling (T184 escape: a k=2 gap next to a duplicate
left the list). A gap is a hole when gap - median(raw dt) > 10 ms; count checks unchanged. Reason: a flat 10 ms
failed an 89 Hz topic (period 11.2 ms) on one 18.75 ms gap with nothing lost. Alternatives: flat limit (rejected,
rate-dependent), limit in periods (rejected: at 400 Hz one period is 2.5 ms, too strict for the analysis).
Effect: s86 pt0_ax3_r800_s2 FAIL->PASS; 27 other cells unchanged (results/stage5_s85_holes/fixes_s88.md).
Overturn if: a cell passing under this rule shows a coherence or margin defect traceable to a logging gap.

## D-HOLE-FREEZE (S89)
hole_report.py frozen at 688f198ab2 for G2/G3 evidence. All serial G2 outer cells PASS (results/stage5_s85_holes/rerun_s89.md).
Alternatives: keep fixing open T188 minors (max_excess under-reported below 1.5x median: report only; median-0 topic
raises loudly). Reason: route check 89, five sessions of tooling with no gate change. Overturn if a hole_report verdict
is shown wrong on raw timestamps of a gate log, or a loud error blocks a gate cell.

## D-GATES-G3G8 (S94)
G3-G8 test text frozen in GATES.md "G3-G8 FINAL (S94)" with 8 orchestrator decisions: no quota on G3 accuracy items
(every miss in a valid run fails and is explained), owner-floor ranges not narrowed (delay line and GNSS latency hooks
to build), G4 limits fixed from sources before any G4 measurement, G6 full G3 on the worst-converged identified set.
Alternatives: 95 % quota on accuracy items (rejected: weakens "within stated limits"); freeze thresholds after the
pre-test (rejected: fits the test to the result); full G3 per wrong start (10 x 300 runs, cost). Overturn: owner
answer on G6 sample size, or a G3 pre-test spread > 1/3 of a limit (then owner question, no silent change).

## D-ALTCTL-Z (S97): INDI serves climb-rate-only modes (ALTCTL) on the vertical axis only
F-2 requires ALTCTL on the INDI stack; today want_indi needs position or velocity control, so ALTCTL bypasses INDI.
Decision: want_indi also accepts flag_control_climb_rate_enabled; when neither position nor velocity is controlled the
stage runs z-only: the thrust direction is the stock one (stick tilt, unchanged pilot feel), the collective comes from
the INDI vertical increment t_cz = t_fz + (a_cz - a_fz), collective = t_cz / dir_z, limits as usual; omega_ff = 0.
Alternatives: full 3-axis stage with a_ref xy = stick acceleration (rejected: INDI cancels measured drag in xy, so with
centred sticks the vehicle keeps its ground speed indefinitely instead of slowing, a change of ALTCTL semantics);
leave ALTCTL on the stock integrator (rejected: F-2, and lesson 9 gap then handled only by PID I).
Overturn: a G5 ALTCTL flight with a z transient or oscillation at the mode switch, or the owner asking for INDI xy in
ALTCTL.
Scope note (T205): want_indi accepts any climb-rate-only mode, so the DESCEND failsafe (and any other climb-rate-only
nav state) also runs the z-only stage. Intended: F-2 covers failsafes, and DESCEND has the same semantics as ALTCTL
with neutral sticks. G5 flies it.

## D-G7-HARNESS (S98): module-level tests of mc_indi_pos_control via extracted pure helpers, SITL for wiring
- Problem (T205 MAJOR 6): the module's decision logic (want_indi flags, z_only derivation, the T203 pre-update
  integrator gate with its age constant and validity checks) has no test; G7 asks for module-level tests that fail
  when a behaviour is broken.
- Options: (A) uORB functional gtest that instantiates McIndiPosControl (heavy: work queue, parameters, many topics;
  no precedent in the stock MC modules); (B) move the pure conditions into a small header in the module (precedent:
  IndiPosInjection.hpp + IndiPosInjectionTest.cpp, px4_add_unit_gtest) and unit-test them, the module calling them
  unchanged; (C) SITL flights only.
- Decision: B now (one sonnet task after T206), C for the wiring (G5 flights already exercise it). A is not built
  unless a G7 reviewer finds a wiring defect B and C both miss.
- Overturn if: a defect is found in the glue between the helpers and uORB that neither the unit tests nor the G5
  flights caught.
- Amended S98 per route check 98: implementation of B deferred to stage 7 (G7 packaging); until then the module
  logic is covered by G5 SITL flights. No further coverage tasks before the G5 pre-test.

## D-G3-SAMPLER (S108)
Sampler `bench/g3_sample.py` choices (details design/g3_sampler_s108.md): saturation only in corner C3 (10 of 300
runs; GATES text "10 % of runs (inside the corner set)" contradicts C3 = 10 runs; it is a beyond-range widening, class (b),
so 10 runs suffice); wind steady 0-5 m/s drawn in every run as the factor table says, so "calm" limits apply only where
the draw is near 0 (to settle in g3_checks: calm = steady < 1 m/s and no gust); pre-test = 15 grouped extremes + 5 sampled.
Alternatives: 30 saturation runs outside corners; wind in a fraction of runs. Overturn: second key or pre-test shows the
calm/wind split leaves item 3 calm limits untested, or the owner reads the saturation share as 30 runs.

## D-G3-SAMPLER-K108 (S109): resolution of K108 MAJOR findings
- M1 saturation share: kept at 10 runs (C3), per D-G3-SAMPLER. No change.
- M2 gust: whenever wind is drawn, gust amplitude >= 1 m/s above steady and total peak <= 9 m/s (owner cap): draw
  peak U[3, 9], then steady U[0, min(5, peak - 1)]; C4 pins steady 5 and draws peak U[6, 9]. Alternative: gust on top of
  steady (total could reach 10 > owner 9 m/s cap). Overturn: owner reads the 9 m/s as gust amplitude, not total.
- M4 G1 error: the drawn factor e in [0.5, 2] (log) IS the realised controller/plant ratio (spec S64 text). The rate-loop
  plant G1 scales as 1/inertia_scale per axis, so the controller G1 multiplier written to the run is e / I_scale
  (plant G1 = G1_nom / I_s, controller = k G1_nom, ratio k I_s = e). Mass does not enter the rate-loop G1. Dynamic
  thrust loss (sag, weak motor) lowers plant G1 further during the run; it is a separate G3 axis and is recorded, not
  compensated. The run record holds e, I_s, k. Alternative: multiplier on nominal (realised ratio 0.35-2.6, outside
  the owner range). Overturn: an identified G1 on a variant model disagrees with G1_nom / I_s by more than 10 %.
- M3: the self-test gets a guard for every surviving mutation listed in K108 (asym log law, GNSS latency law,
  mismatch sign range, sag/weak law, weak/loss motor index spread, loss/frozen durations, sag ramp).

## D-G3-STICK-FACTORS (S117)
- Rule: in mode stabilized or acro the sampler draws only attitude/rate factors (G1, tau, asymmetry, delay, mass, inertia, telemetry, vibration, GNSS); thrust_sag, saturation, weak_motor and wind are set to nominal "off" with `not_drawn`. Corners C2, C3, C4, C6 (pinned sag, saturation, wind, weak motor) are forced to position (`mode_forced`); pretest extremes x_sag, x_weak, x_saturation, x_wind already fly position. C1, C5 and free draws keep the drawn mode (RNG order unchanged).
- Reason: S116 ladder (results/g3_ladder_s116/README.md): PID and INDI both trip the height watchdog with sag 0.7 / weak 0.8 in stabilized stick (open-loop collective, no altitude hold), so those runs test the scenario, not the controller.
- Alternatives: draw everything in every mode and count watchdog trips as scenario failures; add altitude hold to the stick scenario; give stick runs altctl.
- Consequence: thrust and wind coverage only in position-mode runs (about 70 % of free runs plus the thrust/wind corners). altctl/posctl stick scenarios are not in MODE_MIX and stay out of the first probe batch until metrics.py has a reference/window for them (RC113 stop rule).
- Overturn: a stick scenario with closed-loop altitude (e.g. altctl) enters the batch; thrust factors can then be drawn there.

## D-G3-STICK-PILOT (S117; implemented S118 880a83c63b; pre-test T118 PASSED S119, decided)
Stick scenarios get a simulated pilot in the runner: a slow altitude PI on throttle (about 0.2-0.3 Hz, applied
around the hover throttle) in stabilized and acro, and in acro an attitude-levelling term (rate command = stick -
k x attitude, k about 1-2 /s) so the pilot behaves like a human holding the vehicle. Reason: S117 probe run_000 (acro)
sank 3.5 m with INDI and 2 m with PID in the same window, PID then held 32 deg tilt and climbed to 159 m: the open-loop
stick scenario tests chaos, not the controller (results/g3_probe_s117/README.md). Alternatives: drop acro from G3
(F-2 requires acro, G5 then carries it alone); widen the watchdog (weakens the test); stick input on rate only with an
external altitude hold (no PX4 mode does that). With the pilot loop, thrust factors may be drawn again in stick modes
(overturn condition of D-G3-STICK-FACTORS). Overturn: the pilot loop bandwidth interacts with the controller under
test (pilot loop closed > 1/5 of the attitude bandwidth), or a human-pilot model from the literature disagrees.
S118 addendum: pilot active from the manual-mode switch (neutral rows included), not only in the stick segment (v0
flight tripped in the neutral segment); integral clamp = thr0, total thrust clamped to the stick range (K118
MAJOR-1). RC118 time-box: if acro idx 0 fails for INDI and PID with the pilot, acro is G3-unprobed and G5 carries it;
alternative kept (RC118 sec 3): stabilized/acro as stick-step-and-release recovery scenarios without a pilot.
S119 result (results/g3_pilot_s118/README.md): idx 0 (acro), 21, 49 fly the full window with INDI and PID; segment
altitude means 4.5-6.2 m vs 5 m, acro tilt 0.0-0.1 deg before LAND; stabilized vz follows the demand (corr 0.99,
gain 2.0-2.2, same INDI/PID), so the pilot does not cancel the input (K118 MAJOR-2 closed by measurement).

## D-IDENT (S119 proposed, S120 DECIDED: owner Q6 answer B): identification concept (decision 3) and default set (decision 4)
- Choice proposed: `design/ident_concept.md`. One closed-loop-aware estimator family (IV regression on measured
  rotor speed, injected multisine as instrument, intercept, saturation excluded) for G1/G2_Y, actuator fit for
  ACT_TC/W_MAX/thrust curve, correlation lag for ERPM_DLY; MC_INDI_DELAY computed from filters. Before identification
  INDI flies a conservative ident configuration (gains halved), full gains gated by an ident-status parameter.
  Defaults: bandwidth gains transfer; physical parameters have conservative ident defaults only.
- Alternatives: A ident under PID; C offline-only ident, refuse to arm; D online adaptive (see note sec 3).
- Overturn: note sec 5 (M1 vs derived > 15 % unexplained; ident gains not holding 6 dB/45 deg at G1 x0.5; no
  convergence to 10 % from x2/x0.5 starts).
- S120 owner (Q6 = B): INDI flies its own manoeuvre in the ident configuration. Acceptance conditions, each a
  test before the procedure counts: (i) start independence, SITL ident from G1 x0.5/x1/x2 gives the same estimate
  (spread <= 10 %) and each within 10 % of true quad5in (estimate following its start = B fails); (ii) multisine band
  chosen against the halved-gain bandwidth, per-axis instrument strength (first-stage F) and CI reported, weak
  instrument = failed ident; (iii) regressor and regressand through the same filter and delay, deliberate-mismatch
  self-test must fail; (iv) four independent excitation directions, regression conditioning reported; (v) once in
  SITL, same estimator on a PID-flown manoeuvre agrees within tolerance. SITL validates the estimator only.

## D-IDENT-J (S125): Hansen J is a reported diagnostic, not an acceptance gate of the ident fit
- Fact (K125, design/key_k125_fix_k124.md): the J/df <= 20 gate passes every real log (J/df 14.8-15) and cannot
  reject; J/df ~15 means the static model alpha = G1 u + c is rejected across instrument lags on every SITL log,
  while G1 lands within 0.6 % of the derived value from x0.5/x1/x2 starts and at halved gains (fit_s124.md).
- Choice: keep J and the min-J latency shift in the output and the evidence tables, drop "J/df <= 20" from the
  pass list wording (it stays as a printed flag). Acceptance rests on robust F, CI, interior latency shift, filter
  chain match, excluded fraction, and D-IDENT (i) start independence against truth.
- Alternatives: tighten J to a chi2 critical value (fails every correct real log: not a usable gate); keep the 20
  threshold (a gate that cannot fail, K125 says so).
- Likely cause of the misfit (open, K124 MAJOR 7): regressor is a zero-order hold of actuator_torque_measured
  (new value every ~2.4 samples), plus unmodelled actuator lag in u_meas. Overturn if: a held-regressor-free fit
  (interpolated or rpm-rate regressor) drops J/df below ~3 and moves G1 by more than its CI, or a G1 x0.5/x2 plant
  variant (true G1 changed, not the start) is identified outside 10 %.

## D-IDENT-STOP (S126, from RC126): identification frozen until stage 5 has multi-mode code
Decision: no further estimator work before the stage-5 build. Roll/pitch ident stands (within 0.8 % of derived).
Yaw: firmware keeps the derived G1_Y 205.3 (source chain design/a43_closing_s126.md); the production yaw fit is
known biased -20 % by the omitted damping term (A-43 closed) and is fixed before G6 (probe V3: rate regressor +
matched grid, K126 MAJORs; A-44 tracks the +3/+7 % residual). Stopping rule for that fix: G1_Y within 5 % of the
source value on two logs, then stop. Note: probe V3 met D-IDENT-J's overturn trigger on yaw (J/df 2.6, G1 moved
beyond CI): J did detect a model error; re-decide J's role in the same pre-G6 fix.
Alternatives: fix the yaw fit now (1 session, delays stage 5 again); drop yaw identification and derive it (breaks
D-IDENT (i) for yaw). Overturn if: G5/G3 probes show the yaw loop sensitive to a 20 % G1_Y error, or the owner asks
for complete identification before stage 5.

## D-DEFAULTS-FW (S128): firmware defaults and ident-status gate (implements D-IDENT "full gains gated by an ident-status parameter")
- Choice: new int param MC_INDI_ID_OK (default 0). 0 = not identified: the module scales the rate bandwidth gains
  MC_INDI_K_R/K_P/K_Y by 0.5 (pure lib function, unit-tested); 1 = identified, gains as set. Firmware G1_R/P/Y/G2_Y
  defaults move to the quad5in derived values (1757/1640/205/27, defaults_s127.md): a G1 above the true value lowers
  the effective loop gain (gain x G1_true/G1_set), so the reference values are the conservative side for every
  larger airframe, while the old 320/210/30 would multiply the loop gain 5-8x on quad5in. W_MAX stays 0 in firmware
  (pure airframe quantity, 0 = modelled path) and is set to 2700 in the quad5in airframe file. ACT_TC stays 0.05
  until the 1-flight pretest of 0.033 (K127 MAJ2). Bench runs that intend full gains set MC_INDI_ID_OK 1.
- Alternatives: (a) keep generic low G1 defaults (rejected: aggressive side); (b) refuse to arm until ID_OK=1
  (rejected by D-IDENT B: INDI must fly its own ident); (c) scale gains inside the lib config struct by a
  user-visible multiplier param (rejected: one more tunable, not a status).
- Overturn: G2 cells at ID_OK 0 below 6 dB/45 deg on quad5in at G1 x0.5 start; or G6 outlook airframe whose true G1
  exceeds 1757 (then defaults are no longer the conservative side for it).
- S128 amendment (pretest results/act_tc_s128): ACT_TC 0.033 and 0.05 both fly hover and step_roll on quad5in at
  ID_OK 1 (hover indistinguishable; step motor-command activity 20-25 % lower at 0.033; one seed). quad5in params
  file takes 0.033 (model tau, ref_airframe_model.md). Firmware default stays 0.05: an assumed actuator faster than
  the plant is the aggressive side (lesson 8, H5), so the slower value is kept for unidentified, larger airframes.

## D-STAGE-STALE (S130, F-1, closes the in-flight bypass of g5_build_list.md section 0)
SUPERSEDED in part S134 by F-7 / D-F7-GROUND: the `want_indi` false stock path for landed/ramp is removed; (a) and (b)
stand.
- Context: in flight with the stage requested (`want_indi`), stale attitude/acceleration, non-finite a_ref, rate
  < 5 Hz or `IndiAccelControl::update` false made IPC publish the stock attitude setpoint and re-engage the stock
  velocity integrator (IPC:287-295, 851): a PID fallback, against F-1. The start-up `|| mc_pos_control start` is
  removed (D-start-fallback, S12, had decided it but rc.mc_apps still carried it).
- Decision: once `want_indi` is true the stock thrust is never published and the stock integral stays reset.
  (a) Acceleration stale or non-finite: the stage runs on the MODELLED specific force f_b = (0, 0, -G c_prev) with
  mean_u invalid and the blend held. With measured = modelled the increment reduces to the model inversion
  t_c = a_ref - g of the same a_ref (the O-5 modelled-fallback rule applied to the acceleration channel).
  (b) Attitude stale/invalid, a_ref non-finite, rate < 5 Hz or update false: hold the last INDI attitude setpoint
  and thrust (zero-order hold); the attitude controller is equally blind in these cases.
  Each degraded cycle is flagged in `indi_pos_status`; a degraded state lasting > 0.5 s is reported (instrument).
  `want_indi` false (disarmed, landed/ground contact, takeoff state < flight, manual modes) keeps the stock path:
  ground handling and the takeoff ramp, where the measured acceleration contains the ground reaction and INDI cannot
  act. T3/T4 measure the edges.
- Alternatives: hold-last for every case (rejected: open loop in thrust during a long accel outage, the P/D loop
  could not act); refuse to fly / force failsafe (rejected as sole remedy: the estimator failsafe already handles the
  loss of attitude; the stage must still output something until it acts); keep the stock bypass (rejected, F-1).
- Overturn: a G3/G5 run where (a) diverges while the stock mapping would not, or the owner classing the takeoff
  ramp as a PID fallback. UNVERIFIED: arming is not refused when the INDI module fails to start (commander zero diff).

## D-HANDOVER (S132, closes the cause of A-45): bumpless transfer of a_ref at bypass -> INDI
- Cause (design/a45_cause_s131.md, S132 section): on the first stage cycle `want_indi` zeroes the stock velocity
  integrator, which during the takeoff ramp held +2.67 m/s^2 (z, down). a_ref steps -0.61 -> -3.28 m/s^2 and INDI
  delivers it: 2.67/g x hover 0.137 = 0.037 predicted vs 0.035 measured. The 180 ms without `indi_pos_status` is the
  logger subscribing late (first publication), not a bypass.
- Decision: on the first stage cycle after bypass, add o = a_bypass_last - a_ref to a_ref and decay it as
  exp(-t/tau), tau = 0.5 s (2/MPC_Z_VEL_P_ACC at the default 4; slower than the vertical velocity loop so the
  0.1 s handover step is < 10 % hover). All three axes. Not an integrator (fixed decay, no error input): F-1/D-GAP
  unchanged. Pure class `HandoverBlend.hpp`, unit tested.
- Alternatives: keep the stock integrator and let it unwind (rejected: D-STAGE-STALE A2, two gap removers); slew-limit
  the collective (rejected: acts on the output, hides any later real step, axis-blind); start INDI already in rampup
  (rejected: ground reaction in the measured acceleration).
- Overturn: G5 take-off/mode-switch transient still > limit, or a G3 run where the decaying offset delays recovery.
SUPERSEDED S134 by F-7 / D-F7-GROUND (overturn condition met: owner classes the ramp stock path as a fallback). With
no stock integrator there is no bypass -> INDI edge; HandoverBlend is removed once nothing uses it.

## D-F7-GROUND (S134, F-7): INDI law from arming; ground and ramp handled by the modelled specific force
- Decision: the stage runs whenever armed in a position-controlled mode. While on ground (takeoff state < rampup, or
  flight with `ground_contact`/`maybe_landed`) and during rampup, the stage uses the MODELLED specific force
  (existing D-STAGE-STALE (a) path: f_b = (0,0,-G c_prev), gap remover frozen, mean_u invalid). a_ref comes from the
  same stock setpoint chain: on ground the stock +100 m/s^2 down setpoint gives minimum thrust; in rampup the stock
  vz ramp from -g/MPC_Z_VEL_P_ACC gives a collective rising from 0 by model inversion. From flight without ground
  contact: measured f_b, gap remover runs. Stock velocity integrator reset from arming; stock thrust never published.
  Removed: HandoverBlend, bypass hover-thrust sync, the `want_indi` false stock branch.
- Edge step predicted = thrust-model error at the edge (measured - modelled specific force), a few % of hover with the
  identified model (S128 defaults).
- Alternatives: keep a decaying offset at the edge (only if the measured edge step exceeds the limit); blend f_b
  modelled -> measured over tau (same, second step); estimate the ground reaction (rejected: complex, F-9).
- Overturn: G5.4 edge step > 10 % hover or dip > 0.3 m on any seed; landed/ramp windup seen in a log.

## D-KY (S137, decision 4, fixes the G5.1 acro yaw failure): default MC_INDI_K_Y 10 -> 20 rad/s
- Cause (log, results/g5_g51_s136 + g5_g51_ky20_s137 README): yaw t90 0.23 s = first-order lag 1/K_Y at K_Y 10;
  no motor saturation (0.08-0.19), YAW_CUT 0. First-order arithmetic over the G5.1 windows: 15.5 deg/s predicted,
  15.0-16.0 measured. K_Y 10 was inherited from the archive defaults, never justified; roll/pitch use 20.
- Decision: K_Y 20 (same bandwidth as roll/pitch, D-DEFAULTS bandwidth transfer). Predicted RMS 4 deg/s.
- Alternatives: K_Y 15 (predicted 7.7, too close to 10); yaw-specific G5.1 limit (gate change, owner question,
  rejected: the airframe has the authority); yaw setpoint shaping (more code, F-9).
- Cost: yaw torque peak doubles on a 200 deg/s reversal (lowest motor 0.044 at hover 0.137 vs 0.083 at K_Y 10).
- Overturn: a G2 rate-yaw or attitude-yaw cell below GM 6 dB / PM 45 deg at K_Y 20; yaw saturation (motor at the
  lower limit) in G3/G5 runs that K_Y 10 did not saturate.

## D-A18-REOPEN (S140, 2026-11-20): G5.5 trajectory failure re-opens A18 (flatness jerk feed-forward)
- Evidence: G5.5 o1 s1 with matched GNSS (results/g5_g55_s140_gnss): estimate vs truth 0.05 m, but truth lags the
  setpoint by 160 ms (horiz RMS 0.78 m at zero shift, 0.47 m at best shift; limit 0.5); o2 0.93 m. Module runs
  `setFeedforward(false)` (McIndiPosControl.cpp:57): omega_ff = 0, so commanded acceleration is realised through the
  attitude loop (1/MC_ROLL_P 8 = 125 ms) plus rate/motor lag. Offboard jerk arrives finite 0, so the a_ref
  difference path is never used either. PID o1: 1.04 m (S139, mismatched GNSS), 185 ms lag.
- Decision: implement A18 as planned in D-outer-arch (jerk -> omega_ff side channel to the INDI rate module), with
  the jerk from the a_ref difference when the field is 0 or NaN in offboard; one-page design note first, two keys.
- Alternatives: raise MC_ROLL_P (shortens, does not remove the lag; stock tuning); lower the trajectory (weakens
  the test, rejected); accept the G5.5 fail (only if A18 shows no gain).
- Overturn: A18 on o1 gives < 0.1 m RMS gain (above the same-seed spread) or breaks a G5 mode edge.
- S141 outcome: A18 implemented (7e58bea57c). o1 s1 0.776 -> 0.590 m, o2 0.933 -> 0.793 m: gain > 0.1 m, kept. Rows still
  FAIL; residual lag 140 ms. Overturn of the G5.5 o1-o4/o7 limits is NOT considered; next: split the lag.

## D-A18-SOURCE (S143, 2026-11-20): G5.5 residual lag re-opens the A18 feed-forward model (drag), not the jerk source
- Evidence: results/g5_g55_s141_a18/lag_chain_s143.md (phase fit at w, self-test 100.1 ms on 100 ms): setpoint
  arrives undelayed (3 ms); a_c already lags the analytic accel 97/129 ms (large/small axis); attitude+thrust+plant
  add only ~20-40 ms. Truth fit a = 1.015 tilt_accel - 0.514 v (sim rotorDragCoefficient): the drag term is ~0.6 of
  the accel amplitude at w 0.85 and 90 deg out of phase. The flatness FF (a_ff, omega_ff = j/g) has no drag, so the
  stock vel/pos feedback carries it -> lag. omega_ff also misses d(drag)/dt = D*a (explains its misalignment).
- Route check 143 suggestion "runner sends trajectory jerk": not possible, MAVLink offboard has no jerk field.
- Decision: test the hypothesis first with one probe flight, firmware-free: runner adds D*v_ref to the sent accel
  (probe-only flag, never gate evidence). If o1 RMS drops by > 0.1 m: add a linear rotor-drag term to the module FF
  (a_ff + D v_ref, omega_ff from j + D a_ref; Faessler 2018), D a physical parameter identified from cruise data
  (body-xy specific force vs body velocity), default 0 = today's behaviour; INDI increment absorbs the residual.
- Alternatives: raise stock xy vel/pos gains (shortens, does not remove; tuning); trajectory jerk via uXRCE-DDS
  (does not fix the drag gap); accept FAIL with data.
- Overturn: probe gain < 0.1 m, or D identified from data differs from the truth fit by > 30 %.
- S143 outcome: probe results/g5_g55_s143_drag (o1 s1, D 0.514): horiz RMS 0.590 -> 1.111 m, overshoot (truth amplitude
  1.27/1.20): drag FF REJECTED (overturn met). Reading: the INDI increment already removes drag through the measured
  specific force; the drag-corrected stage delays of lag_chain_s143.md are therefore not trustworthy beyond "a_c lags".
  Per route check 143: lag chase STOPPED. G5.5 o1-o4/o7 recorded FAIL (probe) with data; the residual lag sits in the
  stock-PositionControl feedback that produces a_c (D-outer-arch base A, accel_only). Re-opening that is an
  architecture change: owner question only if G5.5 is still FAIL at the freeze re-fly.

## D-GAP-G510 (S150, 2026-11-21): G5.10 altitude-loss failure re-opens D-GAP (blend TB and bound), not the test
- Evidence (results/g5_g510_s148/s1, indi_pos_status read S150): after the 0.274 thrust drop the blend b rises
  0.016 / 0.113 / 0.243 at +0.25 / 0.75 / 1.25 s (LP with MC_INDI_POS_TB 1.0 s) and clamps at kMaxBlend 0.3 from
  +1.5 s to REC; altitude minimum at +1.7 s. Gap to absorb at hover: u_model 0.5 - mean_u 0.137 = 0.36 > 0.3, so the
  clamp also leaves a standing error (0.4 m low at REC). Until b catches up, the collective is carried by the stock
  z-loop error (a_c down to -17 m/s^2): lesson 9 in the thrust channel. THR_SC scales rotor speed (sqrt, on the
  outputs, GZMixingInterfaceESC.hpp:98), so mean_u sees the drop: a command/omega^2 gap, the D-GAP case.
- Candidates: (1) lower TB (faster DC restoration; limited by the outer acceleration-break margin, D-GAP risk of a
  lightly damped mode); (2) kMaxBlend sized to the largest gap the gates ask (G5.10: 0.36 at 2x hover, so >= 0.5);
  (3) D-GAP alternative (b), integrator on the acceleration error. (1)+(2) keep one mechanism and are tried first.
- Test: probe TB 0.3 s, seed 1 (results/g5_g510_s150). Accept (1) only with G2 outer-cell margin at the new TB.
- Overturn: TB 0.3 s still loses > 2.0 m, or costs the outer-break PM below 45 deg -> candidate (3), or owner Q9 (c).
- Physical floor: with a 0.033 s motor and ~0.1 s INDI response the ideal loss is ~0.1-0.3 m, so 2.0 m is reachable;
  the row is not failed by physics (PID loses > 3 m).
- S150 result: (2) done, kMaxBlend 0.5 (003e25c6d4, key2 MINOR: no negative-side test, deferred G7). (1) TB 0.3 probe
  s1 1.95 m at the old bound. Open: G2 outer-break margin at TB 0.3, then G5.10 3 seeds at TB 0.3 + bound 0.5.
- S151 outcome: ACCEPTED. Outer z accel-break PM 62.7 deg (r400) / 67.3 deg (r800), TB 1.0 ref 63.7 (results/g2_outer_tb03_s151, probe, unkeyed). G5.10 3 seeds alt loss 1.74-1.76 m, back 1.9-2.0 s (results/g5_g510_s151). Default MC_INDI_POS_TB 1.0 -> 0.3 (yaml + bench defaults). Overturn: a G5 re-fly at freeze that fails because of the faster blend (ramp/landing edge), or the keyed margin < 45 deg.
- S151 key2 ACCEPT (results/g5_g510_s151/key2_tb_default.md). xy at TB 0.3: PM 51.4 (vel/pos, S87 floor 49.7) / 65.2 deg,
  GM 16.8 dB. Cost: post-event transient larger than at 1.0 s (D-GAP: 0.107 vs 0.046 m), within G5 limits so far.
- S151 G5.4 probe at TB 0.3 (results/g5_g54_tb03_s151): edge 4.0/4.4 % hover, all limits PASS (= S135 at 1.0).

## D-PREFREEZE-R1 (S153, 2026-11-21): disposition of review r1 F2-F8 (design/prefreeze_r1_stage5.md)
- F2 (blend b reset at arm/disarm) -> SPEC AMENDMENT of D-GAP item 1: b starts at 0 at every arm, not only at boot.
  Reason: G5.9 (written S134, before any test) requires "re-arm: all INDI states zero"; a b learned on a previous
  flight is stale state of unknown validity (battery swap, payload change). Cost: a take-off with a gap carries it
  until LP_tb (0.3 s) absorbs it; the D-GAP check "land/re-take-off |b| within 10 %" applies without a disarm only.
  Alternative rejected: keep b across disarm (conflicts with G5.9). Overturn: a G3/G5 take-off with a weak motor or
  sag failing a G5.4 limit because of b = 0 at the edge.
- F3 (no lib reset on position-control re-entry / Hold exit) -> FIX: reset pending on the
  flag_multicopter_position_control_enabled rising edge and on the Hold -> run edge; held setpoint refreshed at
  re-entry. Overturn: G5.7 S->P / H->P transients worse than the S143 probe (3.6 deg, 3 % thrust step).
- F4 (dt clamp 0.04 makes "< 5 Hz -> hold" dead) -> FIX: true dt up to 0.2 s reaches the library; an interval
  > 0.2 s (rate < 5 Hz) holds, as D-STAGE-STALE (b) states. Alternative (delete the clause, require >= 25 Hz) rejected:
  leaves a silent wrong-dt band. Overturn: hold triggered in nominal SITL flights (interval jitter).
- F5, F6: comment fixes with the F3/F4 change. F7 (stock publish branch reachable while armed with pos/vel/climb all
  false) and F8 (G step HTE vs MPC_THR_HOVER at modelled-force edges): deferred to stage 7 with bound: G5.4 edge steps
  4.0/4.4 % (limit 10 %) include F8; F7 unreachable in any F-2 mode (offboard-accel sets vel). Reopen if a G5 edge
  step exceeds 7 % or a Bypass sample appears in an armed log.

## D-PREFREEZE-R2 (S154, 2026-11-21): disposition of review r2 (design/prefreeze_r2_stage3.md, opus, ACCEPT WITH FIXES)
- F1 MAJOR (INDI module start failure -> armable with no rate/pos controller, only a boot console error): accepted
  residual, same as stock PX4 (a failed mc_rate_control/mc_pos_control start is not refused by commander either);
  F-1 forbids the stock fallback and O-11 freezes commander. Stage 7: error tune + mavlink critical on start failure
  in rc.mc_apps, and a G8 bring-up checklist line ("check both INDI modules run before first arm"). Alternative
  (external arming-check registrant) rejected: needs a surviving module, more code than the risk. Overturn: a start
  failure seen in any SITL or board boot.
- F2-F4 MINOR (jerk-FF gate: fixed 50 ms age -> chatter if the outer loop runs 5-20 Hz; <= 50 ms FF tail after mode
  exit; publisher timestamp): deferred to stage 7. Bound: outer loop runs at 50 Hz nominal in every G5 flight; FF tail
  is inside G5.7 edge limits (3.6-3.7 deg PASS). Reopen if an indi_pos_status interval > 20 ms appears in a gate log.
- F5 MINOR (MC_INDI_ID_OK in-flight gain step; ID_OK 0 gives effective K_Y 10, the value that failed G5.1): freeze
  set flies G5.1 acro yaw also at firmware defaults (ID_OK 0), with the G2 firmware-default cell (STATE 4b).
- F6/F7 (no test for watchdog receipt stamp, rc.mc_apps matrix) and F8 (MC_INDI_POS_EN 1 with MC_INDI_EN 0 starts
  silently): stage 7, D-G7-HARNESS. S95 F4 (frozen-rpm gaps) stays deferred as before.

## D-PREFREEZE-R3 (S155, 2026-11-21): disposition of review r3 (design/prefreeze_r3_parity.md, sonnet checklist)
- 37 rows of module_parity.md: 0 OPEN, 0 SAFETY, 8 PARTIAL MINOR, 6 DEFERRED, 5 N/A, rest CLOSED. No opus key
  (RC154: key only on gaps). PARTIALs deferred to stage 7 with bounds: T2.frozen (one frozen ESC biases module B
  mean_u by <= 1/4 of its error, absorbed by the D-GAP blend; flown by the G3 frozen-telemetry draw), T1.5 (no INDI
  reset on a rates-enabled rising edge; G5.7 mode-edge rows PASS as probes), T3.11 (telemetry-loss warning only;
  O-5 modelled fallback by design), T1.8, T2.fresh. Reopen: a G3 frozen-telemetry or G5.7 failure tracing to them.

## D-FREEZE-6 (S155, 2026-11-21): stage-6 freeze definition
- Firmware: the commit pinned in the "Frozen at" line below (src/lib/indi_*, src/modules/mc_indi_*, gz_bridge). Any
  later firmware change: key2 only (RC154), then the G5/G2 rows it touches are re-flown; the change is logged here.
- Configuration: quad5in, bench/params/quad5in_indi_defaults.params with the runner overlay MC_INDI_ID_OK 1
  (run_scenario.py:1005) = "identified" set; nominal plant matched GNSS --gps-dly 110 --gnss-delay 110.
- Firmware-default cells added (D-PREFREEZE-R2 F5, STATE 4b, lesson 12): G5.1 acro yaw and G2 rate roll 800 Hz at
  ID_OK 0, W_MAX 0, ACT_TC 0.05 (the pre-identification state D-DEFAULTS-FW claims safe).
- Noise: GATES 5b requires the freeze re-fly with the G4 typical profile, so the re-fly waits for
  design/noise_profiles.md + a profile hook check (one pre-test flight); the text is not relaxed to sim default.
- Owner questions: Q8 (a)/(b)/add.2/add.3 and Q9 (a)/(c) scored at option A (recommended); an answer B re-scores or
  re-flies only the affected rows (G5.6, G5.8 3 m/s, G5.9a, G5.10, G5.11).
- Evidence: 3 seeds per row, serial (no parallel docker streams), each checker keyed before its verdict counts.
- Open anomalies touching the frozen code (A-1, A-6 outer loop; A-34/A-35/A-39 margins) stay open rows with
  their bounds; each is closed or re-bounded by the gate run that measures it (G4 for A-6, G2 for A-34-A-39).
- Frozen at: firmware 23acbdef67 (last commit under src/, S153); reviews r1-r3 dispositioned.
- Set-up fix S157 (pre-test, no threshold change): the defaults file sets MC_INDI_ID_OK 0, which defeats the runner
  setdefault overlay; the identified set is results/g5_freeze_s157/params.params (defaults with ID_OK 1, sole diff).
- Change log: S156 0f56d56bf1 gz_bridge only (D-VIB-HOOK, simulator, no flight code; key2 design/vib_hook_key2.md);
  before any re-fly row, so no row is re-flown. Flight-code freeze unchanged at 23acbdef67.
- Overturn: a gate row FAIL whose cause is in the frozen firmware -> one session of cause search, then re-open the
  decision underneath (owner rule), with a new freeze line.

## D-VIB-HOOK (S155, 2026-11-21, fixes A-49 before the G5 re-fly; implement S156, key2)
- Defect: per-rotor tones with offsets i*pi/2 cancel for equal rotor speeds; the IMU amplitude is unset and unknown.
- Choice (F-9 simplest calibrated): one tone pair referred to the IMU, as GATES 4 defines profiles: 1P at the mean
  rotor speed and blade-pass at N_b x 1P, amplitudes SIM_GZ_VIB_ACC / SIM_GZ_VIB_GYR = amplitude AT THE IMU at
  SIM_GZ_VIB_RPM (scaled by speed^2). N_b = 3 (design/ref_airframe_data.md:11, 3-blade 5.1 in prop), set by a SIM_GZ_ param
  (default 2 keeps x500 behaviour).
- Alternatives: seeded random per-rotor phases (amplitude still a beat, needs calibration per seed, rejected);
  per-rotor tones with spin direction (most physical, needs calibration and more code, rejected for now).
- Cost: no per-rotor beat / line width; one-line spectrum per harmonic. Overturn: a G4 metric or a G3 vibration
  failure that depends on the beat structure (then per-rotor model with measured net amplitude).
- Effect on the freeze: simulator change, not flight firmware; the G5 re-fly has not started, so no row is re-flown.

## D-NOISE-PROF (S156, 2026-11-21): G4 profile values after key2 (design/noise_profiles_key2.md)
- Vibration line amplitude at the IMU (SIM_GZ_VIB_ACC, SIM_GZ_VIB_RPM 9540, NB 3): quiet 0.5, typical 10, harsh 27
  m/s^2; gyro lines 0 (unsourced); noise via SIM_GZ_IMU_NSC as in noise_profiles.md (typical NSC 4.0: accel 81 %).
- Basis: datasheets confirmed by key2; amplitudes placed against PX4 strong-vibration onset (2-3 m/s^2 p-p) and
  ArduPilot Vibe classes (RMS 15 / 30) with A = sqrt2 x RMS. Typical and harsh are judgement values inside those
  classes, no first-hand 5-inch measurement found.
- Alternatives: NSC 4.5 (accel 91 %, gyro +12 %), rejected: gyro is the controller's input, keep it on target.
- Overturn: a first-hand public 5-inch vibration measurement outside the class used, or a G4/G5 result that hinges on
  the typical amplitude (then fly the row at quiet and harsh too and report the spread).

## D-T10-RESET (S161, 2026-11-21): estimator reset clears only the jerk history
- Evidence (results/g5_freeze_s157/g511_yaw_cause.md, sonnet, UNKEYED): at an EKF yaw reset the T10 branch
  (McIndiPosControl.cpp, `_indi_reset_pending`) calls `IndiAccelControl::reset(_f_b, ...)`, which re-seeds the
  measured-force filter with ONE raw accelerometer sample (+-0.25 m/s^2 vibration vs 0.04 filtered) and the measured
  collective with raw mean_u: a_f steps 0.33 m/s^2 -> 1.9 deg tilt spike over ~30 ms (G5.11 yaw FAIL, PID 0.48 deg).
- T10's stated purpose (g5_build_list T10) is only that jerk differencing not see the reset as a step. Body-frame f_b,
  mean_u, the delay buffers and the previous thrust are estimator-frame independent: no estimator reset changes them.
- Choice: new `IndiAccelControl::resetJerkHistory()` (the jerk part of reset()); the T10 branch calls it instead of
  reset(). Alternatives: drop heading from the detector (leaves the raw re-seed on xy/z/v resets); seed reset() from
  the filtered state (keeps an unneeded restart of all filters). Firmware change after D-FREEZE-6: affects only flights
  with an in-flight estimator reset (G5.11 rows); re-fly G5.11 x3 and check the other freeze rows had no reset edge.
- Overturn: G5.11 yaw tilt jump still > 1 deg after the fix, or a jerk-FF spike at a reset.

## D-G3-SPAN (S171, 2026-11-21): span of G3 item 2 "whole flight" (closes A-55)
- Question: key1 `g3_checks.py` cut the airborne span at the first LAND/RTL nav_state for every item; key2 scored up
  to the last truth sample above 0.3 m. harsh_s2 (G4 batch) has a sustained 2 Hz q oscillation that starts at the
  offboard -> AUTO_LAND switch (119.06 s, q peak 38.6 deg/s) and lasts through the 5 m descent, before touchdown (127.2 s).
- Choice: item 2 (p, q, r, position, command) and the item-1 tilt/NaN rules use the whole airborne span, commanded
  descent included, ending at the last truth sample above the airborne height. "Outside land/RTL" (GATES 246) applies
  only to the item-1 height-drop, ground-contact and excursion rules, where a commanded descent is not a fault.
- Reason: the descent is flight; GATES 304 says "whole flight"; excluding it would hide an in-flight oscillation
  (lesson: a gate is never passed by weakening the test). Touchdown and ground phase stay out (no flight).
- Alternatives: end at the land command (key1 before S171: hides the descent); include the ground phase (contact
  dynamics, not the controller's flight).
- Check: new self-test case `osc_in_land` (oscillation only in the descent) FAILs item 2 on the fixed key1 and
  passed it wrongly on the old one; break-check PASS. Re-score: keys agree, q flagged on harsh_s2 only (9 hover runs).
- Overturn: owner reading of "whole flight" that excludes commanded descents.

## D-JFF-SOURCE (S171, 2026-11-21): jerk feed-forward source (A-56). DECIDED, code next session
- Fact (results/a56_s171): stock `trajectory_setpoint.jerk` in auto modes is the trajectory generator's bang-bang
  jerk (+-MPC_JERK_AUTO), not the derivative of the published acceleration (std 0.02 m/s^2 while jerk = +-4 m/s^3).
  Used as FF it commands up to 23 deg/s of body rate that the attitude loop then fights (2 Hz q, G4 item 2 FAIL).
- Choice: never read `trajectory_setpoint.jerk`; the jerk FF always comes from the library's own difference of
  a_ff (the existing NaN branch, already what MAVLink offboard flies, so G5.5 and G2 outer cells are unaffected).
- Alternatives: clamp the jerk (keeps a wrong signal); gate FF off in auto modes (loses FF where a_ff is good);
  consistency check jerk vs da_ff/dt (more code, F-9).
- Checks: unit test that a bang-bang jerk with constant a_ff gives omega_ff 0 (fails on today's code); second key on
  the diff; re-fly G4 hover harsh x3 (item 2 whole flight) and the G5 land/RTL rows; omega_ff peak at land entry < 3 deg/s.
- Overturn: differenced a_ff FF noisier than the bound in G4, or G5.5 tracking worse.
- S172 implementation: module passes j_ref = NaN, `_j_ff` member removed; library unchanged (its j_ref input and tests
  stay: a caller with a true jerk may still supply one). Test deviation: the defect sat in the module's input
  selection, which has no unit harness (D-G7-HARNESS, stage 7), so "fails on old code" is checked in flight instead
  (omega_ff peak at land entry, results/g4_jff_s172); the stage-7 harness gets this case (auto setpoint with
  bang-bang jerk and constant acceleration -> omega_ff 0).

## D-JFF-OFFB (S172, 2026-11-21): rate feed-forward in offboard only (re-opens D-A18 scope; A-56)
- Fact (results/g4_jff_s172, aff_source.md): with D-JFF-SOURCE the AUTO_LAND omega_ff peak is unchanged (24-28 deg/s
  harsh, 9/9 runs over 3 deg/s); the stock auto a_ff itself swings smoothly -2..2.3 m/s^2 in harsh descents (30-100x
  quiet), so differencing it still feeds a vibration-coupled signal into the rate loop. A fix that needs a second fix:
  the scope of D-A18 (jerk FF in every mode) is re-opened.
- Choice: `setFeedforward(flag_control_offboard_enabled)` each cycle; the difference history keeps running, only the
  output is gated. Auto/manual modes fly without rate FF, as the PID stack does. D-JFF-SOURCE kept (offboard has no jerk).
- Alternatives: low-pass/limit omega_ff (a filter tuned on one symptom; F-9); FF only when a_ff is "smooth" (detector,
  more code); drop FF everywhere (loses the G5.5 offboard lag gain).
- Checks: harsh hover re-fly omega_ff peak in AUTO_LAND < 3 deg/s and G4 item 2; key2 on the diff; G5.5 rows unchanged
  (offboard path untouched). Overturn: auto-mode tracking rows (G5.3/G5.4) worse than the freeze by > 10 %.
- S172 result: committed aa4fd2654a; AUTO_LAND omega_ff 0 on 3/3 harsh (was 24-28), G4 rows PASS; G4 item 2 FAIL 1/3
  persists (2 Hz p from before land entry), so FF was not the oscillation cause (A-56). Kept: removes a
  vibration-coupled signal, PID parity. G5.3/G5.4 overturn check and offboard FF-on check pending (S173).

## D-OWNER-Q8-Q15 (S175, 2026-11-21): owner-approved test-defect fixes after first test
- Owner answers in JOURNAL.md (S175 entry). Each is a defect fix of a test, not a lowered threshold; logged in GATES.md
  "Owner amendments S175". Q8: (a) A discrete events referenced to the firmware's applied flag/counter, 1-step rule
  kept for physics injectors; (b) B G5.6 false maybe_landed and G5.11 z "not tested, owner decision Q8(b)"; add.2 A
  G5.9a reference = actuator_armed.kill rise, commander latency reported; add.3 (i) A 3 m/s excursion from the
  failsafe-commanded setpoint, (ii) A firmware link-loss flag, receiver window reported. Q9: (a) tilt <= MPC_TILTMAX_AIR
  + 5 deg; (b) full-scale part in stabilized (full throttle + full roll 1 s); (c) SAT part at a scale where hover needs
  >= 1.0 command for 5 s, one-flight check first; 73 % drop = G3-type side probe. Q10 B: z settle band = max(2 % d,
  0.10 m). Q11 B: offboard trajectories get the INDI module's own pos/vel feedback with flatness FF (design first).
  Q12 B+D: xy on truth excursion <= 0.5 m + no oscillation; yaw tilt jump = event - p95 of no-event instants. Q13 A:
  plateau GM over |L| < 1, reduction margin >= 6 dB. Q14 A: chatter needs line RMS >= 5e-4. Q15 A: item 2 skips
  windows overlapping 3 s after a nav_state change.
- Overturn: none by me (owner decisions on the tests).

## D-JFF-KEEP (S175, 2026-11-21): keep post-freeze commits 20b4a41b22 and aa4fd2654a (owner request)
- Fact: both were made on the falsified hypothesis "FF causes A-56" (freeze discipline breach), but each fixes a real
  defect: jerk FF differenced a vibration-coupled stock a_ff (24-28 deg/s omega_ff at AUTO_LAND, results/g4_jff_s172).
- Choice: keep. Reverting re-ships a known defect in code proposed upstream, and Q11 B forces a new firmware freeze
  (freeze-7) in any case, so the re-fly cost is shared.
- Rows invalidated (re-flown at freeze-7): G4 all 18 runs (hover loses rate FF outside offboard; cruise
  traj_lemniscate is offboard), G5.3/G5.4 (auto modes), G5.5 (offboard FF source), G3 pre-test (probe anyway).
  Not invalidated: G2 cells (FF is outside the feedback loop and zero at constant setpoint), G5.1 acro (no pos module
  FF), G5 event rows in hover (to confirm on the freeze-7 re-fly, cheap).
- Alternative: revert both and keep freeze-6 evidence valid. Rejected: defect, and freeze-7 comes anyway.
- Overturn: G5.3/G5.4 at freeze-7 worse than freeze-6 by > 10 % (D-JFF-OFFB check).
- Overturned S191 for aa4fd2654a only (D-OWNER-Q23, revert); 20b4a41b22 stays.

## D-OFFB-POSVEL (S176, 2026-11-21): INDI module owns its xy pos/vel gains (G5.5, Q11 B)
- Fact: G5.5 o1-o4/o7 FAIL 0.57-0.81 m (limit 0.5), both stacks. Estimate e ~ drag/|K_v K_p - w^2 + j w K_v| gives
  ~0.9 m at MPC defaults. Probe (results/g55_gain_probe_s176, o1 s1, HEAD): 0.95/1.8 -> 0.587 m, 1.9/3.6 -> 0.289 m,
  no line > 2 Hz, no saturation; HEAD firmware itself worth 0.02 m. The lever is the pos/vel bandwidth.
- Choice: two module params MC_INDI_XY_P / MC_INDI_XY_VP (defaults 1.9 / 3.6, bandwidths in 1/s), used by the
  module's existing cascade (McIndiPosControl.cpp:599-601) in every mode; z keeps MPC_Z_* (vertical passes). Flatness
  FF stays as D-JFF-KEEP. ~15 LOC firmware + a param test; mc_pos_control untouched (O-11).
- Alternatives: (a) S176 draft (library cascade in offboard only, per-axis NaN mask, ~60 LOC): removes the D term,
  which the estimate shows is not the lever; mode-specific; more code (F-9). (b) MPC_XY_* raised in the params file
  only: firmware defaults would not be the validated configuration (lesson 12) and are shared with PID.
  (c) offboard-only gains: kept as fallback.
- No fable design review: the change is a gain parameterisation backed by a probe; its effect on stability is
  measured by the G2 outer cells at freeze-7. Firmware diff gets key2.
- Overturn: o2-o4/o7 at gx2 > 0.5 m; G2 outer PT 0 cells < 6 dB / 45 deg at the new gains; G4 hover command RMS or
  G5.3/G5.4 worse beyond limits at freeze-7 -> fall back to (c) or lower gains. gx2 o2-o4/o7 s1: 0.27-0.32 m;
  weak 2.3-3.1 Hz rate lines on o4 (payload) and o7 (tau x2): watch G3 osc detector and G2 outer at freeze-7.

## D-FREEZE-7 (S177, 2026-11-21): freeze-7 declared (Q11 B code complete)
- Firmware: 08011e92d0 (last commit under src/; includes D-JFF-KEEP 20b4a41b22/aa4fd2654a and D-OFFB-POSVEL
  7dd352bae2, key2 agrees: results/g55_posvel_fw_s176/key2_review.md). Rules of D-FREEZE-6 apply unchanged.
- Configuration: results/g5_freeze_s157/params.params (identified set), MC_INDI_XY_P/XY_VP at firmware defaults
  1.9/3.6; nominal plant matched GNSS 110 ms; G4 typical noise profile on every G5 row (GATES 5b).
- Rows to re-fly (D-JFF-KEEP + D-OFFB-POSVEL): G5.5 o1-o7 + offb_vel_step x3; G4 18 runs; G2 outer cells
  (g2_outer_freeze_s163 set, x-check with MC_INDI_XY_* in the models); G5.3/G5.4 x3; G5 event rows in hover (1 seed
  confirm); G2 rate/att spot-check 2 cells; G3 pre-test. Freeze-6 evidence of the other rows stands.
- Open anomalies touching it: A-50/A-51 (G2 model x-check, Q16), A-54/A-56 (G4), bounds unchanged.
- Overturn: as D-FREEZE-6 (a row FAIL caused in frozen firmware -> one session cause search, then re-open).

## D-G4-STEPBACK (S179, 2026-11-21): G4 chatter at freeze-7, decisions under the two lines; re-open
- Fact: L1 33.3 Hz (offboard lemniscate, collective) and L2 20-22 Hz (AUTO_LAND descent, also take-off/loiter;
  diffB/C) flagged (results/freeze7_s177/chatter_cause_s178.md, results/chatter_probe_s178). Freeze-6 cruise, stock
  xy gains, quiet profile included, already flagged L2 (20.0-22.3 Hz, 1.9-2.4e-3, results/g4_gate_s169/
  chatter_cruise_s176.md) while PID with the same xy velocity gain 1.8 is clean.
- Decisions the lines depend on: (1) D-OFFB-POSVEL xy gains 2x: explains L1 amplitude (a_c 4x PID = 2 x 2), NOT L2
  (L2 predates it). (2) Setpoint consumption: the module holds each trajectory_setpoint (zero-order hold) between
  sender samples; the 30 ms staircase of p/v enters P/D (L1 source, P2: 10 ms sender 2.3x lower, irregular grid
  keeps a 33/22 Hz pattern). (3) Outer INDI measured-force path t_c = t_f + (a_c - a_f) with MC_INDI_POS_LPF 10 Hz
  (2nd order, about -12 dB at 20 Hz): the only INDI-specific path from accelerometer content to attitude; a_f carries
  the 18.7 Hz line (2.6e-2, larger than tilt x sensor_accel, unreconciled). (4) Inner rate INDI (gyro-to-torque 2-4x
  PID at L2).
- Re-opened: (3) for L2 (most likely: INDI-only, predates (1), noise-profile independent) and (2) for L1 (cause
  shown by P2). (1) stays (G5.5 needs it; L1 goes with (2)). (4) only if (3) does not move L2.
- Fix probes (freeze discipline: firmware changes only after a probe removes the failure): F1 params only,
  MC_INDI_POS_LPF 5, cruise_typ s1-s3 (L2 needs seeds: it varies flight to flight). F2 firmware: extrapolate the
  offboard setpoint between samples, p = p_sp + v_sp dt + a_sp dt^2/2, v = v_sp + a_sp dt, dt capped at the
  setpoint timeout; cruise_typ s1. Alternatives: lower xy gains (fails G5.5 at stock: 0.587 m); offboard-only gains
  (does not touch L1, and L2 is not gain-caused); MPC_VEL_LP (P1: within flight spread); pass/skip windows (refused).
- Overturn: F1 leaves L2 flagged on >= 2/3 seeds -> re-open (4); F2 leaves a 33 Hz line >= 5e-4 -> the source is not
  the staircase, re-read. A config/firmware change invalidates G4 18, G5.5 24, G2 outer 24 (+ G5.3/5.4 if LPF moves).
- S179 F1 result (results/g4_fix_probe_s179): LPF 5 leaves AUTO_LAND flagged 3/3 (20.0-20.3 Hz, 1.7-2.3e-3); a_f line
  -4x but a_c unchanged, motors -20..35 % (inside flight spread); item 3 z offset 0.16-0.25 m FAIL 3/3. (3) is not
  the L2 path: MC_INDI_POS_LPF stays 10. Before re-opening (4) (inner loop, would re-fly most gates: owner question),
  F3 = MPC_VEL_LP 5 x3 seeds tests the velocity entry point (P1 single seed partial).
- S179 G2 at freeze-7 (GATES "G2 verdict at freeze-7"): xy PM 38.4-44.8 deg on 13/16 outer cells, attitude spot 43.0:
  the D-OFFB-POSVEL overturn rule is met. Remedy chosen over offboard-only gains (c) (margins must hold in the mode
  that runs the gains): lower the position gain only, MC_INDI_XY_P 1.9 -> 1.2, VP 3.6 kept (lead at crossover
  atan(3.6/1.2) = 72 deg vs 62 deg; drag-error estimate x1.4, about 0.35-0.40 m against G5.5 0.5 m). Params-only probe
  results/g55_gain_probe_s179 before any default change; L1 amplitude scales with Kp too.
- S179 F3 (MPC_VEL_LP 5, x3) and GP (XY_P 1.2, s1): L2d descent motor line falls to ~PID (diffB 1.0-1.3e-4, a_c -5x)
  yet AUTO_LAND stays flagged (F3 2/3, GP 1/1, 1.8-3.1e-3) in windows 67-72 s, i.e. straddling touchdown, a span the
  S178 chain never analysed (62-66.5 and 69.5-72 only). The L2 location is re-checked on logs (touchdown_s179.md)
  before any further decision; D-F7-GROUND (touchdown handling) becomes the candidate if the flag sits there.
  Item 3 z offset 0.29-0.34 m FAIL in F1/F3/GP (not a G4 cruise row; baseline value unchecked). L1: lemniscate still
  flagged in GP (33.5 Hz 1.1e-3) and F3 (88.5 Hz 1.1-1.2e-3, the freeze-6 line). F2 (setpoint extrapolation) next.

## D-OWNER-Q17-Q18 (S180, 2026-11-21): owner-approved test-definition fixes
- Q17 A (G5.10 stabilized part): recovery judged on attitude error to the stick-commanded attitude (<= 5 deg within
  1 s of stick centre), tilt limit MPC_MAN_TILT_MAX + 5 deg, no alt-loss limit. Alternatives B (literal 0.3 m, no
  reference) and C (drop recovery) rejected by the owner. Text in GATES "Owner amendments S180".
- Q18 A (G4 chatter): windows overlapping [ground_contact - 1 s, landed + 1 s] are skipped in both stacks; touchdown
  judged by G5.4; land-window values reported. Alternatives B (touchdown fix, re-open D-F7-GROUND) and C (segment
  scoring) rejected. Consequence: L2 leaves the G4 verdict; D-G4-STEPBACK keeps L1 (lemniscate) only.
- Implementation: both chatter keys get the window skip, each written independently with a synthetic self-test;
  freeze-7 18 G4 runs re-scored (results/freeze7_s177/q18_rescore_s180/).
- Overturn: a flagged window that the skip removes but that does not contain the ground-contact event on the log.
- S180 F2 (results/f2_probe_s180, commit 9dd5f76382, key2 pending): setpoint extrapolation removes the 33.5 Hz line
  (staircase confirmed as its source); the 88.5-89.25 Hz line stays on all motors (5.2-7.7e-4). LINE89_S180.md: it
  is deterministic (unchanged with zero sensor noise), absent in hover, first resolvable in vehicle_rates_setpoint
  (ratio 46): the 88.9 Hz outer-loop update staircase in the rate setpoint, differentiated by the inner setpoint
  lead (indi_rate_control.cpp 6c, kSetpointLeadTc 0.01 s), becomes a real 89 Hz body rate. PID has no setpoint
  derivative. This is a feed-forward path (outside the feedback loop: margins unaffected in the linear model).
  Fix probe F4: kSetpointLeadTc 0.03 s (simplest; alternative: moving-average derivative over the outer period).
  F4 touches the inner library: re-fly adds G2-STEP rows and the rate/att spot cells to the freeze-8 list.
  Overturn: F4 leaves an 89 Hz line >= 5e-4 -> lead path is not the only route, read q_d vs omega_ff steps.
- S180 F4 (results/f4_probe_s180, firmware commit after 21f6fc4477): kSetpointLeadTc 0.03 s: 89 Hz line 3.9-4.2e-4 on
  all motors (F2 5.2-7.7e-4), 0/14 windows flagged, both keys; 33.5 Hz absent; R20 0.022 %, C20 6.6e-4. Probe
  criterion met on one seed, thin margin (4.2 vs 5e-4). Freeze-8 candidate = F2 + F4 + MC_INDI_XY_P 1.2, after key2
  and a test that fails without the filter change (lesson 20). Not yet checked: G2-STEP attitude step and G5.5
  tracking with the slower lead (in the freeze-8 re-fly list).

## D-FREEZE-8 (S181, 2026-11-21): freeze-8 declared
- Firmware: d2f3845292 (last commit under src/) = freeze-7 + F2 9dd5f76382 (setpoint extrapolation) + F4 d65111154b
  (kSetpointLeadTc 0.03, gtest 269f6c301d break-checked) + MC_INDI_XY_P default 1.2 (D-G4-STEPBACK / G2 remedy).
  Key2 code-to-spec (design/key2_freeze8_s181.md): 0 blocking; M1 (bench Tc 0.01) fixed eb1c1bfcb4; minors m1
  (extrapolation in every mode, not offboard only: flown by the G5 rows below), m2-m4 (fallback setpoint not
  extrapolated, no stream timeout, sender time base) to G7. Pre-test results/freeze8_pretest_s181: cruise_typ s2/s3
  89 Hz 3.8-4.2e-4 (limit 5e-4), 0 flagged; G2-STEP att 3/3 (yaw settle 1139 ms of 1350, S64 ~920 ms: noted).
- Configuration: results/g5_freeze_s157/params.params, MC_INDI_XY_P/XY_VP NOT overridden (firmware 1.2/3.6).
- Rows to re-fly (F4 touches the inner library, XY_P the outer gains): G2 outer cells (freeze-7 set) + 2 rate/att
  spot cells + G2-STEP 3 seeds; G4 18 runs; G5.5 o1-o7 + offb_vel_step x3; G5.3 hold + mission x3; G5.4 x3;
  G5 event rows in hover 1 seed confirm; G5.10 stabilized part 3 seeds (sat part waits results/g5_10_freeze7_s178/
  SAT_SETUP_S181.md); G3 pre-test after its set-up fix. All freeze-7 evidence of these rows is superseded.
- Overturn: as D-FREEZE-6 (a row FAIL caused in frozen firmware -> one session cause search, then re-open).

## D-G510-SAT-SETUP (S181, 2026-11-21): G5.10 SAT part reaches the scale before its 5 s window
- Fact (results/g5_10_freeze7_s178/SAT_SETUP_S181.md, logs): the pre-test stepped SIM_GZ_THR_SC 1.0 -> 0.136 at the
  same instant as the 3 m step; rotor speed fell 9540 -> 5000 rpm in 0.2 s, controllers needed ~1.2 s to wind up,
  both stacks (INDI, PID) hit the ground at +1.4-1.6 s. That is an 86 % thrust-loss test, not "hover needs >= 1.0
  command for 5 s" (Q9 c). Set-up fault, found in the pre-test (no gate test of G5.10 flown yet).
- Choice: bring the scale to 0.136 in steps during a hover segment before the SAT window (e.g. 1.0 -> 0.5 -> 0.3 ->
  0.2 -> 0.136, ~1 s each, existing per-segment motor_fault entries), so the window starts in a pinned hover; then
  the 3 m step and the 5 s window as defined. Step size, altitude (5 m), limits unchanged.
- Alternatives: keep the step-in (rejected: not the gate's quantity, unpassable by any controller); smaller position
  step or higher thrust (rejected: weakens the test, owner wording).
- Overturn: with the ramp, PID reference also fails no_loc or the 2.0 m alt-loss limit -> owner question (test defect?).
- Re-opened S185: overturn met (S184 ramps: PID s1 sank, alt loss 2.39 m, INVALID; INDI same). Not fixable inside the
  row text (pinned hover at hover cmd >= 1.0 unreachable with stock hover-estimate behaviour) -> Q21 (blocking G5.10).

## D-XY-TRADE (S182, 2026-11-21): xy gains trade G2 inner spot margins against G5.5 tracking
- Fact (logs): spot PM at freeze-8 (XY 1.2/3.6) rate 41.3 / att 42.2; probe XY 0.95/1.8 (results/g2_spot_probe_s182)
  49.0 / 51.4 (1 seed each; att probe hole check FAIL, 16 sim holes 0.034 %). Loss is below ~3 Hz (rate phase at 1 Hz
  -167 vs -155), so the outer pos/vel bandwidth is inside the loop seen at the inner break points. Remaining rate
  gap to freeze-6 (54.3) may be F4 (Tc 0.03), untested. D-OFFB-POSVEL probe: 0.95/1.8 gives G5.5 o1 0.587 m (> 0.5).
- D-OFFB-POSVEL overturn condition met (G2 cells < 45 deg at its gains).
- Choice: sweep MC_INDI_XY_VP (and XY_P) between the two points; pick the pair that passes spot cells (PM >= 45)
  AND G5.5 o1/o3/o7 (worst rows), 1 seed each, then freeze-9 with that firmware default and re-fly the D-FREEZE-8 list.
- Rejected: high gains in offboard only (option (c) of D-OFFB-POSVEL): the spot cells fly a non-offboard mode, so
  the margin of the offboard configuration would be unmeasured; that would pass G2 by test choice.
- Overturn / escalate: no pair passes both -> owner question (G2 margin vs G5.5 tracking limit on this airframe),
  with the F4 revert as a second lever measured first.

## D-XY-PICK (S183, 2026-11-21): MC_INDI_XY_VP default 3.6 -> 2.4 (XY_P 1.2 kept)
- Fact (results/xy_sweep_s183, 1 seed per cell): VP 2.4 -> spot PM rate/att 47.2/48.1, holes PASS/PASS, G5.5
  o1/o3/o7 0.443/0.453/0.440 m. VP 2.8 -> PM 45.5/46.4, rate hole check FAIL, G5.5 0.375-0.399 m.
- Choice: 2.4. Relative margin is balanced (PM +2.2/+3.1 deg, ~5 %; G5.5 ~0.05 m, ~10 %); 2.8 leaves 0.5 deg PM,
  inside an unmeasured seed spread.
- Alternatives: 2.8 (rejected above); 2.6 midpoint (one more sweep session, no gate gain over 2.4 shown);
  F4 revert (inner change, untested, kept as second lever).
- Next: firmware default (two keys), FREEZE-9, re-fly the D-FREEZE-8 list (3 seeds decide).
- Overturn: any freeze-9 seed with spot PM < 45 or G5.5 > 0.5 m -> owner question (G2 margin vs G5.5 limit on this
  airframe), F4 revert probe measured first.

## D-FREEZE-9 (S183, 2026-11-21): freeze-9 declared
- Firmware: 83976c5099 = freeze-8 + MC_INDI_XY_VP default 2.4 (D-XY-PICK; key2 results/xy_sweep_s183/
  KEY2_FW_DEFAULT_S183.md AGREE). Configuration: results/g5_freeze_s157/params.params, XY gains not overridden.
- Rows invalidated (outer gains act in every mode): the whole D-FREEZE-8 list. Re-fly queue results/freeze9_s183
  (copy of freeze8 queue). Excluded until Q19 is answered (rule: no re-fly of rows an open question decides):
  G4 cruise_harsh_s2. G5.10 stabilized/sat parts and G3 pre-test follow after the queue, as in D-FREEZE-8.
- Pre-test: the xy_sweep_s183 vp2.4 flights (2 spot cells + G5.5 o1/o3/o7 s1) on the same build.
- Overturn: as D-XY-PICK (spot PM < 45 or G5.5 > 0.5 m on any seed -> owner question, F4 revert probe first).

## D-OWNER-Q19 (S183, 2026-11-21): Q15 A skip on the G4 command-chatter check, with PID guard
- Owner answer A (QUESTIONS Q19, text in JOURNAL S183): GATES "Owner amendment S183". Key 2 chatter scorer gets the
  3 s nav_state skip; both keys report skipped-window lines for INDI and the PID reference, row FAIL if INDI RMS > PID.
- Consequence: PID reference flights of the G4 cruise rows that have a skipped-window line (at least cruise_harsh_s2)
  are flown at the same seed. Freeze-8 G4 re-score queued (history); freeze-9 G4 decides the verdict.
- Overturn: owner only (test definition).

## D-G3-ZREF (S186): zero of truth height in G3 item 3
Decision: altitude error = (truth z - z_rest) - setpoint z, z_rest = median truth z over the first 1 s at rest (key 2's reading).
Reason: trajectory_setpoint z is in the estimator frame, whose origin is the vehicle at rest at arming; re-zeroing truth to its
rest value puts both in that frame. Raw truth carries the model's rest offset (+5 mm on the pre-test, results/g3_excursion_s186/
ALT_OFFSET_S186.md). Alternative: raw truth z (key 1 today), rejected: compares two frames with different origins.
Effect: key 1 adds z_rest for item 3 (one change, self-test) before G3 scoring; run 07 then reads -0.097 m (pass at 0.10).
Overturn: a log showing the estimator origin is not the rest position (e.g. arming in flight, origin reset before the window).

## D-OWNER-Q20-Q22 (S187, 2026-11-21): owner answers to Q20, Q21, Q22 (test definitions, not re-opened)
- Q20 (G4 guard): narrow-band (+-0.5 Hz) line in skipped windows; checked only where INDI is flagged (ratio > 20 and
  >= 5e-4); FAIL on an INDI-only line or INDI > 1e-3; shared transients PASS with both values. Both keys, freeze-9
  re-score, no re-fly; that is the G4 verdict.
- Q21 (G5.10 SAT): one feasibility flight per stack at scale 0.30 with 3 m climb + 3 m step; valid only if all motors
  >= 0.99 for >= 1 s in both; else SAT dropped (C), G5.10 = stabilized part (Q17 A). Stock hover-estimate clamp
  (0.337) is a reported PX4 fact. B (per-row MPC_THR_HOVER) rejected as a hand tune.
- Q22 (G3): no attitude-P change (P 4.7 breaks G2-STEP and outer xy PM), no freeze-10. G1 error box x[0.8, 1.2]
  (identification acceptance 10 %, G6 covers x0.5/x2 starts); tau box fix (tau_up, tau_down both in x[0.5, 3]);
  corners C1/C2/C4 re-stated. Run 17 (e 1.52) out of box, reported with PID values (PID item 2 FAIL too, gap ~25x).
  Freeze-9 G2/G4/G5 evidence stands.
- Overturn: a fail at the new box edges that the model does not predict re-opens the attitude-loop analysis
  (results/g3_osc_margin_s186); a payload (e ~1.3) limit is a G8 statement, not a gate row.

## D-FREEZE-9-GAP (S188, 2026-11-21): G5.1, G5.2, G5.7 re-fly at freeze-9 before the G5 verdict
- Found: the D-FREEZE-8 and D-FREEZE-9 re-fly lists omit G5.1 (stabilized/acro steps), G5.2 (altctl/posctl stick
  steps) and G5.7 (mode switches). Their last evidence is freeze-6 (results/g5_freeze_s157, S158-S159, keyed).
  Freeze-8 changed the inner library (F2 setpoint extrapolation in every mode, F4 lead Tc) and the outer XY gains;
  freeze-9 the XY_VP default. By the freeze rule these rows are invalidated.
- Decision: re-fly them at freeze-9 with the S157 commands and keyed scorers (3 seeds each as at S157), serially after
  the G3 pre-test chain; G5 verdict after their scores. No new script.
- Alternatives: carry freeze-6 evidence (rejected: firmware changed on paths these rows exercise); argue G5.1 inner
  only (rejected: F2/F4 sit in the inner library).
- Overturn: none (freeze rule); a FAIL follows the freeze-discipline steps (PID reference first).

## D-AF-ALIAS (S189, 2026-11-21): outer-loop measured acceleration aliased by stage decimation (G3 cause)
- Fact (results/g3_pretest_s187/probe_s189/AF_TRACE_S189.md, run 16): a_f = R(q) lpf(f_b) + g is built once per
  vehicle_local_position update (88.9 Hz) from the latest vehicle_acceleration sample (267 Hz); the LPF runs after
  that decimation. A 95.73 Hz vibration line in f_b folds to 6.84 Hz (= 95.73 - 88.89): a_f 0.21 m/s^2 vs 0.022 from
  a native-rate recompute; stage-style recompute matches the log (corr 0.99998). Real tilt accel ~0.02 m/s^2. The
  aliased a_f drives t_c -> q_d: the 7 Hz p/q line of the INDI-only item-2 fails. INDI-specific (stock thrust path
  uses no measured acceleration). LPF 5 only cut the line 30 % (aliasing before the filter), detector-threshold pass.
- Decision: fix in the INDI module: filter f_b at its own rate (every vehicle_acceleration sample, LPF before the
  stage reads it). Fix probe on run 16 + 10 draws (and 00/05/17 to see whether the 2.5-4 Hz position-mode lines are
  other alias folds) before it enters the frozen firmware; two keys; unit test that fails with the decimating form.
- Alternatives: lower MC_INDI_POS_LPF (rejected: cannot remove an alias, adds outer lag); run the whole stage at
  267 Hz (larger change, no gate gain shown); stock sensors-module 800->267 Hz fold is stock PX4 (owner note point 1).
- Rows it invalidates once in firmware: G2 outer cells, G4, G5 outer-loop rows, G3 pre-test (re-flown after FREEZE-10).
- Overturn: fix probe leaves the 6.84 Hz line in a_f on run 16 -> the cause is elsewhere; re-open.
- S190 implemented: 2d92dbcf59 (module also scheduled on vehicle_acceleration, native-rate LPF2p same cut) +
  4afa7a97b6 (re-seed on f_b invalid->valid, key 2 M1). Probe (fix_s190/PROBE.md): run 16 a_f line 0.256 -> 0.006
  m/s^2, item 2 PASS on 16/10/0, run 5 still FAIL (2.0 Hz q, item 3). Not overturned.

## D-G57-FF (S189, 2026-11-21): G5.7 cause shown on log = rate FF off outside offboard (aa4fd2654a)
- Fact: probes on mode_switch10 (results/freeze9_s183/g5_modes/CAUSE_S189.md, probe_*_s189): XY gains at freeze-6
  values FAIL, kSetpointLeadTc 0.01 FAIL, aa4fd2654a reverted PASS s3/s1 (hold edges 2.5-3.8 deg vs 4.3-6.05).
- Decision: owner question Q23 (D-JFF-KEEP was an owner request). Recommended: FF in every mode except AUTO_LAND.
- Overturn: Q23 answer.

## D-OWNER-Q23 (S191, 2026-11-21): revert aa4fd2654a (rate FF in every mode again), owner answer B
- Fact: aa4fd2654a is the G5.7 cause (D-G57-FF; revert probe PASS s1/s3). With FF already 0 in AUTO_LAND
  (results/g4_jffoffb_s172) G4 item 2 and descent q noise did not change: the 24-28 deg/s landing FF (stock land-task
  a_ff, sustained slope on harsh, typ peaks equal) has no gate effect. Source is stock code: no cause search.
- Choice: full revert of aa4fd2654a; 20b4a41b22 (FF only from the a_ff difference) stays. Enters FREEZE-10 with
  D-AF-ALIAS (2d92dbcf59, 4afa7a97b6).
- Alternatives: A (FF off in AUTO_LAND / land setpoints) rejected: new vehicle_status hook with no consuming gate row,
  RTL and mission landings (nav_state 5/3) not covered by a nav_state switch. C (keep) rejected: G5.7 stays failed.
- Probe before FREEZE-10, on the candidate build: G5.7 mode_switch10 s1-s3; G5.4 auto_land10 + auto_tour typ and one
  harsh auto_tour (G5.3/G5.4 vs freeze-9, 10 % rule; omega_ff peaks in takeoff/loiter/mission recorded); one G4
  cruise run with omega_ff non-zero in offboard.
- Overturn: any probe check fails -> new owner question, no fall-back to A or C.

## D-FREEZE-10 (S192, 2026-11-21): freeze-10 declared (Q23 revert + D-AF-ALIAS)
- Firmware: 7fe6206fcc (last commit under src/: aa4fd2654a revert on top of D-AF-ALIAS 2d92dbcf59/4afa7a97b6, both
  keyed). Config unchanged: results/g5_freeze_s157/params.params, XY gains at firmware defaults 1.2/2.4.
- Evidence: D-OWNER-Q23 probe (results/freeze10_cand_s191/README.md): G5.7 PASS 3/3 (worst 3.61 deg, limit 5;
  freeze-9 FAIL 5.8-10.7); G5.3/G5.4 land/tour typ+harsh PASS (two harsh metrics > 10 % beyond freeze-9 typ range,
  far inside limits); G4 cruise_typ_s1 chatter/effort/items 1-2 PASS both keys, omega_ff non-zero in offboard (107
  dps). Cruise item 3 dz 0.168 m is not a G4 row (RECONCILE_S180, PID equal), noted only. Unit tests 0 failures.
- Invalidated, to re-fly at freeze-10: G2 outer cells, G4 rows, G5 outer rows, G3 pre-test (20 draws).
- G3 02/05: matched-GNSS probe removes item 2/3 failures (q 1.45 Hz 1.83/0.71 dps vs 12.2/8.5; xy 0.13/0.11 m vs
  0.54/0.50). Cause shown: uncompensated GNSS latency +95/+84 ms; PID passes the same draws (S188) -> INDI-specific
  sensitivity, rests on D-OFFB-POSVEL bandwidth. Decide at the freeze-10 pre-test: if 02/05 fail again, re-open
  D-OFFB-POSVEL (lower XY_P/VP) or ask owner on the mismatch range; no firmware change before that re-fly.
- Overturn: any invalidated row FAILs at freeze-10 with a log-shown INDI cause.

## D-G7-NUTTX-BUILD (S195): NuttX compile fix under FREEZE-10
- Fact (results/g7_s195/FORMAT_SIZE.md, build log): with CONFIG_MODULES_MC_INDI_POS_CONTROL=y, px4_fmu-v6x stops at
  IndiStageMode.hpp:107 `std::fmin` not in NuttX's std (cmath included). G7(e) cannot be measured; no upstream PR
  can build. A G7 gate test failure with its cause shown on a log.
- Decision: replace NuttX-missing std:: calls by semantically identical ones (fminf/fmaxf or math::constrain on
  finite floats), compile errors only, no other edit. SITL unit tests must pass unchanged.
- Rows invalidated: none (identical float semantics on the paths reached; isfinite guard precedes). The gate
  binary build/px4_sitl_default is not rebuilt for this; any FREEZE-11 rebuild includes it.
- Alternatives: leave it for the firmware-only branch (rejected: G7(e) needs it now and the branch must equal tested
  code). Overturn if: a substitution changes a value on a reachable path (unit test or review shows a difference).

## D-G7-DEFAULTS (S195): what "firmware defaults are a validated configuration" means for INDI
- Physical parameters (W_MAX, ACT_TC) are per airframe: set in the airframe file 4040, not as firmware defaults.
  Gains: firmware yaml defaults equal the flown set (results/g7_s195/DEFAULTS_DIFF.md, 0 gain mismatches).
- MC_INDI_ID_OK stays 0 everywhere: the un-identified state (gains 0.5x, D-IDENT) is a validated configuration only
  once G6 flies it; until then G7(c) is open on that point. Enable switches stay 0 (PID default).
- Alternative: ID_OK 1 in 4040 (rejected: claims identification the user has not run). Overturn if G6 shows the
  0.5x pre-identification state does not fly the G6 set.

## D-G7-F-TEXT (S196): G7(f) checklist findings, text-only firmware edits under FREEZE-10
- Source: results/g7_s196/INSTRUCTIONS_CHECKLIST.md (53 rows, 2 MAJOR, 19 MINOR).
- MAJOR 1 (MC_INDI_XY_P/XY_VP "duplicate" MPC_XY_P/MPC_XY_VEL_P_ACC): kept as separate parameters. The rule
  (parameters.instructions.md l.11) asks to split a shared concept, each named for its own role: these are the
  bandwidths of the INDI acceleration-reference loop (no velocity integrator, flown 1.2/2.4 vs PID 0.95/1.8), not
  the PID gains. Fix = descriptions state their own role, no "Replaces MPC_*" wording.
- MAJOR 2 (mid-sentence newlines in `long`), msg headers/units/frames, license headers, wrong publisher in
  IndiRateStatus.msg, 4040 comments citing indi_flight/: fixed as text only.
- Not changed: SIM_GZ_GPS_DLY name (sim hook, bench runner depends on it; MINOR, listed for the PR); clang-tidy.
- Rows invalidated: none (comments, descriptions, headers; no default, name or code path changes). Check:
  DEFAULTS_DIFF re-run identical, unit tests pass, astyle clean. Alternative: defer to after verdicts (rejected:
  text edits are independent of Q24/Q25). Overturn if a diff touches a default, a name or an executable line.

## D-OWNER-Q24 (S197, 2026-11-22): G3 GNSS mismatch range +-50 ms, pre-test re-run plan
- Owner answer Q24 B (GATES "Owner amendments S197"). Sampler change: `bench/g3_sample.py` GNSS_MISMATCH
  (-100, 100) -> (-50, 50). The offset is `lin(u["gnss_off"], ...)` of a uniform variate drawn in the same order, so
  under the same seed every other factor of every draw is unchanged and each mismatched offset is halved; C4
  (gnss_off = 0) moves to -50 ms by the same line.
- Plan: re-draw the seed-173 pre-test table with the new range and diff it against the freeze-10 table; a draw whose
  only difference is none (matched) keeps its freeze-10 flight and scores; every draw whose plant changed is re-flown
  at FREEZE-10 and scored with both keys. If the diff shows any other changed factor, re-fly all 20. The 16/20 result
  under the old range stays in the evidence. 03 (key 1) and 08 are reported as shared with PID, not counted.
- Then the 300-run campaign with the new range (same scripts, both keys).
- Alternatives: re-fly all 20 (costs CPU for identical plants, G1 determinism already holds); a new seed (loses the
  link to the 16/20 evidence). Overturn: the draw diff shows other factors moved, or a re-flown matched draw differs.

## D-OWNER-Q25 (S197, 2026-11-22): G5.5 horizontal limit from trajectory speed and attitude time constant
- Owner answer Q25 B. H_lim = max(0.5 m, tau_att x v_rms) per `o1`-`o7` row (GATES "Owner amendments S197").
- Derivation. Both stacks change the direction of horizontal acceleration only by tilting, through the stock attitude
  loop (mc_att_control, P on attitude error, gain MC_ROLL_P = MC_PITCH_P = 8.0 1/s in `4040_gz_quad5in`, set at
  stage 1). Its response to an attitude command is first order with tau_att = 1/8.0 = 0.125 s, so the achieved
  acceleration lags the commanded one by about tau_att. A follower with exact feed-forward and that lag holds a
  position error about v x tau_att for omega x tau_att << 1 (o2: 1 rad/s x 0.125 = 0.125; lemniscate y harmonic 1.70
  x 0.125 = 0.21). The 0.5 m floor keeps the G3 steady limit where the reference does not move (z-sine rows).
- Sources: trajectory constants `bench/scenarios.py:27-29` (o2 r 5 m, omega 1 rad/s -> 5 m/s; lemniscate 6 m/s peak,
  4.24 m/s RMS); MC_ROLL_P in the airframe file. No score was used; PID o2 1.14-1.16 m and INDI 0.49-0.50 m were known
  but the formula depends on neither.
- Alternatives: v / MPC_XY_P (stock position-loop following error without feed-forward, 4.2 m on o2: too loose to
  matter); a fixed metre value (not sourced); the INDI loop's own G2 bandwidth (ties the limit to the tested design).
  Overturn: a sourced attitude time constant different from 1/MC_ROLL_P for this airframe (e.g. a measured attitude
  step response on the PID reference).
- S197 result note: the formula as written (v_rms over the scorers' whole `traj` segment, ramps included) gives o2
  4.548 m/s -> 0.5685 m and lemniscate 3.711 m/s -> 0.464 -> floor 0.5 m; the "expected" 0.62/0.53 m in the GATES
  amendment were cruise-speed estimates (self-test reproduces 5.0 and 4.243 m/s without ramps). The written formula
  governs; it is the tighter reading. Re-score results/freeze10_s193/G5_5_RESCORE_Q25.md: INDI 24/24 both keys
  (tightest o3 +0.043 m), PID o2 1.14-1.16 m and o1 0.79/1.04 m fail; no PID refs for o3-o7.

## D-F10-NEUTRAL (S200, 2026-11-22): F-10 clean-up is behaviour-neutral by construction and shown per unit
- Decision. The F-10 comment and naming clean-up (results/g7_s198/F10_PLAN.md, 9 units) changes only comments,
  description text and private/local/test names. Each unit is one `refactor(indi)`/`docs(indi)` commit, never mixed
  with a behaviour change, and is shown neutral before commit: (i) source level, comment-stripped preprocessed
  tokens identical except the listed renames; (ii) object level, the INDI objects of a SITL build in a separate
  build directory (`build/f10_sitl`, so the gate binary in `build/px4_sitl_default` is untouched) disassemble
  identically (addresses and symbol names stripped), equal `.text` sizes; (iii) unit tests pass with the same count.
- Consequence. Under this check no gate row of FREEZE-10 (G2, G4, G5 PASSED; G3 evidence) is invalidated; no re-fly.
  A unit that fails (ii) is reverted, not explained away.
- Alternatives: one big clean-up commit (unreviewable, a slip hides among 159 lines); re-fly after the clean-up
  (hours of CPU for a change that by construction does not reach the binary); defer to the firmware-only branch
  (the gate commit and the delivered code would differ in text, two histories to keep aligned).
- Overturn: a unit whose objects differ beyond symbol names, or a public name (parameter, uORB field, topic) that must
  change; public renames are listed in F10_PLAN 1b and need their own decision and re-fly.

## D-OWNER-Q27 (S208, 2026-11-22): identify ACT_TC first; S53 round-up rule overturned
- Owner answer to Q27 (full text JOURNAL.md S208; gate text GATES "Owner amendments S208"). Decided by the owner, not
  re-opened: no G3 box until an ACT_TC identification step exists and its error is measured over plant tau x0.5..3
  (asymmetry kept; report whether it returns tau_slow, tau_fast or a mean), delay 0-10 ms, telemetry 0-3 frames; the
  controller ACT_TC box is written from that bound. K fixed 20 (1/tau_c scaling rejected by the model). 264 reported as
  a limit. Class C rule for G3 item 2, both keys. Harness aborts INVALID. G6 un-identified item (~100 LHS runs, ID_OK 0).
- **D-RATE-LEAD addendum 2 (c) overturned** ("identification errs high, round ACT_TC up"): 283 (tau 16.5 ms, 10 ms delay)
  fails item 2 at ACT_TC x1.5 and x2 and passes at x1 (results/q26_actc_s207), which meets its own overturn clause
  (the S53 sweep was one plant tau, 0.033, no added delay). Replacement: a capped or two-sided ACT_TC rule derived from
  the identification bound and the loop delay, with model margins (margins_models.py) on the box corners; written with
  the bound, before the G3 box.
- Order: text and tooling (items 2-6, 8) S208; then the ACT_TC identification step and its error sweep (G6 work);
  then a question to the owner with the bound and the proposed box. FREEZE-10 stays; a firmware change needed by the
  identification is asked first.
- Overturn: none of mine (owner decision); a measured bound too wide for any box that holds model margins goes back
  to the owner.

## D-ACTC-IDENT (S208): ACT_TC identified by an output-error per-motor fit on the existing multisine manoeuvre
- Choice: `design/actc_ident_s208.md`. Output-error fit of (rpm/rpm_max)^2 against the motor command, asymmetric
  first-order lag (tau_up, tau_down) with delay, gain and intercept; symmetric tau_sym reported as the value the
  firmware takes. Data from the hover + `MC_INDI_INJ_*` multisine already flown by G1/G2_Y identification; no firmware
  change. D-IDENT-STOP is lifted by its own condition (stage-5 multi-mode code exists) and by the owner's Q27 item 1.
- Alternatives: equation-error regression of d(y)/dt split by sign (survey plan; biased by the derivative of quantised
  eRPM and by the closed loop); extend `a51_motor_latency.py` (symmetric only, read 41-45 ms against 33 ms, unkeyed);
  a dedicated collective-step manoeuvre (new firmware or runner hook; steps show asymmetry best but add a manoeuvre,
  F-9); online estimation in firmware (firmware change after the freeze, ask first).
- Overturn: the self-test cannot reach 10 % with telemetry frames and delay (then a step manoeuvre, asked first);
  seed spread > 10 % on SITL cells; tau_up and tau_down not separable at the injector amplitude (raise
  `MC_INDI_INJ_AMP` within its range first, params only).

## D-G6-ITEM7-SET (S212, 2026-11-23): G6 item 7 flies the 60 corners un-identified: ID_OK 0, ACT_TC 0.05, no r
- GATES l. 760 defines item 7 as the un-identified state (gains x0.5, ACT_TC 0.05); the S211 r draw is the identified
  state, so it is not applied. Plant draws = freeze-10 corners 240-299 (seed 173). No --halt-on-fail (S211b fail-fast
  is written for G3 only). No identification manoeuvre in these flights: item 2 scored over the whole flight (stricter
  than "inside the identification-manoeuvre window"); a failure outside any such window goes to the owner.
- Alternative: per-run r ACT_TC (agent first draft) rejected: it tests the identified state twice.
- Overturn: owner reading of S211 "one chain" as per-run r for item 7.

## D-OWNER-Q31 (S218, 2026-11-23): draw-264 factor restoration with an escalation route
- Owner answer to Q31 (full text JOURNAL.md S218; gate text GATES "Owner amendment S218"). B first; if the LOC
  persists, two parallel opus/high investigators with separate reports, then an opus/high solver and an independent
  reviewer (pre-approved); if still unresolved, an owner question (continue or stop). A (stop + limit) and C
  (saturation design first) not chosen. Evidence: results/q31_injector_fix_s214 (LOC real on a valid fault; PID 37 deg;
  yaw priority ruled out on the log).
- Overturn: none of mine (owner decision).

## D-BINARY-GZFIX (S218, 2026-11-23): gate binary 903eae63 = FREEZE-10 sources + GZBridge parameter fix
- Owner decision (Q31 answer). The simulator bridge's 1 s parameter_update interval split multi-motor fault writes
  (f110361a33 removes it; owner allowed this stock-PX4 change exceptionally, sim only). Built from the c0b733e677
  versions of the 32 firmware files changed since (restored to HEAD after the build), in px4-indi-sim. Check: only
  GZBridge symbols change size among 14017; 200 frozen build files match the C212 pins. FREEZE-10 controller unchanged.
- `bench/g3_chain.sh` FREEZE_BINARY_SHA -> 903eae63. Old binary kept: build/px4_sitl_default/bin/px4.freeze10_d220e193.
- Rebuild rule: never rebuild build/px4_sitl_default from HEAD (F-10 commits change the binary); a rebuild repeats
  the S214 method (results/q31_injector_fix_s214/README.md section 2).
- Overturn: a controller-symbol difference found against d220e193.

## D-OWNER-Q30 (S214, 2026-11-23): G3 item 3 on the written window, >= 20 s hold, last 10 s
- Owner answer to Q30 (full text JOURNAL.md S214; gate text GATES "Owner amendment S214"), after an independent review
  (results/g3_refly_actc_s212/Q30_REVIEW.md). A (keep the undocumented 3 s window) and C (window chosen after the data)
  rejected. The 3 s window measured settling on draw 262 (INDI 2 s vs PID 0.5 s), which item 5 covers.
- Overturn: none of mine (owner decision).

## D-OWNER-Q29 (S211, 2026-11-23): G3 re-fly 300 fail-fast; G6 item 7 corners only
- Owner answer to Q29 (full text JOURNAL.md S211; gate text GATES "Owner amendment S211b"). Critical block first
  (60 corners + 50 freeze-10 LHS fail/abort draws), halt on a confirmed item 1-2 failure, else complete 300. Reduced
  options B (160 runs, < 3 %) and C (~110, no bound) rejected. The 15 freeze-10 item-3 re-flies dropped; G6 item 7 = 60
  corners. Evidence: freeze-10 item 1-2 failures in every tau/delay quadrant (5/66 in the mildest).
- Overturn: none of mine (owner decision).

## D-OWNER-Q28 (S211, 2026-11-23): ACT_TC rule A and G3 controller-ACT_TC box r [0.88, 1.02] x tau_mean
- Owner answer to Q28 (full text JOURNAL.md S211; gate text GATES "Owner amendment S211"), after an independent review
  (results/actc_grid_s209/Q28_REVIEW.md). D-ACTC-RULE accepted as written below, with the S211 wording corrections.
  B (asym-dependent r) and C (ACT_TC = tau_slow, errs high like 283 at x1.5) rejected.
- Overturn: none of mine (owner decision); the D-ACTC-RULE overturn conditions go back to the owner.

## D-ACTC-RULE (S209, accepted S211 by D-OWNER-Q28): ACT_TC = identified tau_sym, G3 box r x tau_mean, r [0.88, 1.02]
- Evidence: results/actc_grid_s209 (REFIT_INST0 on telemetry instance 0: 0/30 failed, tau_up/down <= 3.9 %, median-of-4
  tau_sym/tau_mean 0.898-1.004, up to 0.4 % high; single motors 0.843-1.040; seed spread <= 2.0 %; Q28_REVIEW.md);
  BOX_MARGINS.md (box worst rate 30.6 deg / 3.4 dB, rate+att 19.9 deg at tau_mean x3 + 10 ms; fixed 0.033 unstable there).
- Alternatives: r from the asym-dependent relation (B); ACT_TC = tau_slow (C, errs high, the side 283 failed on);
  rounding up (S53 rule, overturned by D-OWNER-Q27).
- Fit on telemetry instance 0 (REFIT_INST0.md; first pass read the truth instance, bounds within 0.003). Frames 3 applied
  (+3.8 ms delay). Owner decided the box S211 (D-OWNER-Q28).
- Overturn: a G3 or G6 run whose failure is caused by r at a box edge (shown on a log); a seed-2 or pitch-axis repeat moving
  tau_sym by > 4 %.

## D-RATE-BLD-2 (S223, PROPOSED; re-opens D-RATE-BLD under D-OWNER-Q31): rate-loop gap remover after the draw-264 LOC
- Evidence: restore264 INVESTIGATION_A/_B, falsifier_s222: weak-motor trim grows with collective, 1 s blend lags it,
  INDI LOC; tb 0.15 s and model-only (W_MAX 0) remove LOC (max tilt 53.5 / 45.3 deg vs PID 30).
- Note: t_fb = t_meas + LPF_tb(t_model - t_meas) = LPF_tb(t_model) + HPF_tb(t_meas): the blend already is a
  commanded-torque anchor below 1/(2 pi tb); tb is the only knob of that structure.
- Alternatives: (i) lower the MC_INDI_ACT_BLD default (parameter, no new code; S76/S77 margins showed no tb effect
  at 0.1-1.0 s, 400/800 Hz roll); (ii) per-motor command-to-omega^2 correction (learns 0.709 multiplicatively, no lag
  as collective grows; new estimator, two keys, landed/telemetry edges); (iii) explicit bounded rate integrator with
  allocator-saturation anti-windup; (iv) outer demand capped to available thrust (secondary: saturation came after
  the divergence, INVESTIGATION_A Q2).
- Choice pending S223 probes (blend_s223: tb 0.10 / 0.05 on joint) and the item 2 pre/post-fault split
  (item2_split_s223). Lean (i) if a tb removes LOC with tilt margin and no INDI-only post-fault item 2 failure; else (ii).
- Cost of (i): default change after FREEZE-10 invalidates G2 rate/att cells, G3, G4, G5, G6 rows (all re-flown).
- Overturn: (i) fails draw 264 itself, or rate-loop margins at the new tb below G2 thresholds -> (ii).
- S225: tb 1.0 LOC confirmed on 903eae63; PID ref on 264 passes items 1/3, item 2 only on fault-straddling windows -> (i) alone leaves INDI-only item 2 post-fault and item 3 failures. Re-freeze scope asked in Q32.
- S226 ACTIVE (D-OWNER-Q32). PASS LINE, fixed before the first candidate flight, never edited after:
  draws joint (restore264 joint plant), 264 (C212 run_024), 262 (C212 run_022), 283 (g3_campaign_f10 run_283, C5);
  seeds = the gz seed in that run.json (joint and 264: 1528771325, 262: 662687257, 283: 1555206049); plant = that
  run's drawn factors; new G3 position scenario with the S214 hold; speed 1; gate binary 903eae63 + candidate only;
  one flight each. Both keys (Q30 tooling, keyed): item 1 pass; item 2 pass under the S225 fault-window rule; item 3
  pass on the S214 window. A cell the FREEZE-10 baseline (same draw, same scenario, 903eae63) already fails on 262 or
  283: "not worse" (same key, metric <= baseline), reported as a G3 risk. Items 4-5 reported. Winner re-flown once on
  264 and joint: still passes. G2 rate roll/pitch/yaw at 800 and 400 Hz, measured and model-only, 2 seeds, at G2
  thresholds; G2-STEP 9/9. Unit tests break-checked: weak-motor loop, allocator-saturation anti-windup, landed,
  telemetry loss and frozen, arming reset. F-10 met. Any missed cell = candidate fails. Simplest passing of
  (i) < (ii) < (iii) wins. None passes -> route B (GATES "Owner amendment S225").

## D-OWNER-Q32 (S226, 2026-11-25): bounded re-freeze of the rate-loop gap remover
- Owner answer A bounded + item 2 sub-question yes with conditions; text in GATES "Owner amendment S225".
- Acted on: D-RATE-BLD-2 becomes ACTIVE with candidates (i)-(iii); order Q30 tooling -> 262/283 FREEZE-10 baselines on
  903eae63 -> pass line committed in D-RATE-BLD-2 -> one solver run -> one independent review -> freeze-11 or route B.
- Alternatives the owner did not choose: B now (ship the limit), C (stop G3).
- Overturn: none by the orchestrator; a failure after freeze-11 goes to the owner.

## D-G3-KEYS-S227 (S227): one reading of G3 items 2, 5, 6 for both keys (results/q30_tooling_s226/RECONCILE_S227.md)
- Rule: where GATES text is ambiguous, take the literal or stricter reading; both keys gate the same quantity.
- Item 5 reference = commanded path at the same time (trajectory_setpoint in position mode, q_d tilt in stick mode),
  0.3 m / 3 deg absolute (tracking error counts; no "relative to pre-event error"). Key 2 stick mode moves from the
  pre-event median to q_d.
- Item 6 = per-axis p, q, r RMS each <= 5 deg/s (key 2 gates per-axis; vector RMS reported only).
- Item 2 position limit cycle: 3 x 10 s windows from the hold start in both keys (key 1 started at the last 10 s:
  defect, could never flag). Hold 25 -> 35 s (G3_HOLD_S) so 3 windows fit.
- Item 5 telemetry events stay ungated (text names gust and fault start only).
- Alternatives: vector RMS (looser up to sqrt 3), relative re-excursion (looser), owner question (not needed: no
  reading loosens the text). Overturn: owner says otherwise, or the PID reference fails item 5 on tracking alone ->
  owner question per the reference-flight rule.

## D-OWNER-Q33 (2026-11-25): G3 item 5 on a static pre-event reference
- Owner answer B with amendments after an independent review (sonnet, medium); text in GATES "Owner amendment Q33".
- Why: on the S227 pre-test both keys scored one event (main start, return ~0 s), so item 5 measured lemniscate
  tracking (INDI 0.576 m, PID 1.210 m), and the gust at +12 s was scored by neither key nor skipped by item 2.
- Overturns the D-G3-KEYS-S227 item 5 reference (commanded path at the same time); the rest of D-G3-KEYS-S227 stands.
- Alternatives not chosen: A (subtract pre-event tracking error: its baseline is the settle hover, removes nothing),
  C (keep: binds on tracking, both stacks fail, gust still unscored).
- Overturn: owner only; PID failing item 5 on the new scenario -> owner question.

## D-RATE-BLD-2-C1 (S231): candidate (i) value and how step (c) is split
- Candidate (i) = MC_INDI_ACT_BLD 0.10 s, one value (no sweep), fixed before its flights. Why 0.10: S223
  blend264_s223 removed the draw-264 LOC at 0.10 and 0.05 with equal tilt (48.5 / 47.9 deg); 0.10 is the smaller
  change from 1.0. Those flights failed items 2/3 on the OLD scenario and old item 2 rule, so (i) is unscored on the
  pass line (event hover, S225 fault windows) and is the simplest candidate: it is flown first.
- Step (c) split: (i) is parameter-only, so its 4 pass-line flights (joint, 264, 262, 283) are run and scored by a
  sonnet agent with the keyed Q30/Q33 tooling; no opus solver for (i). The opus/high solver run is for (ii)/(iii)
  only, and only if (i) misses a flight cell. RC231 (design/route_check_231.md): Q34 does not change the ranking.
- Overturn: (i) passes all flight cells -> G2 rate cells, G2-STEP, unit tests per the pass line before any verdict.

## D-RATE-BLD-2-C2 (S232): candidate (i) misses the pass line; (ii)/(iii) solver brief fixed
- Result: results/g3_cand_i_s231/SCORES.md (both keys). joint PASS items 1-3; 264 MISS (item 1 exc 5.347 m > 5.0,
  item 2 p/q/r sustained; no LOC, tilt 54.3 deg); 262 MISS (item 2 q sustained, baseline passes); 283 item 2 q worse
  than baseline on key 1 (6.54 vs 5.95 dps), not worse on key 2: the keys disagree on "not worse" there (per-key
  reading of the failing axis, not defined further by the pass line); moot since (i) already misses 264 and 262.
- Consequence: (i) fails. Next: (ii), then (iii), per design/solver_brief_c.md (written before any (ii) code).
- Why not in S232: one opus/high solver run (code + candidate binary + flights) does not fit twice in the
  remaining session budget (lesson 21); it starts at the next launch.
- Overturn: none; the pass line is fixed. (ii) and (iii) both missing -> route B.

## D-RATE-BLD-2-C3 (S236): candidate (iii) bounded rate integrator misses the pass line; route B
- Result: results/g3_cand_iii_s235/SCORES.md, both keys agree. Draw 264 LOC (tilt 66.9 deg > 60 deg, item 1) and
  item 2 on p/q/r; draw 262 item 2 new failure vs baseline; 283 item 2 not worse than baseline; item 3 passes all.
- With (i) S232 and (ii) S234, no candidate of D-OWNER-Q32 step (c) passes. Per solver_brief_c.md and GATES "Owner
  amendment S225": route B (fixed corner), G3 300 on binary 903eae63, no new owner question. Step (d) review and
  freeze-11 lapse. Candidate worktrees /tmp/px4_cand_{i,ii,iii} are not firmware of record.
- Overturned by: a scoring defect found in score.sh for these four flights.

## D-OWNER-Q34-Q35 (S243, 2026-11-26): G3 final NOT PASSED; item 5 "A and B"; item 4 PID guard
- Owner answers: Q35 A (G3 final NOT PASSED, chain stops, limits into G8), Q35 C yes with guard (item 4 not counted
  against INDI where PID fails the same draw and INDI is not worse), Q34 "A and B" for item 5. Text: GATES "Owner
  amendment S243"; full answers in JOURNAL.md S243.
- Acted on: cuts of RC208/RC221/S223/RC226 lifted. Order: G6 item 7 corners (CPU, chain per
  results/g6_item7_s212/PREP.md), Q34 key change + 4-run re-score, then G7 (f) unit 9 + F-10 review, (g), then G8.
- G6: cannot be PASSED in full (needs G3); its other items are still evidence for the report.
- Alternatives: re-open a firmware route (owner chose A); drop item 5 work (owner asked for it for G8).
- Overturned by: a new owner instruction only.

## D-ID-OK-LIMIT (S246, 2026-11-26): un-identified start is a reported limit, not refuse-to-arm (closes STATE action 4)
- Evidence: G6 item 7 flew `MC_INDI_ID_OK` 0 (gains x0.5, ACT_TC 0.05) on the 60 plant corners: 6 LOC in 58
  counted runs (278, 295 both keys; watchdog 262/264/269/292), 2 invalid (results/g6_item7_s212/TALLY_S244.md).
  D-G7-DEFAULTS overturn condition is met: the 0.5x state does not fly the whole G6 set.
- Choice: keep `MC_INDI_ID_OK` 0 as default and allow arming; state the limit in docs/en and report ch.4: the
  un-identified state is for the identification flight on a healthy vehicle (full battery, no weak motor, calm
  air), not a flight configuration over the G3 plant box.
- Alternatives: (a) refuse to arm while ID_OK 0 (rejected: D-IDENT owner Q6 B, INDI flies its own identification
  manoeuvre, so it must arm un-identified; also a firmware behaviour change after FREEZE-10 without a gate failure
  cause shown on a log); (b) ID_OK 1 in 4040 (rejected in D-G7-DEFAULTS, claims an identification not run).
- G7(c): its scripted test (default params hash == validated files) is unaffected. The G7 verdict text states that
  the default ID_OK 0 state is flown and scored with this limit, not validated over the plant corners.
- R1 (refuse to arm without eRPM, design/airframe_requirements.md) is NOT decided here: enforcing it is firmware
  after freeze, rewording it changes the F-3 requirements list (owner question). Left open for G7/G8.
- Overturned by: an owner instruction, or a firmware route that makes the un-identified state pass G6 item 7.

## D-F10-PUBLIC-NAMES (S248): public names flagged by the whole-branch F-10 review
- Context: results/g7_s248/F10_WHOLE_BRANCH_REVIEW.md lists MAJOR public names: MC_INDI_DT_MAX, MC_INDI_INJ_RAMP,
  MC_INDI_XY_P/XY_VP (duplicate MPC_XY_P/MPC_XY_VEL_P_ACC), uORB math-symbol fields (a_c, a_f, t_f, t_c, nu,
  inject), unwritten IndiRateFeedforward.timestamp_sample, duplicate multisine generator.
- Choice: (1) rename the two misleading parameters after checking in the source what each one limits (the review
  reads DT_MAX as a torque-increment limit; STATE listed it as a guard param: verify first), with bench params
  files, docs/en and report updated in the same session; neutral (same values). (2) Remove the unwritten
  timestamp_sample field (nothing reads it: grep first); if a consumer exists, justify instead. (3) Keep
  MC_INDI_XY_P/XY_VP (INDI module gains with their own validated defaults; yaml text names the MPC_ analogue).
  (4) Keep uORB field names, define each symbol and unit in the .msg comment: bench scorers that are gate
  evidence read them by name, and a rename would invalidate keyed scripts. (5) Multisine duplicate: justify
  (two separate modules, no shared lib for test excitation) in the G7 verdict.
- Alternatives: rename everything (rejected: (4) breaks keyed evidence scripts); justify everything (rejected:
  (1) names mislead a reader, which F-10 forbids).
- Overturned by: a source check showing a name in (1) is accurate, or an owner instruction.

## D-F10-NEUTRAL-S249 (S249): public-name and comment fixes invalidate no gate row
- Commits 8423db867b (MC_INDI_DT_MAX -> MC_INDI_INC_MAX, MC_INDI_INJ_RAMP -> MC_INDI_INJ_AMPR, .msg comments),
  7eaf225535 (docs/en, report), 5987dde746 (comments). Source check (results/g7_s249/P3C_PUBLIC_NAMES.md): DT_MAX
  bounds the torque increment per cycle, INJ_RAMP is a rate-setpoint excitation amplitude; both old names misled.
- Neutral: same type, default, range and logic; C++ diff is the 6 renamed lines (read by orchestrator); 13/13 unit
  tests, SITL build; 5987dde746 changes comments and help text only (second key P3B_KEY2.md finding closed: the stock
  velocity integrator is reset before every update, McIndiPosControl.cpp:1071-1074).
- Gate evidence stays valid: it was flown on pinned binary 903eae63 with the old names; bench
  quad5in_indi_defaults.params keeps MC_INDI_DT_MAX for that binary (mapping in P3C_PUBLIC_NAMES.md). Report and
  docs give the new names with the mapping.
- Kept per D-F10-PUBLIC-NAMES: MC_INDI_XY_P/XY_VP, uORB field names; multisine duplicate justified in G7 verdict.
- Overturned by: a test or object diff showing a behaviour change in these commits.

## D-F10-NEUTRAL-S251 (S251, 2026-11-27): esc_status and sp_source helper extraction invalidates no gate row
Decision: accept 042e38a1dd (IndiEscThrust.hpp, IndiRateSetpointSource.hpp) as behaviour-neutral. Rate module .o
objdump identical (file-name line only). Pos module .o differs in register allocation/branch layout (6920 vs 6923
instructions, relocations equal): the loop is moved verbatim (diff read by the orchestrator) and isFresh evaluates
the old `valid && age(t) <= kEscMaxAge` expression; a temporary differential test over 2,000,000 random esc_status
inputs against a verbatim copy of the old code gave equal valid flags, bit-identical means and equal age results
(results/g7_s251/P6B_TESTS.md). Gate rows were flown on binary 903eae63, which is not rebuilt.
Alternatives: revert the pos extraction and leave row 7 MISSING (G7 (b) gap); test via a module harness (no harness
in O-11 scope). Overturn if: a SITL flight of HEAD differs from 903eae63 on a G5 events row beyond seed tolerance.

## D-OWNER-Q36 (S258, 2026-11-27): R1 enforced, INDI blocks arming without fresh eRPM on every motor
Owner answer Q36 B (lifts FREEZE-10 for this change only). Mechanism: `mc_indi_rate_control` registers once as an
external arming-check component (`register_ext_component_request`, `register_arming_check` only, no mode) and answers
each `arming_check_request` with `arming_check_reply` `can_arm_and_run = false` plus a health/arming event while any
motor in `CA_*` geometry has missing or stale eRPM (same age/frozen criteria as the in-flight O-5 detector,
MC_INDI_ERPM_TO/FRZ). Commander zero diff (O-11) holds: the generic external-check path already exists.
Alternatives: (a) commander pre-arm check: rejected, O-11; (b) refuse to output in INDI while disarmed with no
telemetry: does not block arming, motors would still spin up on arm; (c) check in the position module: not started
in every mode (acro/stabilized have only the rate module). In flight nothing changes: the reply is only consumed for
arming, and the O-5 modelled fallback keeps running on in-flight loss.
Tests: at most 5 in total (owner), unit and/or SITL, each break-checked. Gate rows invalidated: none expected
(telemetry present in every gate flight, so the check always passes); the SITL arming test shows arming still works
with telemetry. Overturn if: a gate-config SITL flight fails to arm, or a reply ever reaches commander in flight with
can_arm_and_run false and changes the mode.

## D-OWNER-Q37 (S259, 2026-11-27): INDI also refuses arming while its measured path is disabled
Owner answer Q37 B (lifts FREEZE-10 for this change only, like Q36). Change: `IndiErpmArmingCheck` refuses arming
while the measured torque is not in use (`MC_INDI_W_MAX` = 0 or no rotor geometry in `CA_*`), with its own event, so an
INDI airframe that was never configured for rpm telemetry cannot arm. Effect on defaults: `MC_INDI_EN` = 1 with the
firmware default `MC_INDI_W_MAX` = 0 no longer arms; the stock default (`MC_INDI_EN` = 0, PID) is unchanged.
Alternatives: (a) keep the check off at W_MAX 0 (Q37 option A): leaves limit (1), rejected by the owner; (b) give
W_MAX a non-zero default: no value transfers across airframes (D-AF defaults), rejected.
Tests (owner: at most 3 more, each break-checked): 6th = unit test, disabled measured path refuses; 7th = SITL flight,
arming refused with rpm telemetry missing, accepted once it is back (closes limit (5)). Then cherry-pick e6af4b6b0d and
this change onto the firmware-only branch and re-run the G7 checks there. Gate rows invalidated: none (every gate
flight had W_MAX set and telemetry); the agent lists any gate params file with W_MAX 0. Overturn if: a gate-config
SITL flight fails to arm.

## D-OWNER-PDF (S260, 2026-11-28): professional PDF report, LaTeX on the host
Owner directive 2026-11-28 (QUESTIONS.md): presentation work on G8 only, no flight, firmware or result change.
Choice: lualatex + latexmk on the host (installed: tikz, pgfplots, booktabs, fontspec, cleveref, tcolorbox; no siunitx,
no biblatex, no pandoc), TikZ block diagrams (no draw.io: not installed, TikZ allowed by the owner), matplotlib figure
scripts in `bench/report_figs/` reading committed results only, one build script `report/pdf/build.sh`.
Layout: `report/pdf/main.tex`, `preamble.tex`, `chapters/NN_*.tex`, `diagrams/*.tex`, `figures/*.pdf` (generated).
Shared palette (diagrams, plots, headings): indiblue #1F4E79, indiorange #C55A11, indigrey #595959, indilight #DCE6F2,
indigreen #548235, indired #A50021.
Work split: S260 skeleton + front chapters, diagrams, figure scripts (parallel, disjoint files); later sessions the
design/analysis/validation/limits/bring-up chapters from the markdown sources, then the traceability appendix, then
a fresh-eyes review (no project context) and a page-by-page visual check by the orchestrator, then DONE.
Alternatives: pandoc from the markdown chapters (not installed, keeps the development trail); draw.io (not installed).
Naming: the PDF calls gates G1-G8 "acceptance criteria C1-C8" (G1/G2 clash with the INDI effectiveness symbols);
the traceability appendix maps Cn = Gn.
Overturn if: the host LaTeX cannot build a package the layout needs (then build in a container image).

## D-PR1-REFACTOR (S271, 2026-12-02): owner-review refactor of PR #1 (owner Q38, plan 7355967856)
Design: design/pr_review/REFACTOR_DESIGN.md (facts: REFACTOR_INVENTORY.md; triage: TRIAGE.tsv).
Choices beyond the owner plan, with alternatives:
- Measured torque/thrust in control_allocator via a shadow ControlAllocationPseudoInverse (alt: subclass in module;
  alt: keep a matrix copy in the rate module, rejected by the owner plan). CA library zero diff.
- Frozen-rpm detection moves with it; eRPM arming check stays in the rate module on the topic (alt: arming check in
  the allocator, rejected: allocator would register an INDI-only check).
- Feed-forward: keep indi_rate_feedforward; MPC_INDI_EN=1 with MC_INDI_EN=0 refused with a critical message (alt:
  attitude-setpoint route, needs mc_att_control diff, excluded by Q38; alt: valid=false + warn, untested combination).
- Watchdog, SetpointExtrapolation removed (no gate log shows either needed). Kconfig + MPC_INDI_EN double switch.
- MC_INDI_ID_OK removed with K defaults halved (default behaviour identical). XY gains: stock MPC_* defaults, INDI
  values in the INDI airframe.
Gate evidence: G2-G6 INDI rows rest on the moved code; re-planned in P5 (FREEZE-10 lifted for touched files).
Overturn if: see the note's last section (torque scale mismatch, Takeoff needs a stock edit, a P6 loss of control
that the removed watchdog or extrapolation would have covered).

## D-OWNER-Q39 (S278, 2026-12-03): INDI-mode design note and gate table accepted, N3 hold at the stale point
Owner answer A to Q39 with one difference: N3 holds the position and yaw captured when the setpoint went stale, not at
entry. Acted on: `MODE_DESIGN.md` section D (hold reference, setpoint source, reuse table), `MODE_GATE_AMENDMENTS.md`
(N3, G5.11), GATES.md "Owner amendment Q39". G5.8 RC/link loss without a commander exit is recorded as stock
behaviour. Coding of `pr/indi-sim` then `pr/indi-control` (directive item 10d) starts.
Alternatives: entry capture (spec text before Q39), rejected by the owner (drifts after a long setpoint leg).
Overturn if: owner amendment only.

## D-ALLOC-CLAMP (S280, 2026-12-03): measured motor state clamped to [0, 1] before allocation
Key 2 of the allocator (design/pr_review/PR_CONTROL_D23_KEY2.md MAJOR 1): with u_meas > 1 on one motor (rpm ratio up
to 1.5 is accepted), no increment scale is feasible, so MODE_DESIGN B step 5 dropped the whole increment, roll and
pitch included, exactly at full thrust. Choice: clamp u_meas to [0, 1] in MeasuredRotor (pre-refactor behaviour, the
one the v1 chain flew); the allocator keeps its defensive clip. Measured torque then saturates at full thrust, a
gap the actuator blend absorbs.
Alternatives: feasibility evaluated around clip(u_meas) only (keeps the unclamped torque estimate, more code).
Overturn if: a P6 run shows a sustained torque error at full thrust that the clamp causes.

## D-MODE-SETPOINTS (S288, 2026-12-04): INDI mode requests offboard setpoints
Problem: the INDI mode never receives trajectory_setpoint (hold-only). MAVLink LOCAL_NED and sim_scenario_player
publish it only when vehicle_status.accepts_offboard_setpoints, which commander copies from the mode's
register_ext_component_request.request_offboard_setpoints (default false). Study: design/pr_review/SETPOINT_SOURCE.md.
Choice: set `request_offboard_setpoints = true` in McIndiControl::registerMode() (as mc_raptor does); no
replace_internal_mode. Stock modules stay at zero diff.
Alternatives: (a) leave hold-only like mc_nn_control (trajectory rows unflyable); (b) a module-private setpoint topic
(needs a new publisher, not usable from MAVLink); (c) stock mavlink change (violates zero diff).
Limits: SET_POSITION_TARGET_GLOBAL_INT stays OFFBOARD-only (stock code); no offboard-loss failsafe is added for an
external mode, the module's 200 ms stale hold is the only protection (docs page text).
Overturn if: the fix probe (constant LOCAL_NED setpoint leg in INDI) shows no trajectory_setpoint at the sender rate,
or a failsafe fires on sender stop.

## D-OWNER-Q40 (S291, 2026-12-04): retest option B with harsher wind; N1 tilt jump (a); PRs now
- Owner answer (QUESTIONS.md "OWNER ANSWER Q40"): option B of design/pr_review/RETEST_PLAN.md (pre-test, G2, G4,
  G5, N1-N5 rows, new G3 of 150 runs, PID on 60 same seeds, no saturation corner, no weak motor stacked with sag),
  but steady wind 0-8 m/s and gust peak <= 12 m/s (S293 correction: the owner first wrote 0-10 / 15, reduced it the same day; S291 recorded the first text) instead of 0-3 / <= 6. C or a 300-run extension decided after B.
- Q40b: N1 tilt jump = |mean truth tilt over [e, e+0.1 s] - mean over [e-0.1 s, e)|, limit 5 deg (G5.7).
- Trim pr/indi-sim injectors to the B set and open the PRs now (P4.e).
- Consequence: the wind range is new for the 600 g 5-inch model. Before it enters the G3 set (O-13, lesson 7) the
  PID reference flies the corner (8 m/s + 12 m/s gust) once; if PID cannot fly it, ask the owner before the campaign.
- Overturned by: the owner only.

## D-N4-TILT (S293, 2026-12-04): N4 exit tilt uses the same truth-tilt step as N1
- Decision: the N4 (exit) tilt criterion keeps the Q40b (a) definition that `bench/n1n4_edges.py` already applies
  through the shared `_tilt_jump`: |mean truth tilt over [e, e+0.1 s) - mean over [e-0.1 s, e)| <= 5 deg. N4 has not
  been tested yet, so this is the definition before its first test, not a change after it.
- Alternative: restore the G5.7 error against `vehicle_attitude_setpoint` at exit, where the stock setpoint exists.
  Rejected: right after the edge that setpoint is the stock controller's first output after its own mode entry, so the
  error would score stock re-initialisation (a PX4 fact per the owner scope note of 2026-11-21) as an INDI hand-over
  fault; a truth step measures the physical jump the hand-over causes on both edges, with one function and one test.
- Same limit (5 deg), no threshold lowered. NaN (empty window) -> NOT-COMPUTED, investigated, never a pass.
- Overturn if: a real exit edge shows a tilt fault the step misses (for example a slow tilt drift over 0.3-1 s after
  exit that the stock setpoint error would catch), or the owner asks for G5.7 at exit.

## D-G2ACC-EST (S294, 2026-12-04): G2 acceleration cell estimates L with the measured acceleration
- Problem (key 2 REJECT, results/p6s3_scorer_key2_s294/G2ACC_KEY2.md B1): the INDI acceleration law cancels a plant
  force d (a = T c + (1 - T) d), so key 1's `L = -c/(c + d)` (valid only when d adds to c) gives no crossover and a
  false pass. The fault is in the estimator, not in amendment row 14, whose text (sim force d at the plant, c =
  commanded acceleration, same thresholds) stands unchanged.
- Decision: option (b). Same injection, same break point c, add the vehicle acceleration a per excited bin:
  `L = -c (a - d) / (a (c - d))` (= F T under the firmware structure). Cross-check per bin: `-c/a` against the
  analytic P-PI law F from the logged MC_INDI gains (G2 asks for a linear-model cross-check). No crossover, < 3
  periods, or a failed G2 run-validity condition -> INVALID, never a pass.
- Alternatives: (a) test-only injection at a_c: rejected, the owner chose no injection in the PR (MODE_DESIGN
  item 8); (c) plant-output break `-(a - d)/a`: a different loop than row 14 names.
- Before first use: synthetic structure-B plant (with the measurement filter) within 0.5 deg / 1 dB, key 2 re-check.
- Overturn if: the synthetic or flight cross-check shows -c/a departs from F (structure B does not hold), or the
  owner reads row 14 differently.
- S298 (2026-12-04): re-opened after the one-session cause search (results/p6_g2_accel_s297/CAUSE_S298.md, verdict
  unresolved). Overturn condition NOT met: c = -F a holds per bin (0.96-1.06), so the estimator stands. The INVALID
  flags look like real dynamics, not an estimator defect: c->a |A/D| up to 2.4 at the 8 Hz top bin (coh ~1, true
  peak above the band, about 4 dB margin on the inner c->a loop, hidden in L = F T because F attenuates ~10x there),
  and an amplitude-dependent c->a response at 0.2-1 Hz (0.4-0.76 at 1.0 m/s^2). Next: one probe, z, amplitudes 0.25 /
  0.5 / 1.0, band to ~20 Hz, log the post-limit c; then decide whether the c->a loop is its own G2 break point.
- S299: amplitude probe (results/p6_g2_accel_amp_s299): estimator still holds; small-signal margins at amp 0.5 PM 61 /
  GM 14.5 dB / DM 258 ms, but every amplitude INVALID (8 Hz |T| 1.55-4.73, coherence < 0.9). Row verdict = test
  definition -> owner Q42.

## D-G52-SP (S299, 2026-12-04): G5.2 step = velocity plus its position integral, then hold
- Context: MODE_GATE_AMENDMENTS G5.2 says "same steps as velocity setpoints in trajectory_setpoint". With velocity
  only (position NaN) nothing holds position: z drifts 0.03 m/s around the step and the final value of the
  overshoot and settle metrics is undefined (pre-test results/p6_g5_2_s299/README.md).
- Decision: during the step send vz 1 m/s for 2 s (vx 3 m/s for 1 s) with the matching position ramp; after it,
  hold position at the ramp end. Overshoot and 2 % settle are measured against that end point (d = 2 m z, 3 m x),
  limits unchanged. This is how the posctl stick step of v1 ended (position lock after release), so the test and
  its limits keep their meaning; it does not ease the test (the ramp is the same, the hold is required).
- Scorers g52_check.py and g51_g52_key2.py get step edges and the accepted nav_state as arguments; stick path
  unchanged; the change gets a second key before gate use.
- Alternatives: velocity-only with a later position lock at zero speed (closer to posctl braking, more harness);
  velocity-only (no defined final value).
- Overturn if: the owner reads "velocity setpoints" as velocity-only.

## D-OWNER-Q41 (S302, 2026-12-04): N2 frozen case = frozen while the motor commands vary
- Owner answer A: N2 DONE on the 9 runs of results/p6_g5_n2_s297. Calm-hover frozen rpm is a stated limit
  (not observable by the command-variation detector; outcome: entry, exit by failsafe after 1.4 s, no LOC), in GATES
  "Owner amendment Q41-Q45", the docs page and v2, with the outlook the owner added: a later detector that needs no
  command variation (same raw rpm value repeated for N samples; real ESC rpm jitters, the sim may not).

## D-OWNER-Q42 (S302, 2026-12-04): G2 acceleration cell z NOT PASSED as written; artefact check first
- Owner answer B amended: row 14 z NOT PASSED as written (P6.G2.ACCEL FAILED); amp-0.5 margins (PM 61, GM 14.5 dB,
  DM 258 ms) are information. One investigation (leaf P6.G2.ACCEL_INV) first settles whether the 8 Hz c->a peak is
  real or an artefact of T = (a-d)/(c-d): direct small sine/chirp on the acceleration setpoint with d = 0, a vs c,
  measured and ground truth. Mostly artefact -> evidence to the owner (A may be reconsidered). Real -> B as written
  (specific-force filter, motor lag; firmware only if a probe removes the peak; freeze rule). xy cell not flown.

## D-OWNER-Q43 (S302, 2026-12-04) and D-OWNER-Q44: one shaped setpoint for G5.2 and G5.3M
- Owner answers B with guardrails (both). Shaping fixed here before any flight (D-G52-SP amended), no tuning after
  results, limits unchanged. Each step/leg is a jerk- and acceleration-limited velocity profile 0 -> V -> 0 (S-curve,
  constant-jerk segments) with the same displacement as before; position = integral of the shaped velocity, then hold
  at the end point. Stock values (main defaults; 4040_gz_quad5in sets none of them):
  horizontal a_max = MPC_ACC_HOR 3.0 m/s^2, jerk = MPC_JERK_AUTO 4.0 m/s^3; vertical a_max = MPC_ACC_UP_MAX 4.0 up /
  MPC_ACC_DOWN_MAX 3.0 down, jerk = MPC_JERK_AUTO 4.0. V: G5.2 z 1 m/s over 2 m, x 3 m/s over 3 m (as flown S299);
  G5.3M legs V = MPC_XY_CRUISE 5 m/s over 20 m. Setpoint fields as flown before (position + velocity, no new field).
- INDI and PID fly the identical setpoint file, both reported. If INDI still overshoots clearly more than PID (G5.2 z
  ~2x, or G5.3M speed), that is a real finding: one shared cause search for both rows.
## D-OWNER-Q44 (S302, 2026-12-04): see D-OWNER-Q43 (shared shaping)

## D-OWNER-Q45 (S302, 2026-12-04): kill and disarm handling in mc_indi_control
- Owner answer B amended: on kill/lockdown and on disarm the module stops publishing and resets its loop states (one
  status sample logged at the reset). If the kill is released while the INDI mode is still selected, the module
  restarts exactly as at a normal entry (states from the current measured rotor speed, no stale increments). Unit
  test break-checked, two keys; 9K/9R re-flown 3 seeds, limits unchanged; plus one information-only run per seed with
  the kill released after ~0.5 s in INDI (transient reported, no limit, not a gate).
- Rows invalidated: 9K, 9R (re-flown). The change must leave the normal entry/exit path unchanged (key 2 checks the
  diff is confined to kill/disarm); otherwise N1, N4 are re-flown too. Rows without kill or disarm in INDI stay valid.

## D-OWNER-Q46 (S309, 2026-12-04): G5.2 / G5.3M shaped setpoint gets acceleration feed-forward
- Owner answer B: the shaped setpoint file carries the profile's acceleration as feed-forward (derivative of the same
  shaped profile, nothing tuned), identical file for both stacks, x step stays 3 m (peak 2.08 m/s), limits unchanged.
  Re-fly INDI and PID 3 seeds each (serial, A-66), both keys. If both stacks still fail: A, rows FAILED as written,
  stated as a stack-independent test-shape limit with INDI <= PID reported.
- Overturned by: nothing within P6 (owner answer).

## D-OWNER-Q47 (S309, 2026-12-04): G5.8 link row reference instrument fixed, definition kept
- Owner answer C: the G5.8 driver logs telemetry_status at full rate (driver only, no PR change). One log checks that
  last logged hb_gcs sample + COM_DL_LOSS_T = gcs_connection_lost rise; then 3 seeds, limit 1 s unchanged, both keys.
  Also reported: exit - flag rise (option B metric) and the 5.27 s last-hb-sent -> flag figure as stock behaviour
  (docs page, v2).
- Overturned by: the check log showing sample + 3 s != flag rise at full rate (then owner question).

## D-OWNER-Q48 (S310, 2026-12-04): G5.8 link reference = gcs_connection_lost rise
- Owner answer A to Q48 (Q47 C check failed: telemetry_status ~1 Hz, last hb sample + 3 s is 1.009 s before the flag).
  Row scored on linkq1-3 without re-fly: PASS 3/3 both keys (exit 10 ms after the flag); the old-reference 0/3 is
  kept beside it (GATES "Owner amendment Q48"). Supersedes the reference of D-OWNER-Q47.
- Alternatives: B FAILED as written (stack-independent); C finer instrument (stock change, out of scope).
- Overturned by: a link-loss case where commander raises the flag but the mode does not leave within 1 s.

## D-THRMIN-5IN (S315): INDI thrust floor of the reference airframe = its MPC_THR_MIN (0.05)
Cause (results/p6_g5_5_s311/CAUSE_S315.md, both logs and a fix probe): MC_INDI_THR_MIN default 0.12 is 12 % below the
quad5in hover thrust 0.137, so INDI can command only ~1.2 m/s^2 downward; the o5/o6 z-sine needs 2.47 m/s^2 and its
downward half-waves are clipped (V RMS 0.59-0.64 m). Probe o6 s1 with 0.05: V RMS 0.068 m, floor never reached.
Decision: airframe 4040_gz_quad5in on pr/indi-control sets `param set-default MC_INDI_THR_MIN 0.05` (same as its
MPC_THR_MIN; PID flies with 0.05). Firmware default 0.12 kept (generic quads hover at 0.3-0.5); the docs page says to set
MC_INDI_THR_MIN like MPC_THR_MIN. Not a test change: limits and scenario unchanged.
Alternatives: change the yaml default (affects every airframe, not needed); floor scaled from the hover-thrust estimate
(firmware design change, two keys; owner call if the fixed floor fails); set it in the test driver only (rejected:
the shipped airframe would not be the flown configuration).
Invalidates (freeze rule): G5.5 o5/o6 INDI (re-fly 3 seeds); any other P6 INDI row whose log shows thrust at the 0.12
floor (scan before re-fly). Overturn if a re-flown row shows loss of attitude authority near the lower floor.

## D-THRHOV-5IN (S318): INDI hover thrust of the reference airframe = its MPC_THR_HOVER (0.137)
Cause (results/p6_g2_accel_z_s317/CAUSE.md, logs; fix probe results/p6_thrhov_probe_s318/README.md): airframe
4040_gz_quad5in never set MC_INDI_THR_HOV, so it kept the 0.5 default; IndiPositionLoop converts acceleration to thrust
with g / hover_thrust, i.e. 19.6 instead of 71.6 m/s^2 per unit thrust: vertical INDI increment x3.6 (11 dB). The 0.12
floor masked the resulting 8.6 Hz z oscillation; with the 0.05 floor (D-THRMIN-5IN) it grows (a_z 8-12 Hz rms 1.17).
Probe s1 with 0.137: rms 0.001, c->a peak 1.04, PM 62 deg, GM 16.5 dB. It is a physical parameter set wrong, not a gain.
Decision: 4040 sets `param set-default MC_INDI_THR_HOV 0.137` (3f7ff4996f, pr/indi-control). Firmware default 0.5 kept;
the docs page states MC_INDI_THR_HOV must equal the airframe's hover thrust (a 3x error makes the z loop oscillate).
Alternatives: read MPC_THR_HOVER or hover_thrust_estimate instead of an own parameter (design change, owner directive
item 3 wants own MC_INDI_* parameters; offered in Q50 as an outlook); set it in drivers only (rejected, as D-THRMIN-5IN).
Invalidates: every P6 INDI row flown before 3f7ff4996f (all flew with the x3.6 z increment); scope of re-fly = Q50.
s297 G2.ACCEL margins are floor-clipped and are not quoted. Overturn if a re-flown row shows a new z-loop problem at 0.137.

## D-OWNER-Q49 (S334, 2026-12-05): G5.11 xy re-flown with a persistent EKF reset
Owner answer A. The driver sends the 43003 reset with a small param3 (about 0.05 m) so GNSS fusion cannot pull the
estimate back without a counted reset. Pre-test 1 INDI + 1 stock Hold flight; if the estimate still returns without a
counted reset, fall back to B (row FAILED as written, test defect, both stacks reported). Validity "counter increments
once" becomes "each increment is one event". Scoring and limit unchanged. C (global anchoring) not now.
Overturn: the pre-test shows the estimate returning without a counted reset (then B).

## D-OWNER-Q50 (S334, 2026-12-05): re-fly every P6 INDI row flown with MC_INDI_THR_HOV 0.5
Owner answer A. G5.2, G5.3H, G5.3M, G5.5, G5.8, G5.9K, G5.9R, G5.11 yaw, N1, N3, N4, N5 go back to TODO and are re-flown
on the binary with 3f7ff4996f (4040 sets 0.137), 3 seeds, same scripts and limits. N2 kept (no INDI output). 0.137 was
checked by the owner (T/W 7.3; logs agree). Outlook for the report limits (no firmware change in this freeze): no silent
0.5 default for high-T/W airframes (use the stock hover thrust estimate, which does not learn in the INDI mode today, or
refuse/warn when MC_INDI_THR_HOV and MPC_THR_HOVER differ a lot).

## D-AUTO-B-G2ACCELZ (S334): G2.ACCEL z coherence rule applied as written (owner directive 2026-12-05, rule B (i), Q51 A)
The scorer drops crossover-decade lines with coherence < 0.9 instead of invalidating the run; invalid only if fewer than
2 coherent lines remain on each side of crossover (decade fc/sqrt10..fc sqrt10). Linearity judged on the kept lines.
Limits unchanged. Second key on the diff + synthetic self-test, then re-score the 4 fixed-binary logs (no flight).
GATES gets a "Scorer conformance" note. Overturn: the owner marks the digest line.

## D-AUTO-A-G4CHATTER (S334): G4 command chatter cruise NOT PASSED (owner directive 2026-12-05 item 6, Q52 A)
Strict GATES rule: cruise 0/9 on the 33.3 Hz line (RMS 6.9-8.1e-4, both keys agree on all 18 logs); hover 9/9 PASS.
PID guard, same scenario cruise_harsh_s1, same two scorers: the 33.3 Hz line is present at 5.0-5.1e-4 but not sustained
(< 3 consecutive windows), so PID is not flagged. Rule A's "PID also fails" is therefore not strictly met; the owner
settled the row explicitly in item 6 (NOT PASSED with the PID value, no probe), which is the stricter outcome. Limit
unchanged; report says "INDI fails, line also present in PID at the floor". Evidence results/p6_g4_s320/CHATTER_SCORES.md.

## D-AUTO-B-G57 (S334): G5.7 INDI edges scored with the N1 truth-tilt jump (owner directive 2026-12-05, rule B (ii)+(iii), Q53 A)
mc_indi_control publishes no vehicle_attitude_setpoint, so the v1 metric measures braking, not tracking. For edges into
or out of the INDI mode, attitude is scored with the N1 truth-tilt jump (bench/n1n4_edges.py, keyed); nav_state 23 is
added to the sequence list; the >= 1.5 m/s speed rule applies only to edges from modes that can be moving (P/M), H/A/S
entries are scored at their actual speed and reported. Limits unchanged. Second key on the diff + self-test, re-score
the S327 logs with both keys; exit-edge thrust NaN investigated, not dropped. GATES gets a "Scorer conformance" note.

## D-AUTO-A-G2RATE (S334): G2.RATE roll/pitch PM below 45 deg in both stacks (owner directive 2026-12-05, rule A, Q54 A)
INDI key 1 PM 43.3-44.8 deg on 10 cells; PID same cells 40.9/42.1 deg. Limit 45 kept. Before closing NOT PASSED: an
independent key-2 margin script (bench/g2_rate_key2_cli.py, self-test) confirms the INDI and PID numbers. Yaw (4/5
invalid on coherence) re-flown at higher amplitude, scored by both keys. Not a safety row, rule A exception not hit.

## D-OWNER-ACTC-TUNE (S335): ACT_TC fix, then K_R/K_P 7.0 for roll/pitch margins (owner directive 2026-12-05 evening)
- Step 1 (fix, not a tune): 4040 sets MC_INDI_ACT_TC 0.033 (identified tau, D-ACTC-RULE), pr/indi-control 715240e744.
  roll/pitch_800_s1 PM 44.1/44.2 deg (+0.7), GM 10.3 dB, both keys (results/p6_actc_fix_s335): below the 46 deg line.
- Step 2 (bounded grid, 6 of <= 12 flights, results/p6_actc_tune_s335/GRID.md): LEAD +15 % +0.02 deg (dropped);
  K_R=K_P -15 % 46.18 deg (0.18 headroom, rejected); K_R=K_P 7.0 (-30 %, at the bound) PM 48.8-49.4 deg, GM 10.1-11.3 dB,
  DM 27-33 ms on roll 800/400/267 and pitch 800, both keys. Set in 4040, pr/indi-control bd0c93e7e0.
- Alternatives: ROLL_P/PITCH_P lower (not flown, K met the target first); LEAD +30 % (LEAD showed no effect).
- Risk: lower rate bandwidth; tracking, disturbance rejection, G3 and G4 are checked only by the item 4 re-fly.
- Overturn if: the full roll/pitch cell set misses 46 deg, or the re-fly of the DONE rows fails a row the old gains passed
  (then owner question: K at the -30 % bound leaves no grid room).

## D-FREEZE-S335: new freeze for the P6 re-fly (owner directive 2026-12-05 evening, item 1) [SUSPENDED S336, see D-OWNER-K-RESPONSIVE]
pr/indi-control bd0c93e7e0, px4_sitl_indi sha256 be8d4a6bf287190c811efdbcb497dfcec3ee2083020f0376d09fae9ec06d9c04. Roll/pitch
G2.RATE 10/10 both keys (results/p6_g2_rate_s335). Every DONE P6 INDI row and the paused Q50 rows are re-flown on it
(item 4); all earlier P6 INDI evidence is for the old binaries only. Firmware changes after this follow freeze discipline.

## D-OWNER-K-RESPONSIVE (S336): highest K meeting PM 45, tracking pre-test before the freeze (owner 2026-12-05 13:10)
Owner choice (QUESTIONS.md evening directive item 2b): prefer responsiveness. Pick the HIGHEST K_R=K_P that meets the
gate limit PM >= 45 deg (not the 46 deg pre-test target) on the full roll/pitch cell set, both keys. K 8.5 gave 46.18 deg
at roll_800: fly it at roll 400/267 and pitch 800/400 first; K 7 only if 8.5 misses 45. Before the freeze, fly that K on
one G2.STEP_RP pre-test and one G5.2 seed (K 10 = reference). Tracking passes -> freeze there. Tracking fails at that K
but passes higher -> freeze at the lowest K passing tracking, G2.RATE roll/pitch NOT PASSED (rule A, PID values), K 7 /
8.5 PM points as information. Tracking fails at every K up to 20 -> owner question with the table.
Consequence: D-FREEZE-S335 (K 7, bd0c93e7e0) was declared on G2.RATE alone, against this text: SUSPENDED, it is a
candidate only. Its 10/10 roll/pitch cells stay valid evidence for K 7. Supersedes "freeze after item 4a" of
D-OWNER-ACTC-TUNE. Overturn: only by the owner.

## D-AUTO-B-G2RATEYAW (S336): G2.RATE yaw loop break at Ue (owner directive 2026-12-05 rule B (i), A-69)
The scorer did not apply what GATES says it measures (loop gain at the plant input): the INDI yaw law adds G2_Y du/dt, so
the break is Ue = (1 + j w G2_Y/G1_Y) U. Key 1 changed (g2_rate_cell.py, self-test, roll/pitch identical); limits unchanged.
Before use: key 2 reviews the diff, and g2_rate_key2_cli.py gets the same break. Open: 4/5 yaw cells invalid on the
crossover-decade coherence rule (lines >= 31.6 Hz); D-AUTO-B-G2ACCELZ is the precedent to check (rule C) next session.
Overturn: a sim-side check that the spin-up term has the other sign, or the owner.

## D-AUTO-C-G2RATECOH (S337): G2.RATE coherence rule applied as written (owner directive 2026-12-05, rule C per D-AUTO-B-G2ACCELZ)
Same mechanism as G2.ACCEL z: the rate scorer invalidated a run on any line < 0.9 in the crossover decade, GATES says
such lines are dropped. Both scorers now drop them; invalid only with fewer than min(2, excited lines) kept on a side
(rule B (iii): a ~1 Hz phase wrap at the 1 Hz band edge has one excited line below it by construction). Alternatives:
flat 2 (all 10 roll/pitch cells invalid by construction), ask the owner (same kind as Q51, so rule C). Limits
unchanged. Key 1 48dc1b064b; key 2 in results/p6_g2_rate_yaw_s336/COHERENCE_KEY2.md. Effect: yaw 5/5 S330 cells valid,
margins unchanged; those logs are the old config, so yaw evidence is the frozen re-fly. Overturn: key 2 shows the
~1 Hz crossing is a real crossover that needs 2 lines, or the owner marks the digest line.

## D-REFLY-PROVISIONAL (S338): fly the frozen re-fly chain on the K 8.5 candidate before Q55 is answered
Context: the supervisor reports 3 sessions without a DONE leaf; every open P6 leaf needs flights on the frozen binary,
and the freeze waits for Q55 (STEP_RP definition + confirm K 8.5). The machine is idle meanwhile.
Decision: launch results/p6_refly_frozen_s337/chain.sh now on pr/indi-control 56a25bc633 (sha 356c9d3a, K 8.5), the
binary Q55 recommends. The freeze is NOT declared; STEP_RP is not in the chain and is not flown or scored. The chain's
cells are provisional: no scoring, second key or result notes on them until Q55 is answered. If Q55 confirms K 8.5,
they are the frozen-config evidence (D-FREEZE then, scoring per the README). If Q55 names another K, the cells are
discarded (raw output deleted, nothing committed) and the chain is re-pointed and re-flown.
Alternatives: wait idle (S337 choice; costs ~3.7 h wall per answer cycle and leaves the plan stalled); declare the
freeze now (rejected: rule 4 "still ask" and Q55 as written).
Cost: CPU only (112 flights) plus one launch agent; at worst one discarded batch.
Overturned by: the owner objecting to provisional flights, or Q55 naming another K (then discard as above).

## D-AUTO-B-HOLEREPORT (S338): hole_report.py numpy-2 uint8 crash (owner directive 2026-12-05, rule B (i))
hole_report.py (G2 hole-window validity) crashed on every axis under numpy 2.x in the Docker image: np.where(armed,
nav_state, -1) on a uint8 column. Fix: cast nav_state to int64 (e7ab756da0, self-test S338a/b fails old, passes new);
key 2 AGREES, 0 findings (287c4808d9, results/p6_refly_frozen_s337/HOLE_FIX_KEY2.md). No window, threshold or verdict
logic changed; the script now applies the GATES clause it claims to. Yaw pre-test re-score: margins unchanged; amp
0.003 holes outside the window (valid), amp 0.006 has 3 holes in the window -> needs the GATES leave-out check.
Overturned by: a log where the int64 cast changes a window for in-range nav_state values.

## D-FREEZE-K85 (S340, 2026-12-05): freeze declared at K_R = K_P 8.5 (owner Q55 answer)
Binary: pr/indi-control 56a25bc633, SITL sha256 356c9d3a (K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700, THR_HOV 0.137).
Supersedes the suspended D-FREEZE-S335. D-REFLY-PROVISIONAL accepted by the owner: the chain
results/p6_refly_frozen_s337 counts as P6 evidence (finished 16:16, 98/112 ok; 14 N1N4/N2/N3 seed 2-3 runs failed on a
chain.sh naming bug, re-flown on the same binary). G2.STEP_RP scored per Q55 A (truth horizontal acceleration vs
setpoint, overshoot <= 5 %, settle <= 450 ms in a 2 % band; tilt reported). Firmware changes from here follow freeze
discipline. Overturned by: a gate failure with a cause shown on a log that needs a firmware fix.

## D-G57-POSTB (S340): G5.7 re-flown with the shipped MC_INDI_POS_TB
The flown-vs-shipped check (owner directive 2026-12-05 evening item 7; results/p6_refly_frozen_s337/G7_ALL_S340.md)
found g57_s1-s3 flew MC_INDI_POS_TB 1.0 (a line of the S327 params file) against 0.3 shipped; every other row flew as
shipped. Flown != shipped is a class (ii) mismatch, so the 3 cells are not evidence: chain.sh strips that line too and
G5.7 is re-flown (3 flights, same binary). Alternative rejected: accept with a note (the row would not test the shipped
default). No firmware change.

## D-Q49-FALLBACK-B (S342, 2026-12-05): G5.11 xy closed FAILED as written (D-OWNER-Q49 fallback B)
Pre-test with the 43003 reset at param3 0.05 m (driver copies in results/p6_g5_11_q49_s342, bench untouched), seed 1,
frozen binary 356c9d3a. The estimate-minus-truth offset falls from ~(0.6, 0.8) m to ~(0.07, 0.15) m within 5 s with one
counted reset only, in both stacks: the D-OWNER-Q49 overturn condition, so B applies as the owner pre-decided (no
question). Both stacks fail the 0.5 m limit (INDI 0.771 m, tilt 1.14 deg; stock Hold 0.530 m, tilt 9.80 deg). After the
reset INDI holds the new frame, Hold flies back. param3 0.05 read back from vehicle_command 43003 in both logs (S342; one seed per
stack). Overturn: the log shows param3 was not applied (then re-fly with the value applied).

## D-AUTO-B-G2STEPYAW (S343, 2026-12-05): yaw step scored from trajectory_setpoint (owner directive 2026-12-05, rule B (ii))
The v1 G2-STEP scorers detect the step on `vehicle_attitude_setpoint`, which the INDI mode does not publish. Change:
option `--sp-source trajectory_setpoint` in both keys (9ce4a7dab7), same t_on rule (>= 50 % of the step vs the 1 s
median), window, metrics and limits. Alternative rejected: publish the stock topic from the mode (firmware change after
the freeze). Second key AGREES, tests break-checked. Result: P6.G2.STEP_YAW PASS 3/3 both keys (est overshoot <= 0.21 %,
settle <= 1035 ms of 1350). Overturned by: an owner objection in the digest (row reopens).

## D-G3P6-PRE (S344, 2026-12-05): P6 G3 tooling and pre-test set
- G3 runner/sampler ported as new files (bench/g3p6_run.py, g3p6_sample.py; e8e5315c1f): the v1 files are chain-pinned.
  The sampler patches the v1 box to option B (D-OWNER-Q40): wind 0-8 m/s, gust peak <= 12 m/s, C3 without its saturation
  pin (gust 12 + mass +30 %), C4 steady 8 / peak U[9, 12], no saturation, weak motor dropped when sag is also drawn.
- Pre-test = 19 runs: the 15 injector extremes minus x_saturation (index 8, outside the option-B box: not flown) + 5
  sampled. Alternative (fly it as an injector check) rejected: no option-B run uses that injector.
- Side effect, reported not changed: the no-weak-with-sag rule lowers the weak-motor share of LHS draws from ~30 % to
  ~18 %. Alternative (redraw to keep 30 %) rejected: changes the v1 table more than option B asks.
- Lemniscate setpoints reach trajectory_setpoint over MAVLink, not the sim player (same mode input).
- Overturn: key 2 (results/p6_g3_pre/BOX_KEY2.md) finds the box differs from option B, or PRE shows a set-up fault.
- Key 2 (results/p6_g3_pre/BOX_KEY2.md, e8e5315c1f): AGREES. MAJOR (dropout SIM_GZ_ERPM_DRP from boot vs amendment "after
  entry") resolved without change: dropout is the GATES "whole flight" rate factor, so the INDI segment sees it in full;
  "applied after entry" covers the loss/frozen events, which are anchored after entry. A dropout that blocks entry shows
  as an item-1 failure (no INDI segment) and is explained, not excluded. C3 redefinition named in the result README.

## D-AUTO-B-G3EXIT (S345, 2026-12-05, owner directive 2026-12-05 rule B (iii))
G3 runs where the INDI mode exits on rpm telemetry loss (designed exit to stock) had no event hold, so g3_checks.py
could not score them. g3_checks.py is pinned by 7 chains, so a wrapper bench/g3_checks_early_exit.py routes runs with
`g3_timeline.early_exit`: item 1 over [fault onset, exit + 5 s] with unchanged limits, items 2-5 reported NOT REACHED
(never PASS); other runs go to g3_checks.main() byte-identical (cmp on pre runs 000, 019). Self-test 4/4
(tests/test_g3_checks_early_exit.py). GATES "Scorer conformance (2026-12-05, rule B (iii))". Key 2 pending before first
gate use (B150). Overturn: owner digest objection, or GATES requiring items 2-5 on exit draws.
S394 key 2: bench/g3_checks_key2_early_exit.py (e6267c639b, written blind to key 1 code), review AGREES 0 BLOCKER
(results/p6_g3_b150/KEY2_EARLY_EXIT_REVIEW_KEY2.md). Keys agree on 16/16 B150 exit draws. Disclosed with the verdict:
drop/excursion are cut at the land/RTL start per the GATES item 1 text (both keys); RTL starts 0.12-0.99 s before the
exit on all 16, and whole-window counting would flip 11 draws to FAIL (report both).

## D-AUTO-C-G3ITEM2 (S346, 2026-12-05, owner directive 2026-12-05 rule C, per D-OWNER-Q34-Q35)
G3 pre-test 016/017 item 2 FAIL, INDI-only (PID passes item 2 on the same draws and seeds, PID_REF.md). Cause search
(one session, logs only, results/p6_g3_pre/OSC016_017_CAUSE.md): every flag is at 2.00 Hz, the band edge, decided by the
5 deg/s line-RMS floor. 016: lemniscate content, q +-123 deg/s vs PID 70, INDI skirt 1.5-2.5 Hz 7-17x PID. 017: real
continuous 1.5 Hz hold cycle, ~6.5 deg/s RMS (limit 5), tilt ~0.7 deg; a 1.2 deg/s 1.5 Hz component exists in both stacks
before entry and INDI amplifies it x5.5. No saturation, no stale rpm. The scorer applies the GATES item 2 text as written.
Same kind as v1 draw 3 (2 Hz INDI-only item 2, counted NOT PASSED under Q35 A): count 016/017 as item 2 failures, no test
change, no cause search beyond this session. A firmware fix needs the owner (freeze): added to Q57 as a scope option.
Overturn: owner digest objection, or a GATES amendment that excludes manoeuvre content below the band.

## D-OWNER-Q56 / D-OWNER-Q57 (S347, 2026-12-06): one unfreeze for two firmware fixes
Q56 answer B: rate-limit the acceleration demand at mode entry (two keys), re-fly N1, G5.7, G5.9R, N3; report the N1
stopping distance before/after. Q57 answer: literature first (design/q57_literature.md, about one session), implement a
published method if it removes the steady gap on draw 007 without masking the rpm-loss exit or changing nominal motors,
else option B (slow per-motor gain estimate, bounded, held under saturation, logged). Two keys, closed-loop unit test with
a 0.7 motor (break-checked), probe on draw 007. Both fixes lift FREEZE D-FREEZE-K85 for mc_indi_control only; then one
re-fly of every P6 INDI row on the new binary, a new freeze, then B150/PID60. 016/017 stay counted (D-AUTO-C-G3ITEM2).

## D-Q56-ENTRY (S347, 2026-12-06): jerk-limited acceleration demand after mode entry
Choice: on the entry edge the position loop's acceleration demand starts from the measured acceleration and may change
by at most J_entry x dt per cycle (vector slew limit); the limit releases for the rest of the activation on the first
cycle the limited demand meets the unlimited one. J_entry is a new parameter (m/s^3), default from the N1 probe: the
largest value that keeps the 3 m/s entry collective step under 10 % of hover with margin. Alternatives: (a) a stopping
trajectory in SetpointHold (v seeded from measurement, constant deceleration): its feed-forward is itself a step unless
also jerk-shaped, more code; (b) rate-limit the collective only: leaves the tilt step. Overturn: N1 3 m/s still > 10 %,
stopping distance from entry longer by more than ~20 %, or a G5.7 entry degrades.

## D-Q57-GAP (S347, 2026-12-06): per-motor command gain estimate in IndiAllocator (Q57 step 2)
Literature (design/q57_literature.md): x_weak scales command->rpm (EC_MIN/MAX x sqrt 0.7), u_meas is the true thrust,
so G1 adaptation (Smeur 2016) cannot remove the gap; closest published fix is the per-motor rpm-error integral of Tal &
Karaman; nothing published covers it exactly -> option B, corrected: scaling only the increment leaves a deficit
(1-g) u_meas, so the whole command is divided. Law per motor i: g_i = clamp(LPF_tg(u_meas_i) / LPF_tg(u_model_i), 0.5,
1.2), u_model = the module's actuator model (ACT_TC, delay) driven by the sent command, so motor lag is not read as gain
loss; update only while rpm fresh, not frozen, not saturated, u_model above a floor; else hold; reset to 1 on entry.
Allocation in output space with per-motor limits [g_i u_min, g_i u_max], sent u_i = u_des_i / g_i. g_i logged in the
status topic; never feeds the rpm-loss exit. tau_g a parameter, default from the draw-007 probe over {0.2, 0.3, 0.5, 1.0} s
(0.5-1 s may be too slow: 133 deg at +0.9 s). Overturn: draw 007 still LOC at the fastest tau_g, nominal g_i off 1 by
> 3 %, or a G2.RATE margin drops below its limit.

## D-Q56-ENTRY-DEFAULT (S347, 2026-12-06): MC_INDI_ENT_JERK default 30 m/s^3 kept
N1 3 m/s entry probe, seed 1 (results/p6_entry_probe_s347/README.md, binary 4d2044ec): step 15.12 % (old) -> 0.47 / 0.38 /
0.41 % at J 15 / 30 / 50; settle 0.42 m from entry in all (old 0.43 m); max excursion 1.59 / 1.28 / 1.29 m (old 1.37 m):
the ramp does not lengthen the stop (owner Q56 check). J 30 = J 50 within noise, J 15 overshoots +0.3 m; 30 keeps margin
below the 50 cap. No firmware change. Overturn: the 3-seed re-fly shows N1 > 10 % or excursion > old + 20 %.

## D-GAIN-TC-DEFAULT (S361)
MC_INDI_GAIN_TC default for the REFLY2 binary: 0.2 s. Alternatives: 0.3 s, 0.5 s (KEY2 MINOR: yaml/code default
mismatch 0.5 vs 0.3). Evidence: PROBE007 both 0.2 and 0.3 remove the draw-007 LOC and converge g_0 to 0.701; item 5
quiet error 0.93 m at 0.2 vs 1.26 m at 0.3 (one draw, one seed). Implement as one firmware commit on pr/indi-control
(yaml default and code default equal, closes the KEY2 mismatch MINOR), rebuild, then REFLY2. Overturn if REFLY2 or
B150 shows gain-estimate noise or oscillation attributable to the faster estimate (g_i ripple in hover).

## D-AUTO-C-G4AGREE (S369): REFLY2 G4 key agreement judged as in S337 (rule C, precedent)
S337 (results/p6_refly_frozen_s337/SCORES_G2_G4.md, G4.PROFILES) judged key 1 vs key 2 by each key's own verdict on
the GATES limits, with no relative agreement tolerance. The S368 agent's 2 % relative tolerance had no source in
GATES or S337. Applied the S337 rule: both keys PASS 18/18 on limits, so the profiles agree (worst difference R20
-6.6 % rel = 0.0027 % abs, against a 1.0-3 % limit). Chatter cruise 9/9 on the 33.3 Hz driver line stays NOT PASSED
(D-AUTO-A-G4CHATTER). Leaf P6.REFLY2.G4 FAILED (profiles PASS, chatter cruise NOT PASSED), as at S337.
Alternatives: keep 2 % (no source, would make 14/18 rows "disagree" at 1e-3 % abs); ask the owner (precedent exists).
Overturn if GATES gains a written key agreement tolerance.

## D-AUTO-A-G52 (S372): G5.2 s1 x settle fails in both stacks, rule A (owner directive 2026-12-05 item 1)
REFLY2 G5.2 s1 (binary 0986b4b7): INDI x settle 4.059 s (key 1 4.06, key 2 4.059) > 4 s limit; s2, s3 pass. PID
reference, same scenario, seed, binary and both unmodified scorers (results/p6_refly2/G52_PID_REF.md): x settle 4.30 s
(key 1) / 4.301 s (key 2), FAIL. Both stacks fail the same limit on the same cell; INDI is closer to the limit than PID,
and G5.2 is not a safety row (G5.9, G5.11, N1-N5), so the rule A exception does not apply. Decision: no cause search,
limit unchanged, P6.REFLY2.G5A G5.2 NOT PASSED 2/3 with the PID value next to it; the report says "fails in both
stacks". Note: S337 frozen config passed s1 at 3.06 s; the Q56 entry/Q57 gap fixes moved it by 1 s, recorded as
information only. Overturned if the owner marks the digest line, or a key re-score shows a different INDI value.

## D-OWNER-G4CHATTER (S379): G4 cruise chatter PASSED with a stated limit (owner directive 2026-12-06 evening item 2)
Supersedes D-AUTO-A-G4CHATTER (and item 6 of the 2026-12-05 morning directive, item 5 of the evening directive, for
this row). Evidence: the strict detector flags 9/9 cruise cells at 33.3 Hz (RMS ~8e-4 vs limit 5e-4); the S346 probe
(results/p6_g4_chatter50_s346) shows the line follows the ~33 Hz trajectory setpoint stream of the harness (at 50 Hz
the 33.3 Hz line falls to 8e-5, a 50 Hz component appears, no window flagged); stock PID shows the same line at 5.0e-4,
not sustained. Owner decision: harness artefact, G4.CHATTER cruise PASSED with a stated limit (harness setpoint rate);
hover PASS 9/9 as scored; G4.PROFILES PASS 18/18. Leaves P6.G4.CHATTER and P6.REFLY2.G4 DONE. Report v2 states the
strict-detector numbers, the cause shown on a log, the PID value, and the outlook (setpoint interpolation/filtering in
the mode for low-rate offboard streams). No firmware change in this freeze. Owner decision: not re-opened by us.

## D-FREEZE-0986b4b7 (S385, 2026-12-06): new freeze after the Q56/Q57 re-fly (D-OWNER-Q56, D-OWNER-Q57 item 3)
Binary: pr/indi-control f360337378, SITL sha256 0986b4b7 (K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700, THR_HOV 0.137, entry
demand rate limit, allocator gain remover MC_INDI_GAIN_TC 0.2). Supersedes D-FREEZE-K85. Hashes:
results/p6_refly2/chain_freeze.sha256. Flown = shipped on all 16 follow-up logs plus the first re-fly log
(results/p6_refly2/FREEZE_CHECK.md, DEFAULTS_DIFF.md; only MC_INDI_EN allowed; the yaml-vs-g5_freeze_s157 lines of the
script are the v1 reference set, not a flight mismatch). REFLY2 verdicts on this binary: RATE PASS 15/15, G4 PASS,
ACCEL FAILED (xy PM 30.5-32.8), STEP FAILED (STEP_RP 6/6 never settle, YAW PASS), G5A FAILED (G5.2 s1, rule A), G5B
FAILED (G5.11 xy, D-Q49-FALLBACK-B), N1 PASS 3/3. These REFLY2 leaves supersede the s337 evidence of the P6.G* rows for
v2. No firmware change is pending (none of the failed rows has a log-shown fix). Next: P6.G3.B150 and P6.G3.PID60 on
this binary. Overturned by: a gate failure with a cause shown on a log that needs a firmware fix.

## D-G3P6-SEED (S387, 2026-12-07): B150 master seed 20261207
B150 draws come from `g3p6_sample.py campaign 20261207` (option B ranges, wind 0-8 / gust <= 12, GNSS nominal 110/110),
indices 0-149; the 3-run pre-test flies indices 0-2 of the same set. Alternatives: a fresh seed for the batch (the pre-test
draws would then not be part of the 150), or the v1 seed (wrong ranges). Chosen so that the pre-test runs are B150 runs and
the seed is the launch date, fixed before any result. Overturned by: a set-up fault in the drawn set (then a new seed,
recorded here before any B150 score). Open before B150: STATE item 7 (no saturation corner in the option-B set).

## D-G510-COVER (S388): G5.10 saturation coverage under option B
Context: P6.G5.10 was SKIPPED (S311) as "covered by G3 C3"; the option-B G3 set (D-OWNER-Q40) has no stacked
saturation + weak-motor corner, so B150 does not cover it (sat only in the P6.G3.PRE extreme x_saturation draw,
g3p6_sample.py). Chosen: G5.10 stays SKIPPED; its only coverage is that P6.G3.PRE draw (results/p6_g3_pre/, outcome
as scored there) and the v2 report lists it as a limit (one run, not a campaign; G5.10 INVALID both stacks stands). Alternatives: add a saturation corner to B150
(changes the owner-chosen option B: owner question), fly G5.10 again (INVALID both stacks at pre-test, no motor held
>= 0.99 for 1 s). Not a row drop: the row status is unchanged, only its coverage note. Overturned by: the owner
asking for a saturation corner, or the owner reading one draw as too thin.

## D-AUTO-B-G3NAVSKIP (S395, 2026-12-07, owner directive 2026-12-05 rule B (i))
P6.G3.B150/PID60 item 2: `g3p6_post.sh` runs key 1 (`g3_checks.py`) without `--skip-nav-change`, while GATES "Class C
(Q27 item 6)" applies the 3 s post-`nav_state`-change skip on both keys (key 2 always skips). 11 of 14 item-2 key
disagreements come from it (results/p6_g3_b150/ITEM2_KEYS_S395.md). Chosen: re-score key 1 with the existing flag (no
scorer code change, limits unchanged) and table the skipped land-entry lines for both stacks as GATES requires.
`g3p6_post.sh` is not edited while the batch runs; the final scoring re-runs key 1 with the flag on every draw.
Alternatives: keep the flagless key 1 (contradicts GATES text); count any key-1 flag (stricter than the text).
Overturned by: the owner reading Q27 item 6 as not applying to P6.

## D-AUTO-C-G3ITEM2KEYS (S395, 2026-12-07, owner directive 2026-12-05 rule C)
When both conformant keys disagree on G3 item 2 near the limit (window-grid offset 0.25-0.3 s from different airborne
thresholds; INDI 10, 34, 74, PID 21 so far), the draw counts as an item-2 failure. Precedent: S199 v1 verdict counted
"fail on at least one key" (accepted by the owner, Q26-Q35); S337 judges each key on the limit with no relative
tolerance. "Confirmed on both keys" in Owner amendment S211b governs only the chain halt. Alternatives: pass unless
both fail (looser than precedent); third arbiter key (new script, not needed). Overturned by: owner.

## D-AUTO-C-N4HOLES (S397, 2026-12-07, owner directive 2026-12-05 rule C)
REFLY2 N4 hole_report FAIL on n1n4_hover_seed2 and n1n4_move1 (271 / 281 ms, 1.04 / 1.08 % controller class) is
entirely indi_control_status, a window-only module status topic that hole_report.py adds to the controller class but
GATES.md 88-94 does not name. Every GATES-class topic is under its limit (controller max 0.038 %, sim max 0.027 %,
longest hole 2.5 ms; results/p6_refly2/N4_HOLE_CLASS_S397.md). N4 stays PASS (edges 9/9). Precedent: the G2.RATE
verdict basis of S378 (HOLE_CLASS_CHECK_S378.md, same topic, same mechanism); that basis was the orchestrator's own,
not an owner answer, so the digest line asks the owner to mark it. No scorer change, no limit change. Alternatives:
re-fly N4 (same topic would gap again; tests nothing GATES names); rule B scorer change dropping the topic (not needed
to read the verdict). v2 states the status-topic gaps as a limit. Overturned by: owner (then N4 NOT PASSED as scored).
