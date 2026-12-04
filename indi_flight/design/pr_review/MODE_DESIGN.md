# INDI as its own flight mode: design note (item 10a of the owner directive 2026-12-02)

Status: S277 fix pass on the key-2 review (`MODE_DESIGN_KEY2.md`: BLOCKER w_max source, MAJOR output mapping, MINORs) and
on directive items 13-14 (APIs checked against `main`, not `feat/indi-flight`; `MC_INDI_ID_OK` dropped). Spec:
`indi_flight/QUESTIONS.md`, "INDI as its own flight mode". Where the spec left a choice, the choice is marked **Choice** with
the alternative. Items not checked are marked UNVERIFIED.

## A. Module and class structure

Module `src/modules/mc_indi_control` (Kconfig `MODULES_MC_INDI_CONTROL`). Pure-logic classes: no uORB, plain structs in and
out, one `*Test.cpp` each (gtest, as `NnControlChecksTest.cpp`).

| Class (files in the module dir) | Inputs | Outputs | Calls | Test |
|---|---|---|---|---|
| `McIndiControl` (`McIndiControl.cpp/.hpp`), shell | `vehicle_angular_velocity` (callback), `vehicle_attitude`, `vehicle_local_position`, `vehicle_acceleration`, `vehicle_status`, `vehicle_land_detected`, `esc_status`, `actuator_motors` (own last output), `trajectory_setpoint`, `arming_check_request`, `register_ext_component_reply`, params | `actuator_motors`, `register_ext_component_request`, `arming_check_reply`, `setpoint_config`, `unregister_ext_component`, `indi_control_status` (new msg, debug log) | the three classes below | `McIndiControlTest.cpp`: only the pure helpers it owns (`ModeGate`: active iff nav_state == mode id, entry edge, 200 ms freshness, hold capture) |
| `IndiPositionLoop` | p, v, q, specific force f_b, mean u, `u_valid`, allocator saturation flag, setpoint (p, v, a, yaw, optional jerk), `dt` | q_d, collective thrust (normalised), body rate feedforward | stock `PositionControl` (P-D on p, v, as the old `mc_indi_pos_control`) and `src/lib/indi_accel_control` (`IndiAccelControl`: acceleration INDI, jerk feedforward, collective blend) | `IndiPositionLoopTest.cpp` |
| `IndiRateLoop` | q, q_d, omega, omega_dot source (filtered gyro derivative), measured torque from `IndiAllocator`, `dt` | torque increment dtau (3), commanded torque | stock `AttitudeControl` (attitude P, as `mc_att_control`) and `src/lib/indi_rate_control` (`IndiRateControl`) | `IndiRateLoopTest.cpp` |
| `IndiAllocator` | dtau (3), collective thrust, measured rpm (4), `esc_status` ages, previous command | motor command u_cmd (4), measured torque (3), measured collective thrust, saturation flags, valid flag | `ActuatorEffectivenessMultirotor` (unchanged, `src/modules/control_allocator/VehicleActuatorEffectiveness`), `matrix::geninv` | `IndiAllocatorTest.cpp` (4x4 quad X, saturation cases, stale and frozen rpm), `MeasuredRotorControlTest.cpp` moved in |

Scheduling: one `px4::WorkItem` on `vehicle_angular_velocity`, as the old `McIndiRateControl`. Each gyro cycle: read latest
inputs, `IndiRateLoop` -> `IndiAllocator` -> publish `actuator_motors`. The position loop runs inside the same work item on each
`vehicle_local_position` update (flag set in the cycle, as `mc_nn_control`; no second work item or thread). Its output (q_d,
thrust) is held between updates. **Choice**: position loop inside the gyro work item; alternative: a second work item on
`vehicle_local_position` (needs a lock or a copy between the two, more state). The module runs always (started from `rc.mc_apps`
by `MC_INDI_EN`); outside the mode it only registers, answers arming checks and keeps its estimators idle.

## B. IndiAllocator

- State per motor: u_i = (omega_i / w_max)^2, omega = |`esc_status.esc[i].esc_rpm`| * 2 pi / 60 (`EscReport.msg` defines rpm; the stock gz bridge on `main` fills it from the rotor velocity in rad/s, so `pr/indi-sim` must publish rpm: check in its first commit), w_max = `MC_INDI_W_MAX`
  (module param, rad/s at `actuator_motors` = 1; default 0 = mode not enterable, event "set MC_INDI_W_MAX", as the R1 refusal
  of Q37). `main` has no rotor-speed param (`CA_ROTOR_W_MAX` exists only on `feat/indi-flight`), and w_max cannot be derived
  from `CA_ROTOR*` (they hold normalised coefficients, no speed). Rpm ratio above 1.5 is implausible and rejected (kept from
  `MeasuredRotorControl`).
- B: `ActuatorEffectivenessMultirotor::getEffectivenessMatrix(Configuration &, EffectivenessUpdateReason)` fills the
  configuration's 6x16 matrix from `CA_ROTOR*` (position, axis, `CA_ROTOR_KM`). The allocator keeps the 4 motor columns of
  rows roll, pitch, yaw, thrust z: E (4x4). The stock roll/pitch/yaw normalisation scale is not readable from a
  `ControlAllocationPseudoInverse` instance (only the setter is public), so B = diag(scale) * E with the scale recomputed
  in the module by the stock rule; `IndiAllocatorTest` checks it against the stock allocator's normalised matrix, so G1 keeps
  its meaning (normalised torque space, as the old chain). Quad X: B is square and invertible, B+ = B^-1 (`matrix::geninv`).
  **Choice**: own 4x4 inverse; alternative: `ControlAllocationPseudoInverse::allocate()` (does not know per-motor measured state or the priority order).
  Rebuilt on parameter change only. The geometry check (4 rotors, X layout: roll and pitch effectiveness signs and magnitudes
  per `CA_ROTOR*`, yaw signs alternate, det(B) not small) gates mode entry.
- Command: tau_c = tau_meas + dtau (torque), T_c = T_meas + dT (collective), where [tau_meas; T_meas] = B * u_meas (measured
  torque and collective thrust from the same B: one model for allocation and feedback). u_cmd = u_meas + B+ * ([dtau; dT]).
- Output mapping (key-2 MAJOR): u_cmd is published as `actuator_motors.control[i]`, which in stock PX4 is normalised thrust
  in [0, 1], the same convention `control_allocator` uses. The stock output driver (`MixingOutput` on `main`) inverts the
  thrust curve with `THR_MDL_FAC` and maps 0 to the ESC minimum (idle); both stay stock. So u_cmd and u_meas are the same
  quantity when `THR_MDL_FAC` matches the propulsion (1 for an rpm-linear command with thrust ~ omega^2; the reference
  airframe sets 1). This is the old chain's assumption too (torque -> `control_allocator` -> `actuator_motors`, measured
  side u = (omega/w_max)^2). What the map does not match (idle offset, `THR_MDL_FAC` error, battery sag) is a steady
  command/output gap, removed by the existing actuator blend (`MC_INDI_ACT_BLD` in `IndiRateControl`, collective blend in
  `IndiAccelControl`): decision 2 unchanged. `THR_MDL_FAC` set to the propulsion becomes an airframe requirement in the docs page.
  Checked on `main` (`MODE_DESIGN_RECHECK.md`): `FunctionMotors.hpp:81-120` applies the inverse only for `THR_MDL_FAC` in
  (0, 1] and maps negative values to NaN; `mixer_module.cpp:540-562` maps 0 to the ESC minimum. Hence: the idle offset makes
  u_meas > u_cmd at low thrust (a gap for the blend, largest near idle); the module never outputs NaN or a negative value
  (final clip to [0, 1]); `THR_MDL_FAC` outside (0, 1] is refused like `MC_INDI_W_MAX` 0; reversible motors are refused by
  the geometry check.
  Test: `IndiAllocatorTest` closed loop with a plant whose map differs (idle offset 0.05, `THR_MDL_FAC` error) converges.
- Saturation, priority roll/pitch > yaw > thrust, per-motor limits u_cmd in [0, 1] (the stock `actuator_motors` range;
  the collective floor `MC_INDI_THR_MIN` is applied upstream, in `IndiPositionLoop`, as `MPC_THR_MIN` in `PositionControl`):
  1. du = B+ * [dtau_rp; dtau_y; dT]. If all u_meas+du inside limits: done.
  2. Give thrust up first: scale dT by s in [0,1] (largest s with all motors inside limits at roll/pitch/yaw kept; bisection, 8 steps).
  3. If still outside at s = 0: scale dtau_y by s_y in [0,1] the same way (roll/pitch kept, dT = 0).
  4. If still outside at s_y = 0: scale dtau_rp by s_rp (dT = 0 and dtau_y = 0 increments).
  5. Final clip per motor, always (u_meas itself is clamped to [0, 1] in `MeasuredRotor`, D-ALLOC-CLAMP). This also covers u_meas already outside the limits (for example below 0 after an rpm
     dropout read as 0, or above 1 in a sag): then no scale is feasible, steps 2-4 end at 0, the clip applies, and the
     cycle is flagged `saturated`. Output flags: `saturated` (any scale < 1), `thrust_unachieved` (s < 1); `saturated` freezes the collective blend of `IndiAccelControl` (input `alloc_saturated`).
  **Choice**: sequential scaling on the increment (small, testable, matches the priority); alternative: stock `ControlAllocationSequentialDesaturation` (works on absolute actuators, no measured state).
- Frozen and stale rpm: `MeasuredRotorControl` (pre-refactor logic from `git show e375ef913a:src/modules/control_allocator/MeasuredRotorControl.{hpp,cpp}`) moves into the module as `MeasuredRotor.{hpp,cpp}` without the `ControlAllocator` coupling: sample > 20 ms old -> stale; failed telemetry frame (error count up) keeps the old sample and time; rpm bit-identical for `MC_INDI_FRZ_T` (0.5 s) while the command varied > 2 % -> frozen. Stale or frozen on any motor: allocator `valid = false`, `IndiRateLoop` falls back to its actuator model (`MC_INDI_ACT_TC`), `IndiAccelControl` gets `mean_u_valid = false`. Missing rpm on any motor for 100 ms in the mode: the next arming-check reply sets `can_arm_and_run = false` and commander applies its failsafe. The exit latency is set by the `arming_check_request` period, 300 ms on `main` (`externalChecks.hpp:71`), so 0.3-0.6 s; until then the loops run on the actuator-model fallback. There is no module-side exit.
- Quad X only. Any other geometry: the mode is not enterable (reply `can_arm_and_run = false`, event).

## C. Mode integration

- Registration as `mc_nn_control`: `register_ext_component_request` (name "INDI", `register_mode`, `register_arming_check`, `px4_ros2_api_version = LATEST`), reply gives `mode_id` and `arming_check_id`; unregister on stop.
- Arming-check reply every request: `mode_req_angular_velocity`, `mode_req_attitude`, `mode_req_local_position`, `mode_req_local_alt` true; others false. `can_arm_and_run` = rpm fresh on all 4 motors and no frozen motor and `MC_INDI_W_MAX > 0` and quad X geometry valid and params valid and not landed (D). Read from `externalChecks.cpp` on `main` (lines 150-213, confirmed by key 2): for an external nav mode, `can_arm_and_run = false` sets `mode_req_other` and clears only the arming bit of that mode group, so it blocks entering the mode and arming *in* the mode; arming in other modes is untouched. After touchdown inside the mode the reply turns false and commander's failsafe takes over. Event with reason, rate limited (as `ReportInvalidLimits` in `mc_nn_control`). Flight behaviour of this path: UNVERIFIED until flown.
- `setpoint_config`: `source_id = mode_id`, `type = TYPE_DIRECT_ACTUATORS`, `should_apply = true`, published on the activation edge (as `mc_nn_control`); stock controllers and `control_allocator` do not publish the motor setpoint while it applies (stock behaviour, zero diff).
- Run only while `vehicle_status.nav_state == mode_id` and armed. Publish `actuator_motors` only once `vehicle_control_mode.flag_control_allocation_enabled` is false (commander applied the direct-actuator setpoint type), so the module is never a second publisher in the gap between the nav_state edge and the stock allocator stopping (key-2 MINOR; upstream `mc_nn_control` does not gate this). The loops run (and are seeded) from the nav_state edge; only the publication waits. Outside: no `actuator_motors` publication. Exit on a commander failsafe or user switch: commander changes `nav_state`, the module sees the edge, resets all states, stops publishing; stock stack takes over. No module-internal failsafe action (no PID fallback in the module; the stock modes are the fallback by mode switch).
- Touchdown: none in INDI mode (corrected S287 per PR_CONTROL_D29_NOTES F5). The land detector does not use thrust-based ground contact for direct-actuator modes and the module does not disarm on touchdown; the user lands in a stock mode (limitation stated in the docs page).

## D. Entry and envelope

- Activation in flight only: entry edge accepted only if `vehicle_land_detected.landed == false` and `ground_contact == false`; otherwise the reply sets `can_arm_and_run = false`. Take-off and landing use stock modes.
- Bumpless entry. Every state is initialised from the measurement at the entry edge (first gyro cycle with the mode active):
  | State | Initialised from |
  |---|---|
  | `IndiAccelControl` filters, thrust filter, delay buffer (`reset(f_b, coll_cmd, mean_u)`) | f_b from `vehicle_acceleration`, mean u from rpm, `coll_cmd` = measured collective thrust |
  | collective blend b, jerk history | zero, `resetJerkHistory()` |
  | `PositionControl` velocity integrator | none: the module's `PositionControl` instance runs with a zero velocity I gain (`setVelocityGains(P, 0, D)`, stock API on `main`; `setVelocityIntegratorEnabled()` exists only on `feat/indi-flight`); no `resetIntegral()` needed, the integral stays zero with a zero I gain (corrected S287 per PR_CONTROL_D29_NOTES F10). The steady thrust gap is removed by the collective blend of `IndiAccelControl`, which is seeded with the measured collective thrust (row above). Stock `PositionControl` has no integrator seed setter (key 2). |
  | `IndiRateControl` sync filters, actuator-model state, delay buffers | measured omega, measured torque (`setMeasuredTorque`) |
  | rate setpoint lead | `resetSetpointLead()`, q_d = q |
  | `AttitudeControl` reference | q_d = measured q, yaw setpoint = measured yaw |
  | `IndiAllocator` | stateless: u_meas = measured rpm, first du = B+ * (feedback increment only) |
  | hold reference | p, yaw captured at entry (used until a first fresh setpoint arrives) |
- Setpoint source: `trajectory_setpoint` (latest). Upstream `mc_nn_control` reads the same topic but holds its own internal setpoint and resets it after 1 s; here the hold below replaces that. In real flight the publisher is an external application (ROS 2 / MAVLink offboard-style); the stock `flight_mode_manager` does not publish for an external mode; in SITL the scenario player does. Without a publisher the mode holds. Fresh if `timestamp` age <= 200 ms (module constant `kSetpointMaxAge`, not a param). Not fresh: hold the measured p and yaw captured at the moment the setpoint went stale (owner answer Q39, 2026-12-03; if no fresh setpoint arrived since entry, the entry capture). The capture is taken once, on the fresh -> stale edge, from the estimate of that cycle. Hold persists until a fresh setpoint arrives; velocity and acceleration feedforward are zero in hold. Leaving hold for a distant fresh setpoint: the position error is turned into a velocity setpoint bounded by `MC_INDI_XY_VMAX` / `MC_INDI_VMAX_UP/DN` (stock `PositionControl::setVelocityLimits`) and the tilt by `MC_INDI_TILT_MAX`, so no unbounded step; acceleration/thrust steps beyond those bounds are the G5 mode-switch limit's business (test in `IndiPositionLoopTest`). G5 transient limit: no thrust or attitude step beyond it at entry (test: `McIndiControlTest` entry transient with synthetic states).

## E. Parameters (module `mc_indi_control_params.yaml`; all new names `MC_INDI_*`, INDI tuning never writes PID params)

Existing params kept (same name, unit, default, moved to the new yaml; the old yaml stays on `feat/indi-flight`):
`MC_INDI_EN` (0; now "start mc_indi_control"), `MC_INDI_G1_R` 1757 rad/s^2, `MC_INDI_G1_P` 1640 rad/s^2, `MC_INDI_G1_Y` 205 rad/s^2,
`MC_INDI_G2_Y` 27 rad/s (G1/G2 defaults are those of the simulated 5-inch quad: said in the descriptions, identification
procedure in the docs page, directive item 14), `MC_INDI_K_R` / `_P` / `_Y` **10** rad/s (conservative default, directive
item 14: the value the firmware applied before identification via `MC_INDI_ID_OK` 0; the gate evidence flew 20, which the
docs page gives as the validated value after identification), `MC_INDI_ACT_TC` 0.05 s, `MC_INDI_LEAD` 1,
`MC_INDI_DELAY` 0 samples, `MC_INDI_ERPM_DLY` 1 sample, `MC_INDI_ACT_BLD` 1.0 s, `MC_INDI_INC_MAX` 1.0,
`MC_INDI_YAW_CUT` 0 Hz, `MC_INDI_XY_P` 1.2 1/s, `MC_INDI_XY_VP` 2.4 1/s.
From the refactor yaml (`src/modules/mc_pos_control/multicopter_indi_params.yaml`): `MC_INDI_POS_LPF` 10 Hz, `MC_INDI_POS_DLY` 1 sample, `MC_INDI_POS_TB` 0.3 s.
New: `MC_INDI_W_MAX` (rad/s at `actuator_motors` = 1, default 0 = mode not enterable; was `CA_ROTOR_W_MAX`, which `main` does not have), `MC_INDI_FRZ_T` 0.5 s (frozen window, was `CA_RPM_FRZ_T`, not on `main` either), `MC_INDI_XY_VMAX` and `MC_INDI_VMAX_UP/DN`, `MC_INDI_TILT_MAX` (deg), `MC_INDI_THR_MIN`, `MC_INDI_THR_HOV`: **Choice** own limit params (defaults = stock `MPC_XY_VEL_MAX` 12, `MPC_Z_VEL_MAX_UP` 3, `MPC_Z_VEL_MAX_DN` 1.5, `MPC_TILTMAX_AIR` 45 deg, `MPC_THR_MIN` 0.12, `MPC_THR_HOVER` 0.5; checked by key 2 in the `mc_pos_control` yaml); alternative: read the `MPC_*` params read-only (fewer params, but a PID tune then moves INDI limits, violating the rule). Z position and velocity gains: `MC_INDI_Z_P` 1.0 1/s and `MC_INDI_Z_VP` 4.0 1/s (new, defaults = `MPC_Z_P`, `MPC_Z_VEL_P_ACC`, checked by key 2).
Attitude loop gains (D26 decision): `MC_INDI_ROLL_P`, `MC_INDI_PITCH_P` 6.5 1/s, `MC_INDI_YAW_P` 2.8 1/s, `MC_INDI_YAW_WT` 0.4 (stock `MC_*` defaults; the mode never reads `MC_*` PID params). Rate limits, reference model and feedforward of the attitude loop stay at the `IndiRateLoop::Config` defaults.
Names are limited to 16 characters by the parameter system: `MC_INDI_RPM_FRZ_T`, `MC_INDI_Z_VMAX_UP/DN` and `MC_INDI_THR_HOVER` became `MC_INDI_FRZ_T`, `MC_INDI_VMAX_UP/DN`, `MC_INDI_THR_HOV`. `MC_INDI_ERPM_TO` is dropped (the 20 ms stale limit is the `MeasuredRotor` constant).
Count: 17 kept (K defaults changed, ERPM_TO dropped) + 3 from the refactor yaml + 10 new + 4 attitude = 34 `MC_INDI_*` params.
Dropped: `MC_INDI_ID_OK` (directive item 14: it silently halved the gains), `MC_INDI_SP_TO`, `MC_INDI_LND_SLEW`, `*_INJ_*`, `*_PINJ_*`, `MC_INDI_POS_EN` (item 8).
Read only (shared vehicle config, not tuned by INDI): `CA_ROTOR*` (geometry, `CA_ROTOR_KM`), `CA_AIRFRAME`; `THR_MDL_FAC` is not read but is a requirement (B, output mapping); `IMU_GYRO_CUTOFF`/`IMU_DGYRO_CUTOFF` (read: the torque filters of `IndiRateControl` use the same cutoffs as the sensors module's angular velocity and acceleration filters, so the torque stays in step with `vehicle_angular_velocity.xyz_derivative`; the old module did the same). `MC_INDI_EN` default 0: the module is inert and the mode not registered unless enabled (Choice: register only when enabled, as `MC_NN_EN`).

## F. Reused and removed

| Item | Fate |
|---|---|
| `src/lib/indi_rate_control`, `src/lib/indi_accel_control` (+ tests) | reused unchanged (check: `setMeasuredTorque` interface kept; `kMaxBlend` etc. unchanged) |
| `MeasuredRotorControl` (pre-refactor) | moved into `mc_indi_control`, de-coupled from `ControlAllocator`, tests moved |
| `IndiErpmArmingCheck` | logic reused in the arming-check reply, rewritten for the mode reply |
| `IndiMeasuredTorqueGate`, `IndiEscThrust` | reused if the allocator needs them (UNVERIFIED), else dropped |
| `FailsafeSetpoint`, `SetpointExtrapolation` | dropped: hold at the stale-setpoint point replaces them |
| `RateSetpointWatchdog`, `TorqueStampTracker`, `IndiRateSetpointSource`, `IndiRateFeedforwardGate`, `indi_rate_feedforward` topic | dropped (item 8) |
| `IndiInjection*`, `IndiPosInjection*`, `*_INJ_*`, `*_PINJ_*` | dropped (sysid) |
| `IndiAccelStage` (refactor), `IndiStageMode`, `EkfResetDetect`, `multicopter_indi_params.yaml`, `CA_ROTOR_W_MAX` / `CA_RPM_FRZ_T` allocator additions (replaced by `MC_INDI_W_MAX` / `MC_INDI_FRZ_T`), `PositionControl::setVelocityIntegratorEnabled()`, `actuator_torque_measured` extensions | dropped from the new branches (not on `main`); stay on `feat/indi-flight` |
| `mc_indi_rate_control`, `mc_indi_pos_control` | dropped (history only) |
| Stock `PositionControl`, `AttitudeControl`, `ActuatorEffectivenessMultirotor` | linked unchanged (zero diff). Their CMake targets are defined in the `mc_pos_control`, `mc_att_control`, `control_allocator` module dirs (key 2), so they exist only when those modules are enabled: the module's Kconfig `depends on MODULES_MC_POS_CONTROL && MODULES_MC_ATT_CONTROL && MODULES_CONTROL_ALLOCATOR` (always true where mc modules are built; `px4_sitl_indi` inherits them) |
| `msg/IndiPosStatus`, `IndiRateStatus` | replaced by one `IndiControlStatus.msg` (allocator valid, saturation scales, u_meas, tau_meas, mode state) |

## G. Branch split and packaging

`pr/indi-sim` (from `main`), one concern per commit. On this branch the sim-side files are:
`src/modules/simulation/gz_bridge/{GZBridge,GZMixingInterfaceESC}.{cpp,hpp}`, `module.yaml` (`SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_POL`, `_DRP`, `_LAT`, `_LOSS`, `_FRZ`, `SIM_GZ_DLY_ACT`, `_DLY_IMU`, `SIM_GZ_GPS_DLY`, `SIM_GZ_THR_SC`, `SIM_GZ_SEED`, `SIM_GZ_IMU_NSC`, `SIM_GZ_VIB_ACC/GYR/RPM/NB`),
`GZBridgeTest.cpp`, `server.config` (adds `dynamic_pose_hertz` 10000, for `SimGroundTruth`; affects every gz user: keep only if the campaign needs ground truth at step rate, say why in the commit), `msg/SimGroundTruth.msg`, `msg/SimScheduleApplied.msg`,
`src/modules/simulation/sim_scenario_player/*` (new module) with the `rcS` hook (`ROMFS/px4fmu_common/init.d-posix/rcS`, 6 lines), board lines (`CONFIG_MODULES_SIMULATION_SIM_SCENARIO_PLAYER=y` goes to the `px4_sitl_indi` variant, not `sitl/default.px4board`).
Needed by the new campaigns (mark when the campaign list is fixed): rpm/eRPM telemetry (`SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_*`): needed (mode entry requires rpm; frozen/dropout tests). `SimGroundTruth`: needed for G3/G5-style truth metrics. `sim_scenario_player` with `anchor nav_state=N` and `sp/pva` rows: needed (activates the mode, plays trajectory_setpoint); the `att`, `takeoff`, `land` rows only if the old tests are replayed: keep `takeoff` (stock take-off before the INDI switch), drop `att` (UNVERIFIED). `SIM_GZ_DLY_*`, `SIM_GZ_VIB_*`, `SIM_GZ_IMU_NSC`, `SIM_GZ_THR_SC`, `SIM_GZ_SEED`: only those a new campaign uses; the rest dropped. Injectors named in the directive are the `SIM_GZ_*` fault parameters (not the sysid `*_INJ_*`, removed by item 8). `4040_gz_quad5in` airframe (with `MC_INDI_W_MAX 2700`, `THR_MDL_FAC 1`, `MC_INDI_ACT_TC 0.033`; unknown `MC_INDI_*` names on `pr/indi-sim` alone only warn) goes to `pr/indi-sim` only if a campaign uses it.
Can the two be reviewed apart: yes. `pr/indi-sim` touches only `src/modules/simulation`, `msg/Sim*`, `rcS`; `pr/indi-control` touches only its own module, two libs, `msg/IndiControlStatus.msg`, `rc.mc_apps`, board variant, logger, docs. The only link is the campaigns (run on the stack) and the rpm telemetry (the control module needs rpm; hardware has it, so no code dependency). Decision: two stacked PRs, no single PR needed.
Packaging as `mc_raptor`: `boards/px4/sitl/indi.px4board` (copy of `raptor.px4board` with `CONFIG_MODULES_MC_INDI_CONTROL=y` and the scenario player; target `px4_sitl_indi`; `default.px4board` unchanged), `rc.mc_apps`: `if param compare -s MC_INDI_EN 1 ... mc_indi_control start` next to `MC_NN_EN` and `MC_RAPTOR_ENABLE`. Logging: `indi_control_status` in `LoggedTopics::add_debug_topics()` (`src/modules/logger/logged_topics.cpp`, one `add_optional_topic` line: the only stock-file edit, not a control module; flag it to the owner). Docs: `docs/en/advanced/mc_indi_control.md` plus a `docs/en/SUMMARY.md` entry, experimental badge.
Every shared file the branches touch (none is a control module): `msg/CMakeLists.txt` (`IndiControlStatus`, `SimGroundTruth`,
`SimScheduleApplied`), `ROMFS/.../rc.mc_apps` (start line), `ROMFS/.../init.d-posix/rcS` (scenario-player hook, sim branch),
`src/modules/logger/logged_topics.cpp` (one debug-profile line, as upstream `neural_control`), `docs/en/SUMMARY.md`,
`src/modules/simulation/gz_bridge/*` (sim branch). The owner is asked about the logger line in Q39.

## H. Gate amendment proposal

Full row-by-row table: `MODE_GATE_AMENDMENTS.md` (draft S277, checked by the orchestrator). No threshold is lowered; every
KEEP/AMEND row is re-flown on `pr/indi-control`; old verdicts stand as history. In short: runs start with a stock take-off
and an in-flight entry; setpoints come from `trajectory_setpoint` (scenario player). G2: without controller injection the
attitude/velocity/position cells merge into a torque-input and an acceleration-input cell per axis (plant-side sim
disturbance); G2-STEP roll/pitch becomes an acceleration step (now includes the outer loop). G3/G4: stabilized and acro
scenarios and item 6 dropped, 100 % INDI mode, telemetry-loss draws end with a failsafe exit. G5: stick, take-off, landing,
RTL, offboard-loss and false-maybe_landed rows dropped; switches, wind hold, waypoint sequence, offboard trajectories, RC
and link loss, kill/re-arm, saturation, EKF reset kept or amended; new rows N1 bumpless entry, N2 entry refused, N3 stale
setpoint hold, N4 exit silence, N5 stock regression with the module present. G6 inherits G2/G3/G5; item 7 runs the shipped
defaults (K 10) without `MC_INDI_ID_OK`.

## I. Open points and risks

1. Confirmed by code on `main` (key 2), not flown: the external-mode path with `can_arm_and_run = false` blocks only entering the mode.
2. Closed: no integrator seed exists; zero velocity I gain, thrust gap removed by the collective blend (D).
3. Closed by code (key 2): targets exist when the three stock modules are enabled (Kconfig `depends on`, F); the effectiveness class is a `ModuleParams` with a parent and can be instantiated in the module. UNVERIFIED until the first build.
4. Without `control_allocator` publishing, `actuator_motors` is published by this module alone; no `actuator_servos`, no `vehicle_torque_setpoint` consumers during the mode (logs, `failure_detector` motor checks that use `actuator_motors` keep working; `esc_status` based checks UNVERIFIED).
5. The commander failsafe leaves the mode only if the failsafe state machine switches `nav_state`; a motor failure inside the mode is not handled by the module (no handled-failure allocation; spec: quad X, no PID fallback).
6. Closed: the stock defaults quoted in E were checked by key 2.
9. Output mapping relies on `THR_MDL_FAC` matching the propulsion; residual gap removed by the blend (B). The claim that
   `MixingOutput` applies `THR_MDL_FAC` and maps 0 to the ESC minimum on `main` is confirmed by the targeted re-check
   (`MODE_DESIGN_RECHECK.md`: BLOCKER and MAJOR closed).
7. `IndiRateLoop` omega_dot source (filtered gyro derivative inside `IndiRateControl`) assumed as in the old module; UNVERIFIED that no `vehicle_angular_acceleration` input is needed.
8. Geometry validity thresholds (det(B), sign pattern) are not fixed yet; to be set with the allocator test.
