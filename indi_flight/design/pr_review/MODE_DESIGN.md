# INDI as its own flight mode: design note (item 10a of the owner directive 2026-12-02)

Status: draft for second-key review. Spec: `indi_flight/QUESTIONS.md`, "INDI as its own flight mode". Where the spec left
a choice, the choice is marked **Choice** with the alternative. Items not checked are marked UNVERIFIED.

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

- State per motor: u_i = (omega_i / w_max)^2, omega from `esc_status.esc[i].esc_rpm` (rad/s), w_max = `CA_ROTOR_W_MAX`
  (existing param, 0 = refuse the mode). Rpm ratio above 1.5 is implausible and rejected (kept from `MeasuredRotorControl`).
- B: `ActuatorEffectivenessMultirotor::getEffectivenessMatrix()` fills the 6x16 matrix from `CA_ROTOR*` (position, axis, `CA_ROTOR_KM`).
  The allocator keeps the 4 motor columns of rows roll, pitch, yaw, thrust z. With the multirotor normalisation scale
  (stock `ControlAllocation::setNormalizeRPY`, called in the module on its own `ControlAllocationPseudoInverse` instance used only for
  the scale and the matrix) B = diag(scale) * E, 4x4. Quad X: B is square and invertible, B+ = B^-1 (`matrix::geninv`).
  **Choice**: own 4x4 inverse; alternative: `ControlAllocationPseudoInverse::allocate()` (does not know per-motor measured state or the priority order).
  Rebuilt on parameter change only. The geometry check (4 rotors, X layout: roll and pitch effectiveness signs and magnitudes
  per `CA_ROTOR*`, yaw signs alternate, det(B) not small) gates mode entry.
- Command: tau_c = tau_meas + dtau (torque), T_c = T_meas + dT (collective), where [tau_meas; T_meas] = B * u_meas (measured
  torque and collective thrust from the same B: one model for allocation and feedback). u_cmd = u_meas + B+ * ([dtau; dT]).
- Saturation, priority roll/pitch > yaw > thrust, limits u in [u_min, u_max] (`MPC_THR_MIN`-based floor, 1):
  1. du = B+ * [dtau_rp; dtau_y; dT]. If all u_meas+du inside limits: done.
  2. Hold thrust at the part that fits: scale dT by s in [0,1] (largest s with all motors inside limits at roll/pitch/yaw kept; bisection, 8 steps).
  3. If still outside at s = 0: scale dtau_y by s_y in [0,1] the same way (roll/pitch kept).
  4. If still outside at s_y = 0: scale dtau_rp by s_rp; thrust and yaw are 0 increments.
  5. Final clip per motor. Output flags: `saturated` (any scale < 1), `thrust_unachieved` (s < 1); `saturated` freezes the collective blend of `IndiAccelControl` (input `alloc_saturated`).
  **Choice**: sequential scaling on the increment (small, testable, matches the priority); alternative: stock `ControlAllocationSequentialDesaturation` (works on absolute actuators, no measured state).
- Frozen and stale rpm: `MeasuredRotorControl` (pre-refactor logic from `git show e375ef913a:src/modules/control_allocator/MeasuredRotorControl.{hpp,cpp}`) moves into the module as `MeasuredRotor.{hpp,cpp}` without the `ControlAllocator` coupling: sample > 20 ms old -> stale; failed telemetry frame (error count up) keeps the old sample and time; rpm bit-identical for `MC_INDI_RPM_FRZ_T` (0.5 s) while the command varied > 2 % -> frozen. Stale or frozen on any motor: allocator `valid = false`, `IndiRateLoop` falls back to its actuator model (`MC_INDI_ACT_TC`), `IndiAccelControl` gets `mean_u_valid = false`. Missing rpm on any motor for 100 ms in the mode: leave the mode request (fail the arming-check reply; commander then applies its failsafe).
- Quad X only. Any other geometry: the mode is not enterable (reply `can_arm_and_run = false`, event).

## C. Mode integration

- Registration as `mc_nn_control`: `register_ext_component_request` (name "INDI", `register_mode`, `register_arming_check`, `px4_ros2_api_version = LATEST`), reply gives `mode_id` and `arming_check_id`; unregister on stop.
- Arming-check reply every request: `mode_req_angular_velocity`, `mode_req_attitude`, `mode_req_local_position`, `mode_req_local_alt` true; others false. `can_arm_and_run` = rpm fresh on all 4 motors and no frozen motor and `CA_ROTOR_W_MAX > 0` and quad X geometry valid and params valid. Read from `externalChecks.cpp`: for an external nav mode, `can_arm_and_run = false` sets `mode_req_other` and clears only the arming bit of that mode group, so it blocks entering the mode and arming *in* the mode; arming in other modes is untouched. Event with reason, rate limited (as `ReportInvalidLimits` in `mc_nn_control`). Flight behaviour of this path: UNVERIFIED.
- `setpoint_config`: `source_id = mode_id`, `type = TYPE_DIRECT_ACTUATORS`, `should_apply = true`, published on the activation edge (as `mc_nn_control`); stock controllers and `control_allocator` do not publish the motor setpoint while it applies (stock behaviour, zero diff).
- Run only while `vehicle_status.nav_state == mode_id` and armed. Outside: no `actuator_motors` publication. Exit on a commander failsafe or user switch: commander changes `nav_state`, the module sees the edge, resets all states, stops publishing; stock stack takes over. No module-internal failsafe action (no PID fallback in the module; the stock modes are the fallback by mode switch).

## D. Entry and envelope

- Activation in flight only: entry edge accepted only if `vehicle_land_detected.landed == false` and `ground_contact == false`; otherwise the reply sets `can_arm_and_run = false`. Take-off and landing use stock modes.
- Bumpless entry. Every state is initialised from the measurement at the entry edge (first gyro cycle with the mode active):
  | State | Initialised from |
  |---|---|
  | `IndiAccelControl` filters, thrust filter, delay buffer (`reset(f_b, coll_cmd, mean_u)`) | f_b from `vehicle_acceleration`, mean u from rpm, `coll_cmd` = measured collective thrust |
  | collective blend b, jerk history | zero, `resetJerkHistory()` |
  | `PositionControl` velocity integrator | thrust setpoint = measured collective thrust, via `setState` and `resetIntegral` then the integrator seed of `PositionControl` (UNVERIFIED: stock API name; alternative: no integrator, `MPC_*_VEL_I_ACC` = 0 in the module) |
  | `IndiRateControl` sync filters, actuator-model state, delay buffers | measured omega, measured torque (`setMeasuredTorque`) |
  | rate setpoint lead | `resetSetpointLead()`, q_d = q |
  | `AttitudeControl` reference | q_d = measured q, yaw setpoint = measured yaw |
  | `IndiAllocator` | stateless: u_meas = measured rpm, first du = B+ * (feedback increment only) |
  | hold reference | p, yaw captured at entry |
- Setpoint source: `trajectory_setpoint` (latest, topic as `mc_nn_control`). Fresh if `timestamp` age <= 200 ms (module constant `kSetpointMaxAge`, not a param). Not fresh: hold p and yaw captured at entry (or last refreshed setpoint captured at the moment it went stale: **Choice** entry capture as the spec says, alternative: capture at staleness, which drifts less after a long mission leg). Hold persists until a fresh setpoint arrives; velocity and acceleration feedforward are zero in hold. G5 transient limit: no thrust or attitude step beyond it at entry (test: `McIndiControlTest` entry transient with synthetic states).

## E. Parameters (module `mc_indi_control_params.yaml`; all new names `MC_INDI_*`, INDI tuning never writes PID params)

Existing params kept (same name, unit, default, moved to the new yaml; the old yaml stays on `feat/indi-flight`):
`MC_INDI_EN` (0; now "start mc_indi_control"), `MC_INDI_G1_R` 1757 rad/s^2, `MC_INDI_G1_P` 1640 rad/s^2, `MC_INDI_G1_Y` 205 rad/s^2,
`MC_INDI_G2_Y` 27 rad/s, `MC_INDI_ID_OK` 0, `MC_INDI_K_R` / `_P` / `_Y` 20 rad/s, `MC_INDI_ACT_TC` 0.05 s, `MC_INDI_LEAD` 1,
`MC_INDI_DELAY` 0 samples, `MC_INDI_ERPM_DLY` 1 sample, `MC_INDI_ERPM_TO` 0.02 s, `MC_INDI_ACT_BLD` 1.0 s, `MC_INDI_INC_MAX` 1.0,
`MC_INDI_YAW_CUT` 0 Hz, `MC_INDI_XY_P` 1.2 1/s, `MC_INDI_XY_VP` 2.4 1/s.
From the refactor yaml (`src/modules/mc_pos_control/multicopter_indi_params.yaml`): `MC_INDI_POS_LPF` 10 Hz, `MC_INDI_POS_DLY` 1 sample, `MC_INDI_POS_TB` 0.3 s.
New: `MC_INDI_RPM_FRZ_T` 0.5 s (frozen window, was `CA_RPM_FRZ_T`), `MC_INDI_XY_VMAX` and `MC_INDI_Z_VMAX_UP/DN`, `MC_INDI_TILT_MAX` (deg), `MC_INDI_THR_MIN`, `MC_INDI_THR_HOVER`: **Choice** own limit params (defaults = stock `MPC_XY_VEL_MAX` 12, `MPC_Z_VEL_MAX_UP` 3, `MPC_Z_VEL_MAX_DN` 1.5, `MPC_TILTMAX_AIR` 45 deg, `MPC_THR_MIN` 0.12, `MPC_THR_HOVER` 0.5; values UNVERIFIED against `main`); alternative: read the `MPC_*` params read-only (fewer params, but a PID tune then moves INDI limits, violating the rule). Z position and velocity gains: `MC_INDI_Z_P` 1.0 1/s and `MC_INDI_Z_VP` 4.0 1/s (new, defaults = `MPC_Z_P`, `MPC_Z_VEL_P_ACC`; UNVERIFIED).
Dropped (item 8): `MC_INDI_INC_MAX` stays; `MC_INDI_SP_TO`, `MC_INDI_LND_SLEW`, `*_INJ_*`, `*_PINJ_*`, `MC_INDI_POS_EN`.
Read only (shared vehicle config, not tuned by INDI): `CA_ROTOR*` (geometry, `CA_ROTOR_KM`), `CA_ROTOR_W_MAX` (rad/s at u = 1), `CA_AIRFRAME`, `IMU_GYRO_CUTOFF`/`IMU_DGYRO_CUTOFF` (not read: INDI filters use `MC_INDI_*`; UNVERIFIED what the old module did). `MC_INDI_EN` default 0: the module is inert and the mode not registered unless enabled (Choice: register only when enabled, as `MC_NN_EN`).

## F. Reused and removed

| Item | Fate |
|---|---|
| `src/lib/indi_rate_control`, `src/lib/indi_accel_control` (+ tests) | reused unchanged (check: `setMeasuredTorque` interface kept; `kMaxBlend` etc. unchanged) |
| `MeasuredRotorControl` (pre-refactor) | moved into `mc_indi_control`, de-coupled from `ControlAllocator`, tests moved |
| `IndiErpmArmingCheck` | logic reused in the arming-check reply, rewritten for the mode reply |
| `IndiMeasuredTorqueGate`, `IndiEscThrust` | reused if the allocator needs them (UNVERIFIED), else dropped |
| `FailsafeSetpoint`, `SetpointExtrapolation` | dropped: hold position at entry replaces them |
| `RateSetpointWatchdog`, `TorqueStampTracker`, `IndiRateSetpointSource`, `IndiRateFeedforwardGate`, `indi_rate_feedforward` topic | dropped (item 8) |
| `IndiInjection*`, `IndiPosInjection*`, `*_INJ_*`, `*_PINJ_*` | dropped (sysid) |
| `IndiAccelStage` (refactor), `IndiStageMode`, `EkfResetDetect`, `multicopter_indi_params.yaml`, `CA_ROTOR_W_MAX` / `CA_RPM_FRZ_T` allocator additions, `actuator_torque_measured` extensions | dropped from the new branches; stay on `feat/indi-flight` |
| `mc_indi_rate_control`, `mc_indi_pos_control` | dropped (history only) |
| Stock `PositionControl`, `AttitudeControl`, `ActuatorEffectivenessMultirotor` | linked unchanged (zero diff). Risk: these libs are built only if `mc_pos_control`, `mc_att_control`, `control_allocator` are in the board (true for every board that has mc modules); UNVERIFIED that the CMake link target is exported without their module being enabled |
| `msg/IndiPosStatus`, `IndiRateStatus` | replaced by one `IndiControlStatus.msg` (allocator valid, saturation scales, u_meas, tau_meas, mode state) |

## G. Branch split and packaging

`pr/indi-sim` (from `main`), one concern per commit. On this branch the sim-side files are:
`src/modules/simulation/gz_bridge/{GZBridge,GZMixingInterfaceESC}.{cpp,hpp}`, `module.yaml` (`SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_POL`, `_DRP`, `_LAT`, `_LOSS`, `_FRZ`, `SIM_GZ_DLY_ACT`, `_DLY_IMU`, `SIM_GZ_GPS_DLY`, `SIM_GZ_THR_SC`, `SIM_GZ_SEED`, `SIM_GZ_IMU_NSC`, `SIM_GZ_VIB_ACC/GYR/RPM/NB`),
`GZBridgeTest.cpp`, `server.config` (adds `dynamic_pose_hertz` 10000, for `SimGroundTruth`; affects every gz user: keep only if the campaign needs ground truth at step rate, say why in the commit), `msg/SimGroundTruth.msg`, `msg/SimScheduleApplied.msg`,
`src/modules/simulation/sim_scenario_player/*` (new module) with the `rcS` hook (`ROMFS/px4fmu_common/init.d-posix/rcS`, 6 lines), board lines (`CONFIG_MODULES_SIMULATION_SIM_SCENARIO_PLAYER=y` goes to the `px4_sitl_indi` variant, not `sitl/default.px4board`).
Needed by the new campaigns (mark when the campaign list is fixed): rpm/eRPM telemetry (`SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_*`): needed (mode entry requires rpm; frozen/dropout tests). `SimGroundTruth`: needed for G3/G5-style truth metrics. `sim_scenario_player` with `anchor nav_state=N` and `sp/pva` rows: needed (activates the mode, plays trajectory_setpoint); the `att`, `takeoff`, `land` rows only if the old tests are replayed: keep `takeoff` (stock take-off before the INDI switch), drop `att` (UNVERIFIED). `SIM_GZ_DLY_*`, `SIM_GZ_VIB_*`, `SIM_GZ_IMU_NSC`, `SIM_GZ_THR_SC`, `SIM_GZ_SEED`: only those a new campaign uses; the rest dropped. Injectors named in the directive are the `SIM_GZ_*` fault parameters (not the sysid `*_INJ_*`, removed by item 8). `4040_gz_quad5in` airframe (with `CA_ROTOR_W_MAX 2700`, `MC_INDI_ACT_TC 0.033`) goes to `pr/indi-sim` only if a campaign uses it.
Can the two be reviewed apart: yes. `pr/indi-sim` touches only `src/modules/simulation`, `msg/Sim*`, `rcS`; `pr/indi-control` touches only its own module, two libs, `msg/IndiControlStatus.msg`, `rc.mc_apps`, board variant, logger, docs. The only link is the campaigns (run on the stack) and the rpm telemetry (the control module needs rpm; hardware has it, so no code dependency). Decision: two stacked PRs, no single PR needed.
Packaging as `mc_raptor`: `boards/px4/sitl/indi.px4board` (copy of `raptor.px4board` with `CONFIG_MODULES_MC_INDI_CONTROL=y` and the scenario player; target `px4_sitl_indi`; `default.px4board` unchanged), `rc.mc_apps`: `if param compare -s MC_INDI_EN 1 ... mc_indi_control start` next to `MC_NN_EN` and `MC_RAPTOR_ENABLE`. Logging: `indi_control_status` in `LoggedTopics::add_debug_topics()` (`src/modules/logger/logged_topics.cpp`, one `add_optional_topic` line: the only stock-file edit, not a control module; flag it to the owner). Docs: `docs/en/advanced/mc_indi_control.md` plus a `docs/en/SUMMARY.md` entry, experimental badge.

## H. Gate amendment proposal

TODO (next session)

## I. Open points and risks

1. UNVERIFIED: the external-mode path with `can_arm_and_run = false` blocks only entering the mode (read in `externalChecks.cpp`, not flown or run in SITL).
2. UNVERIFIED: stock `PositionControl` entry seeding (integrator, thrust) through its public API; fallback in D.
3. UNVERIFIED: that `PositionControl`, `AttitudeControl`, `VehicleActuatorEffectiveness` link from a third module (CMake target visibility), and that the effectiveness class can be instantiated outside `control_allocator` (it is a `ModuleParams` class, expected to work).
4. Without `control_allocator` publishing, `actuator_motors` is published by this module alone; no `actuator_servos`, no `vehicle_torque_setpoint` consumers during the mode (logs, `failure_detector` motor checks that use `actuator_motors` keep working; `esc_status` based checks UNVERIFIED).
5. The commander failsafe leaves the mode only if the failsafe state machine switches `nav_state`; a motor failure inside the mode is not handled by the module (no handled-failure allocation; spec: quad X, no PID fallback).
6. Parameter defaults for limits (`MC_INDI_*_VMAX`, tilt, thrust) are new; the numeric stock defaults quoted in E are from memory, UNVERIFIED.
7. `IndiRateLoop` omega_dot source (filtered gyro derivative inside `IndiRateControl`) assumed as in the old module; UNVERIFIED that no `vehicle_angular_acceleration` input is needed.
8. Geometry validity thresholds (det(B), sign pattern) are not fixed yet; to be set with the allocator test.
