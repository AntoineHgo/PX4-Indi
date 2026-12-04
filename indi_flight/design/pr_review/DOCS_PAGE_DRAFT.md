<!-- Suggested path: docs/en/flight_modes_mc/indi.md. Source commit: ff3a6ebb3e (pr/indi-control). Add to docs/en/SUMMARY.md next to the other multicopter flight modes. -->

# INDI Flight Mode (Multicopter)

<Badge type="info" text="Multicopter" /> <Badge type="warning" text="Experimental" />

::: warning
This is an experimental module.
It has only been validated in simulation so far.
Use at your own risk, and do not fly it on hardware before reading [Limitations](#limitations).
:::

The INDI flight mode controls a quadrotor with an Incremental Nonlinear Dynamic Inversion (INDI) controller.
It is a self-contained mode, implemented by the `mc_indi_control` module, that runs alongside the stock multicopter controllers and takes over only while the mode is selected in flight.

## Overview

INDI depends less on a vehicle model than a conventional controller.
Instead of computing the control output from a model of the whole vehicle, it computes only the _change_ in control output needed to move from the currently measured acceleration to the demanded one.
Anything that is already present in the measurement, such as drag, small imbalances or a thrust offset, does not have to be modelled.
Only the control effectiveness, the response of the vehicle to a unit change in the actuators, has to be known.

To know what the actuators are actually producing, the mode uses the measured rotor speed of each motor, reported by the ESCs, instead of assuming that the motors followed the commands.
The rotor speeds are converted into a measured torque and a measured collective thrust, and these are used together with the angular acceleration and the linear acceleration of the vehicle.

The mode contains its own position, attitude and rate loops and its own control allocator for a quadrotor in X configuration.
It does not use the stock position, attitude or rate controllers, and it does not change their parameters.
While the mode is active it publishes the motor commands (`actuator_motors`) directly, and the stock controllers and the control allocator do not.

Use the mode if you want to evaluate or develop INDI control on a multicopter that already has rotor-speed telemetry.
It is not a replacement for the stock flight modes: take-off, landing and all other modes use the stock controllers.

## Requirements

- A quadrotor with the motors in X configuration, described in the actuator geometry (`CA_ROTOR*` parameters, see [Actuators Configuration](../config/actuators.md)).
  Other geometries are not supported, and the mode cannot be entered with them.
- Rotor-speed (rpm) telemetry from **every** motor, for example bidirectional DShot eRPM.
  The mode is not available if the rpm of any motor is missing, stale, or frozen (it does not change while the motor command changes, see [MC_INDI_FRZ_T](../advanced_config/parameter_reference.md#MC_INDI_FRZ_T)).
- [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) set to the rotor speed at full motor command.
  The default `0` means "not set", and the mode cannot be entered.
- [THR_MDL_FAC](../advanced_config/parameter_reference.md#THR_MDL_FAC) matching the propulsion.
  It has to be in the range (0, 1]; use `1` for an rpm-linear motor command with thrust proportional to the square of the rotor speed.
- A source of `trajectory_setpoint` messages while the mode is active (see [Setpoints](#setpoints)).
- A position estimate (local position and altitude), because the mode controls position.
- <!-- TODO: state the minimum gyro / controller loop rate; the module runs on every vehicle_angular_velocity update and clamps its time step, but no rate requirement was confirmed in the code. -->

## Enabling the Mode

1. Build firmware that includes the module.
   The module is off by default (`CONFIG_MODULES_MC_INDI_CONTROL`), and is not part of `px4_sitl_default`.
   For simulation use the `px4_sitl_indi` target:

   ```sh
   make px4_sitl_indi gz_x500
   ```

   <!-- TODO: confirm the exact make command and simulation model. The px4_sitl_indi board variant, with CONFIG_MODULES_MC_INDI_CONTROL=y, is not yet on the pr/indi-control commit ff3a6ebb3e. It is planned in the packaging step. -->

   For other boards enable `CONFIG_MODULES_MC_INDI_CONTROL` in the board configuration (for example with `make <target> boardconfig`).
   It requires `CONFIG_MODULES_MC_POS_CONTROL`, `CONFIG_MODULES_MC_ATT_CONTROL` and `CONFIG_MODULES_CONTROL_ALLOCATOR`.
1. Set [MC_INDI_EN](../advanced_config/parameter_reference.md#MC_INDI_EN) to `1` and reboot.
   <!-- TODO: the start line in rc.mc_apps (`mc_indi_control start` when MC_INDI_EN is 1) is not yet on commit ff3a6ebb3e. Confirm after the packaging step. -->
1. Set [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) and [identify G1 and G2](#identifying-the-control-effectiveness) for your vehicle.
1. Check that rpm telemetry is available on every motor (for example with `listener esc_status`).

The module registers an external flight mode named **INDI** with the commander.
The mode appears in the list of flight modes of ground stations that support external modes, and can be selected like any other mode.
<!-- TODO: confirm which ground station versions list the mode, and whether it can be bound to an RC mode-switch channel (external modes are normally selected through a ground station or MAVLink command). -->

If the mode is not available, the module sends a warning "INDI control: mode not available" with a reason code:

| Code | Reason |
| --- | --- |
| 1 | Parameters invalid (`MC_INDI_W_MAX` is 0, `THR_MDL_FAC` outside (0, 1], or an invalid INDI gain configuration) |
| 2 | Geometry not supported (not a quadrotor in X configuration) |
| 3 | Rotor speed missing, stale or frozen on at least one motor |
| 4 | Vehicle is landed or in ground contact |
| 5 | Angular velocity data stale |

## Behaviour

### Entry

- The mode is **entered in flight only**.
  It cannot be selected while the vehicle is landed or in ground contact.
  Take off with a stock mode (for example Takeoff or Position), then switch to INDI.
  Landing is also done with a stock mode.
- Entry is bumpless.
  All controller states are initialised from the measured vehicle state at the moment the mode becomes active, and the setpoint is the vehicle's current position and yaw until a trajectory setpoint arrives.
- The mode publishes motor commands only while it is the active mode and the commander has switched the vehicle to direct actuator control.
  The stock multicopter controllers and the control allocator stop publishing motor commands during that time.

### Setpoints

The mode follows the `trajectory_setpoint` topic (position, velocity, acceleration, yaw and yaw rate).
The topic has to be published by an external source, for example a companion computer or ROS 2 application, because no stock flight mode publishes it for an external mode.

If no trajectory setpoint newer than 200 ms is available (none received yet, or the publisher stopped), the mode holds the position and yaw at the point where the setpoint became stale.
When fresh setpoints arrive again, the mode follows them.

### Rotor-speed loss

A short loss of rotor-speed measurement (less than 100 ms) while the mode is active is bridged by an actuator model.
A longer loss makes the mode unavailable (reason code 3), and the commander leaves the mode according to its failsafe configuration.

### Leaving the mode

The mode ends when you select another flight mode, or when a failsafe changes the active mode.
Control then returns to the stock mode that was selected, and the stock controllers and control allocator publish the motor commands again.
<!-- TODO: confirm which failsafe action (return, land, hold) the commander applies when an external mode becomes unavailable in flight, and whether the mode can be assigned a failsafe fallback. -->

## Identifying the Control Effectiveness

The control effectiveness parameters tell the controller how strongly the vehicle accelerates for a unit change in normalised torque.
The defaults of [MC_INDI_G1_R](../advanced_config/parameter_reference.md#MC_INDI_G1_R), [MC_INDI_G1_P](../advanced_config/parameter_reference.md#MC_INDI_G1_P), [MC_INDI_G1_Y](../advanced_config/parameter_reference.md#MC_INDI_G1_Y) and [MC_INDI_G2_Y](../advanced_config/parameter_reference.md#MC_INDI_G2_Y) are the values of the simulated 5-inch quadrotor.
They are not a substitute for values that match your vehicle.

| Parameter | Meaning |
| --- | --- |
| `MC_INDI_G1_R`, `MC_INDI_G1_P`, `MC_INDI_G1_Y` | Angular acceleration (rad/s^2) per unit of normalised roll, pitch and yaw torque |
| `MC_INDI_G2_Y` | Yaw rotor spin-up term (rad/s): yaw angular acceleration from the rotor inertia reaction per unit of normalised torque rate |
| `MC_INDI_W_MAX` | Rotor speed (rad/s) at full motor command |
| `MC_INDI_ACT_TC` | Actuator (motor) time constant (s) |

<!-- TODO: the identification procedure and tooling for a user's own airframe are not documented or confirmed. The text below is the general approach and must be checked against a real procedure. -->

Approach:

1. Fly the vehicle in a stock mode and log the angular velocity, the motor commands and the ESC rpm (`esc_status`).
1. Apply small roll, pitch and yaw rate steps (or use the logged response of a normal flight with enough excitation), and compute the angular acceleration from the angular velocity.
1. Fit the angular acceleration against the normalised torque (computed from the motor commands with the allocation of your geometry).
   The slope is `MC_INDI_G1_R`, `MC_INDI_G1_P` and `MC_INDI_G1_Y` for the three axes.
1. The yaw spin-up term `MC_INDI_G2_Y` is the extra yaw acceleration caused by the change of rotor speed, per unit of normalised torque rate.
   If you cannot identify it, set it to `0` (this disables it).
1. Determine `MC_INDI_W_MAX` from the maximum rotor speed reported by the ESCs at full motor command, and the motor time constant `MC_INDI_ACT_TC` from the response of the rpm to a step in the motor command.

If you are unsure of a value, round the actuator time constant up.
An over-estimate of up to twice the true motor time constant keeps the stability margins, an under-estimate does not.
Under-estimating `MC_INDI_G2_Y` is benign, over-estimating it is the weak side of the margin.
The rate bandwidth defaults (`MC_INDI_K_R`, `MC_INDI_K_P`, `MC_INDI_K_Y`) are conservative, and can be raised after the G1 values are identified.

## Parameters

The parameters are defined in the module and listed in the [Parameter Reference](../advanced_config/parameter_reference.md#multicopter-indi-control).
The G1 and G2 defaults are those of the simulated 5-inch quadrotor.

### Mode and rotor speed

| Parameter | Meaning | Default |
| --- | --- | --- |
| [MC_INDI_EN](../advanced_config/parameter_reference.md#MC_INDI_EN) | Start the INDI flight mode module. Start mc_indi_control on boot. The module registers the flight mode "INDI" and publishes the motors only while that mode is active. Needs rpm telemetry from every motor, MC_INDI_W_MAX, and a quadrotor in X configuration. | 0 |
| [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) | Rotor speed at full motor command. Rotor speed at an actuator_motors command of 1, used to turn the ESC rpm into the measured motor state. 0 means not set: the mode cannot be entered. THR_MDL_FAC has to match the propulsion (1 for an rpm linear command with thrust proportional to the square of the speed). | 0.0 rad/s |
| [MC_INDI_FRZ_T](../advanced_config/parameter_reference.md#MC_INDI_FRZ_T) | Frozen rpm detection time. Time during which an rpm that does not change at all, while the motor command varies, marks the telemetry of that motor as frozen. The measurement is then not used and the mode cannot be entered. | 0.5 s |

### Control effectiveness (identify for your vehicle)

| Parameter | Meaning | Default |
| --- | --- | --- |
| [MC_INDI_G1_R](../advanced_config/parameter_reference.md#MC_INDI_G1_R) | INDI roll control effectiveness. Roll angular acceleration per unit of normalised torque. The default is that of the simulated 5-inch quadrotor, identify the value for the vehicle. | 1757.0 rad/s^2 |
| [MC_INDI_G1_P](../advanced_config/parameter_reference.md#MC_INDI_G1_P) | INDI pitch control effectiveness. Pitch angular acceleration per unit of normalised torque. The default is that of the simulated 5-inch quadrotor, identify the value for the vehicle. | 1640.0 rad/s^2 |
| [MC_INDI_G1_Y](../advanced_config/parameter_reference.md#MC_INDI_G1_Y) | INDI yaw control effectiveness. Yaw angular acceleration per unit of normalised torque. The default is that of the simulated 5-inch quadrotor, identify the value for the vehicle. | 205.0 rad/s^2 |
| [MC_INDI_G2_Y](../advanced_config/parameter_reference.md#MC_INDI_G2_Y) | INDI yaw rotor spin-up term. Yaw angular acceleration from the rotor inertia reaction per unit of normalised torque rate. Together with MC_INDI_G1_Y it sets a first order low pass on the yaw torque increment with time constant MC_INDI_G2_Y / MC_INDI_G1_Y and unchanged steady state gain. Set to 0 to disable. The default is that of the simulated 5-inch quadrotor. | 27.0 rad/s |

### Rate loop

| Parameter | Meaning | Default |
| --- | --- | --- |
| [MC_INDI_K_R](../advanced_config/parameter_reference.md#MC_INDI_K_R) | INDI roll rate bandwidth. Bandwidth of the closed loop roll rate tracking. The conservative default suits an unidentified vehicle; raise it after identifying MC_INDI_G1_R. | 10.0 rad/s |
| [MC_INDI_K_P](../advanced_config/parameter_reference.md#MC_INDI_K_P) | INDI pitch rate bandwidth. Bandwidth of the closed loop pitch rate tracking. The conservative default suits an unidentified vehicle; raise it after identifying MC_INDI_G1_P. | 10.0 rad/s |
| [MC_INDI_K_Y](../advanced_config/parameter_reference.md#MC_INDI_K_Y) | INDI yaw rate bandwidth. Bandwidth of the closed loop yaw rate tracking. The conservative default suits an unidentified vehicle; raise it after identifying MC_INDI_G1_Y. | 10.0 rad/s |
| [MC_INDI_ACT_TC](../advanced_config/parameter_reference.md#MC_INDI_ACT_TC) | INDI actuator time constant. Time constant of the first order actuator model, used while the measured motor state is not valid, and by the rate lead (MC_INDI_LEAD). When unsure, round up. | 0.05 s |
| [MC_INDI_ACT_BLD](../advanced_config/parameter_reference.md#MC_INDI_ACT_BLD) | INDI actuator state blend time constant. Time constant of the complementary blend between the measured (high frequency) and the modelled (low frequency) actuator torque. It restores the integral action of the model state against a steady gap between command and output. Set to 0 to use the measured torque only. | 1.0 s |
| [MC_INDI_LEAD](../advanced_config/parameter_reference.md#MC_INDI_LEAD) | INDI rate lead scale. Scales the rate prediction lead that cancels the actuator lag. The lead adds up to a factor 2 of this scale times the rate gain times MC_INDI_ACT_TC to the angular acceleration feedback gain. Set to 0 to disable. Raises motor command noise. | 1.0 |
| [MC_INDI_DELAY](../advanced_config/parameter_reference.md#MC_INDI_DELAY) | INDI actuator model delay. Pure delay of the actuator model in controller cycles. | 0 |
| [MC_INDI_ERPM_DLY](../advanced_config/parameter_reference.md#MC_INDI_ERPM_DLY) | INDI measured torque delay. Pure delay applied to the torque measured from the ESC rpm, in controller cycles, to match its latency to that of the filtered angular acceleration. | 1 |
| [MC_INDI_INC_MAX](../advanced_config/parameter_reference.md#MC_INDI_INC_MAX) | INDI maximum torque increment. Limit of the torque increment per cycle and axis, in normalised torque. The output stays limited to [-1, 1]. | 1.0 |
| [MC_INDI_YAW_CUT](../advanced_config/parameter_reference.md#MC_INDI_YAW_CUT) | INDI yaw feedback low-pass cutoff. Extra low-pass on the yaw angular acceleration and torque feedback, and on the yaw rate error used in the desired angular acceleration. Set to 0 to disable. | 0.0 Hz |

### Attitude loop

| Parameter | Meaning | Default |
| --- | --- | --- |
| [MC_INDI_ROLL_P](../advanced_config/parameter_reference.md#MC_INDI_ROLL_P) | INDI roll attitude P gain. Roll rate setpoint per unit of roll angle error, as MC_ROLL_P of the PID attitude controller (which the mode does not use). | 6.5 1/s |
| [MC_INDI_PITCH_P](../advanced_config/parameter_reference.md#MC_INDI_PITCH_P) | INDI pitch attitude P gain. Pitch rate setpoint per unit of pitch angle error, as MC_PITCH_P of the PID attitude controller (which the mode does not use). | 6.5 1/s |
| [MC_INDI_YAW_P](../advanced_config/parameter_reference.md#MC_INDI_YAW_P) | INDI yaw attitude P gain. Yaw rate setpoint per unit of yaw angle error, as MC_YAW_P of the PID attitude controller (which the mode does not use). | 2.8 1/s |
| [MC_INDI_YAW_WT](../advanced_config/parameter_reference.md#MC_INDI_YAW_WT) | INDI yaw weight. Priority of the yaw error against roll and pitch in the attitude loop, as MC_YAW_WEIGHT of the PID attitude controller (which the mode does not use). | 0.4 |

### Position loop

| Parameter | Meaning | Default |
| --- | --- | --- |
| [MC_INDI_XY_P](../advanced_config/parameter_reference.md#MC_INDI_XY_P) | INDI horizontal position gain. Velocity setpoint per unit of horizontal position error. | 1.2 1/s |
| [MC_INDI_XY_VP](../advanced_config/parameter_reference.md#MC_INDI_XY_VP) | INDI horizontal velocity P gain. Acceleration setpoint per unit of horizontal velocity error. | 2.4 1/s |
| [MC_INDI_Z_P](../advanced_config/parameter_reference.md#MC_INDI_Z_P) | INDI vertical position gain. Velocity setpoint per unit of vertical position error. | 1.0 1/s |
| [MC_INDI_Z_VP](../advanced_config/parameter_reference.md#MC_INDI_Z_VP) | INDI vertical velocity P gain. Acceleration setpoint per unit of vertical velocity error. | 4.0 1/s |
| [MC_INDI_XY_VMAX](../advanced_config/parameter_reference.md#MC_INDI_XY_VMAX) | INDI maximum horizontal velocity. Limit of the horizontal velocity setpoint of the position loop. | 12.0 m/s |
| [MC_INDI_VMAX_UP](../advanced_config/parameter_reference.md#MC_INDI_VMAX_UP) | INDI maximum ascent velocity. Limit of the upward velocity setpoint of the position loop. | 3.0 m/s |
| [MC_INDI_VMAX_DN](../advanced_config/parameter_reference.md#MC_INDI_VMAX_DN) | INDI maximum descent velocity. Limit of the downward velocity setpoint of the position loop. | 1.5 m/s |
| [MC_INDI_TILT_MAX](../advanced_config/parameter_reference.md#MC_INDI_TILT_MAX) | INDI maximum tilt. Maximum angle between the thrust vector and the vertical. | 45.0 deg |
| [MC_INDI_THR_MIN](../advanced_config/parameter_reference.md#MC_INDI_THR_MIN) | INDI minimum collective thrust. Minimum normalised collective thrust in the mode. Has to be below MC_INDI_THR_HOV. | 0.12 |
| [MC_INDI_THR_HOV](../advanced_config/parameter_reference.md#MC_INDI_THR_HOV) | INDI hover thrust. Normalised collective thrust that balances gravity at level attitude. Converts the measured acceleration to thrust. | 0.5 |
| [MC_INDI_POS_LPF](../advanced_config/parameter_reference.md#MC_INDI_POS_LPF) | INDI acceleration and thrust filter cutoff. Cutoff of the identical second order low-pass filters on the accelerometer and on the measured mean rotor thrust. Set to 0 to disable both. | 10.0 Hz |
| [MC_INDI_POS_DLY](../advanced_config/parameter_reference.md#MC_INDI_POS_DLY) | INDI measured thrust delay. Delay of the mean rotor thrust from the ESC rpm in position loop cycles, to match its latency to that of the accelerometer. | 1 |
| [MC_INDI_POS_TB](../advanced_config/parameter_reference.md#MC_INDI_POS_TB) | INDI collective blend time constant. Time constant of the blend that restores the thrust model at low frequency, so that a thrust gap (weak motor, battery sag) is removed. Set to 0 to disable. | 0.3 s |

## Logging

The module publishes the `indi_control_status` topic (message `IndiControlStatus`) at up to 100 Hz while the mode is active.
It contains whether the mode is active and publishing, whether the setpoint is being held, the allocator state, the stale and frozen rpm masks (`motor_rpm_stale_mask`, `motor_rpm_frozen_mask`), the measured and commanded motor state (`motor_measured`, `motor_command`), the measured torque and collective thrust, the torque and thrust increments, the priority scales (`thrust_scale`, `yaw_scale`, `roll_pitch_scale`) and the saturation flags (`saturated`, `thrust_unachieved`).

<!-- TODO: the topic is not yet in the logger (src/modules/logger/logged_topics.cpp); the packaging step adds it, probably to the debug profile. State here how to enable it (SDLOG_PROFILE) once confirmed. -->
<!-- TODO: confirm the publication rate (kStatusInterval is 10 ms in the code, i.e. 100 Hz). -->

The inputs `trajectory_setpoint`, `esc_status`, `actuator_motors`, `vehicle_angular_velocity` and `vehicle_acceleration` are logged by the default profiles.
<!-- TODO: verify that esc_status and trajectory_setpoint are in the default logger profile. -->

## Limitations

- Quadrotor in X configuration only.
  Other quadrotor geometries, hexarotors, octorotors, VTOL and fixed-wing vehicles are not supported.
- Experimental.
  The mode has only been validated in simulation (Gazebo with simulated ESC rpm feedback).
  It has not been flown on hardware.
- Rotor-speed telemetry from every motor is mandatory.
- The mode is entered in flight only.
  It does not take off or land by itself, and it does not use the stock take-off and landing logic.
- The mode needs an external source of `trajectory_setpoint`, otherwise it only holds position.
- Default controller gains and the G1 and G2 defaults are for a 5-inch quadrotor; identify them for other vehicles.
- The mode does not run the PID autotune, and its parameters are separate from the stock PID parameters.

## See Also

- [RAPTOR](../neural_networks/raptor.md): another experimental external flight mode.
- [Actuators Configuration](../config/actuators.md)
