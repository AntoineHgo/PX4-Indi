# INDI angular-rate and acceleration control for multicopters (owner review)

## Summary

This branch adds an Incremental Nonlinear Dynamic Inversion (INDI) angular-rate controller
(`mc_indi_rate_control`, library `src/lib/indi_rate_control`) and an INDI linear-acceleration outer loop
(`mc_indi_pos_control`, library `src/lib/indi_accel_control`). Each is selected by a parameter (`MC_INDI_EN`,
`MC_INDI_POS_EN`, both default 0) in `rc.mc_apps`. The stock PID stack (`mc_rate_control`, `mc_pos_control`) is not
modified and remains the default. The rate loop uses ESC rpm telemetry to compute the torque the motors actually
produce. The outer loop turns trajectory setpoints into an attitude and thrust setpoint through an acceleration
INDI law with jerk feed-forward. The simulation bridge (`gz_bridge`) gains rotor-speed/eRPM telemetry, ground
truth and fault/delay injectors, and a scenario player drives SITL runs from a schedule file. The work has been
tested in simulation only (see Known limits).

Size: 78 files, about 16000 added lines, of which roughly 40 percent is unit tests.

## What each part does

- `src/lib/indi_rate_control` (`IndiRateControl`): 3-axis INDI law in normalised torque space. Desired angular
  acceleration from the rate error, filtered gyro derivative, actuator lag model, torque increment on top of the
  filtered actuator torque, rate lead on the setpoint, yaw spin-up term (G2). No uORB, no parameters.
- `src/lib/indi_accel_control` (`IndiAccelControl`): outer-loop INDI. `a_c = K_vel (v_sp - v) + a_ref`, thrust
  vector `t_c = t_f + (a_c - a_f)` with vertical-priority saturation, attitude setpoint from the thrust direction and yaw,
  body-rate feed-forward from the jerk reference. Library only, no uORB, no parameters.
- `src/modules/mc_indi_rate_control`: module wrapping the rate library. Runs on `vehicle_angular_velocity`,
  publishes `vehicle_torque_setpoint` (and `indi_rate_status`, `actuator_torque_measured`). Refuses to start if
  another publisher of `vehicle_torque_setpoint` exists.
  Helpers in the module directory:
  - `IndiMeasuredTorque`: measured torque from `esc_status` rpm, using the control allocator's own effectiveness
    matrix, `u = (omega / MC_INDI_W_MAX)^2`; flags stale, offline, implausible or frozen rpm per motor.
  - `IndiErpmArmingCheck`: arming check that refuses arming without fresh rpm on every motor.
  - `RateSetpointWatchdog`: rate setpoint timeout (`MC_INDI_SP_TO`); zeroes rates and holds thrust when stale.
  - `TorqueStampTracker`: detects a foreign publisher of `vehicle_torque_setpoint` by timestamp.
  - `IndiRateFeedforwardGate`: conditions under which `indi_rate_feedforward` is added to the rate setpoint.
  - `IndiRateSetpointSource`: identity of the rate setpoint source; a change restarts the derivative.
  - `IndiInjection`, `IndiInjectionStep`: system-identification excitation on torque or rate setpoint
    (`MC_INDI_INJ_*`, off by default).
- `src/modules/mc_indi_pos_control`: replaces `mc_pos_control` when `MC_INDI_POS_EN=1`. Subscribes to
  `trajectory_setpoint`, `vehicle_local_position`, `vehicle_acceleration`, `vehicle_attitude`, `esc_status`;
  publishes `vehicle_attitude_setpoint`, `vehicle_local_position_setpoint`, `takeoff_status`,
  `indi_rate_feedforward`, `indi_pos_status`. Helpers:
  - `IndiStageMode`: pure logic deciding when the INDI loop is active versus bypass/takeoff ramp/landed.
  - `IndiEscThrust`: mean normalised rotor thrust from `esc_status`.
  - `FailsafeSetpoint`: failsafe trajectory setpoint, tested against the stock rule table.
  - `SetpointExtrapolation`: second-order extrapolation of a held trajectory setpoint between samples.
  - `EkfResetDetect`: detects estimator reset counter changes.
  - `IndiPosInjection`: multisine excitation on one acceleration axis (`MC_INDI_PINJ_*`, off by default).
- `src/modules/simulation/gz_bridge` (modified): simulated ESC rpm/eRPM telemetry, fault and delay injectors,
  `sim_ground_truth`; see parameters below.
- `src/modules/simulation/sim_scenario_player` (new, SITL only): plays arm, mode and offboard setpoint rows from
  `sim_schedule.txt` in simulation time; publishes `sim_schedule_applied`.

## Data flow

Rate loop:

```
vehicle_angular_velocity (gyro) --------------------------+
esc_status (rpm) -> IndiMeasuredTorque -> measured torque -+-> IndiRateControl -> torque increment
   (control_allocator_status: allocation matrix)               + filtered torque
vehicle_rates_setpoint (+ indi_rate_feedforward roll/pitch) -+        |
                                                                      v
                                              vehicle_torque_setpoint -> control_allocator
```

The measured torque replaces the actuator model while every rotor of the first effectiveness matrix has a valid
rpm sample (`indi_rate_status.measured_torque_in_use`). `mc_att_control` still produces the rate setpoint.

Outer loop:

```
trajectory_setpoint + vehicle_local_position + vehicle_acceleration + vehicle_attitude
   + esc_status (mean rotor thrust) -> IndiAccelControl -> vehicle_attitude_setpoint (attitude + thrust)
                                                        -> indi_rate_feedforward (omega_ff) -> rate loop
```

`mc_att_control` and the rate loop consume the attitude setpoint as in the stock chain.

Simulation hooks: `gz_bridge` converts Gazebo rotor joint speeds into `esc_status` rpm (`SIM_GZ_ESC_FB`,
`SIM_GZ_ERPM_POL`), applies optional eRPM dropout/latency/loss/freeze, actuator, IMU and GNSS delays, thrust scale,
IMU noise and vibration, and publishes `sim_ground_truth` (one sample per simulation step, deeper queue than the
stock ground-truth topics). `sim_scenario_player` publishes `sim_schedule_applied` for each applied schedule row.
The injection helpers (`IndiInjection`, `IndiPosInjection`) add the identification excitation inside the modules.

## Files in suggested reading order

| File | Why read it |
|---|---|
| `ROMFS/px4fmu_common/init.d/rc.mc_apps` | The only change to stock startup: how the INDI modules are selected |
| `msg/IndiRateStatus.msg`, `IndiPosStatus.msg`, `IndiRateFeedforward.msg`, `ActuatorTorqueMeasured.msg` | Interfaces between modules and what is logged |
| `src/lib/indi_rate_control/indi_rate_control.hpp` | Control law derivation in the header comment |
| `src/lib/indi_rate_control/indi_rate_control.cpp` | Implementation, input rejection, saturation |
| `src/modules/mc_indi_rate_control/IndiMeasuredTorque.hpp/.cpp` | Rpm to torque, validity rules |
| `src/modules/mc_indi_rate_control/McIndiRateControl.cpp` | Module loop, fault handling, publications |
| `src/modules/mc_indi_rate_control/IndiErpmArmingCheck.*` | Arming refusal rules |
| `src/modules/mc_indi_rate_control/mc_indi_rate_control_params.yaml` | Rate loop parameters |
| `src/lib/indi_accel_control/indi_accel_control.hpp/.cpp` | Outer-loop law and saturation |
| `src/modules/mc_indi_pos_control/McIndiPosControl.cpp` | Outer-loop module, setpoint handling, bypass logic |
| `src/modules/mc_indi_pos_control/IndiStageMode.hpp`, `FailsafeSetpoint.hpp` | Mode and failsafe decisions |
| `src/modules/mc_indi_pos_control/mc_indi_pos_control_params.yaml` | Outer loop parameters |
| `ROMFS/.../airframes/4040_gz_quad5in` | Example parameter set for the simulated vehicle |
| `src/modules/simulation/gz_bridge/GZBridge.cpp`, `GZMixingInterfaceESC.cpp`, `module.yaml` | Simulator-side telemetry and injectors |
| `src/modules/simulation/sim_scenario_player/` | SITL scenario schedule player |
| `*Test.cpp`, `indi_rate_control_test.cpp` | Unit tests (largest part of the diff, read last) |

Other touched files: `boards/px4/sitl/default.px4board` (enables the three new modules for SITL only),
`init.d-posix/rcS` (starts the player when `sim_schedule.txt` exists), `msg/CMakeLists.txt`,
`src/lib/CMakeLists.txt`, `src/modules/logger/logged_topics.cpp` (4 lines).

## Parameters added

Rate loop (`mc_indi_rate_control_params.yaml`):

| Name | Meaning | Default |
|---|---|---|
| `MC_INDI_EN` | Use the INDI rate controller | 0 |
| `MC_INDI_W_MAX` | Rotor speed at full thrust (measured torque, arming) | 0 |
| `MC_INDI_G1_R`, `_P`, `_Y` | Roll, pitch, yaw control effectiveness | 1757, 1640, 205 |
| `MC_INDI_G2_Y` | Yaw rotor spin-up term | 27 |
| `MC_INDI_ID_OK` | Physical parameters identified (flag) | 0 |
| `MC_INDI_K_R`, `_P`, `_Y` | Rate bandwidth per axis | 20 |
| `MC_INDI_ACT_TC` | Actuator time constant | 0.05 |
| `MC_INDI_LEAD` | Rate lead scale | 1 |
| `MC_INDI_DELAY` | Actuator model delay | 0 |
| `MC_INDI_ERPM_DLY` | Measured torque delay | 1 |
| `MC_INDI_ERPM_TO` | Measured torque timeout | 0.02 |
| `MC_INDI_ERPM_FRZ` | Frozen rotor speed detection time | 0.5 |
| `MC_INDI_ACT_BLD` | Actuator state blend time constant | 1.0 |
| `MC_INDI_INC_MAX` | Maximum torque increment | 1.0 |
| `MC_INDI_LND_SLEW` | Landed feedback torque slew | 5.0 |
| `MC_INDI_SP_TO` | Rate setpoint timeout | 0.5 |
| `MC_INDI_YAW_CUT` | Yaw feedback low-pass cutoff (0 = off) | 0 |
| `MC_INDI_INJ_AX`, `_AMP`, `_TP`, `_FMIN`, `_FMAX`, `_NP`, `_DLY`, `_PT`, `_AMPR` | Excitation (identification) | axis 0 = off |

Outer loop (`mc_indi_pos_control_params.yaml`):

| Name | Meaning | Default |
|---|---|---|
| `MC_INDI_POS_EN` | Start `mc_indi_pos_control` instead of `mc_pos_control` | 0 |
| `MC_INDI_POS_LPF` | Acceleration and thrust filter cut-off | 10.0 |
| `MC_INDI_POS_DLY` | Measured thrust delay | 1 |
| `MC_INDI_POS_TB` | Collective blend time constant | 0.3 |
| `MC_INDI_XY_P` | Horizontal position gain | 1.2 |
| `MC_INDI_XY_VP` | Horizontal velocity P gain | 2.4 |
| `MC_INDI_PINJ_AX`, `_AMP`, `_TP`, `_FLO`, `_FHI`, `_NP`, `_PT`, `_DLY` | Excitation (identification) | axis 0 = off |

Simulation (`gz_bridge/module.yaml`, SITL only): `SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_POL`, `SIM_GZ_ERPM_DRP`,
`SIM_GZ_ERPM_LAT`, `SIM_GZ_ERPM_LOSS`, `SIM_GZ_ERPM_FRZ`, `SIM_GZ_DLY_ACT`, `SIM_GZ_DLY_IMU`, `SIM_GZ_GPS_DLY`,
`SIM_GZ_THR_SC`, `SIM_GZ_SEED`, `SIM_GZ_IMU_NSC`, `SIM_GZ_VIB_ACC`, `SIM_GZ_VIB_GYR`, `SIM_GZ_VIB_RPM`.

uORB messages added: `ActuatorTorqueMeasured`, `IndiRateStatus`, `IndiPosStatus`, `IndiRateFeedforward`,
`SimGroundTruth` (simulation only), `SimScheduleApplied` (simulation only).

## Build and fly in SITL

```
make px4_sitl gz_quad5in
```

The airframe is `ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in` (model `quad5in`, which is not in
PX4-gazebo-models: set `PX4_GZ_MODELS` to a directory that contains it).

Enabling, as the code shows:

- `rc.mc_apps` starts `mc_indi_rate_control` when `MC_INDI_EN` is 1, otherwise `mc_rate_control`.
- It starts `mc_indi_pos_control` when `MC_INDI_POS_EN` is 1, otherwise `mc_pos_control`. There is no fallback
  if the INDI module fails to start.
- `MC_INDI_EN` and `MC_INDI_POS_EN` are the only selectors. `MC_RATE_CTL_TYPE` does not appear in this
  diff. The airframe file does not set `MC_INDI_EN` or `MC_INDI_POS_EN`, so the default SITL run uses the PID
  stack until they are set (for example `param set MC_INDI_EN 1` and a reboot, since `rc.mc_apps` reads it at
  startup).
- `4040_gz_quad5in` sets `MC_INDI_W_MAX 2700`, `MC_INDI_ACT_TC 0.033`, rotor geometry (`CA_ROTOR*`) and
  `SIM_GZ_ESC_FB 2` so that eRPM telemetry is available.
- `mc_autotune_attitude_control` is not started when `MC_INDI_EN` is 1.

## Known limits

- Robustness campaign (G3) NOT PASSED: a 2 Hz pitch oscillation on one draw, and loss of control under rotor
  saturation with a weak motor on another (report section 4.1).
- Defaults and tuning method (G6) NOT PASSED; depends on G3 (report section 4.2).
- Simulation only: no real flight and no hardware ESC telemetry test.
- Arming is refused without fresh rpm on every motor, and when `MC_INDI_W_MAX` is 0 or the rotor geometry is
  not set (measured torque not enabled).
- The INDI rate loop and outer loop have no PID fallback in flight when enabled.
- Autotune is disabled while INDI is selected.
