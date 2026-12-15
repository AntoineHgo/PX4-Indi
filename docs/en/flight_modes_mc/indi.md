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
- Rotor-speed (rpm) telemetry from every motor, for example bidirectional DShot eRPM.
  The mode is not available if the rpm of any motor is missing, stale, or frozen (it does not change while the motor command changes, see [MC_INDI_FRZ_T](../advanced_config/parameter_reference.md#MC_INDI_FRZ_T)).
- [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) set to the rotor speed at full motor command.
  The default `0` means "not set", and the mode cannot be entered.
- [THR_MDL_FAC](../advanced_config/parameter_reference.md#THR_MDL_FAC) matching the propulsion (1 for an rpm linear motor command with thrust proportional to the square of the rotor speed).
  It has to be in the range (0, 1]; use `1` for an rpm-linear motor command with thrust proportional to the square of the rotor speed.
- A source of `trajectory_setpoint` messages while the mode is active (see [Setpoints](#setpoints)).
- A position estimate (local position and altitude), because the mode controls position.
- Angular velocity data with a sample interval between 0.125 ms and 20 ms (50 Hz to 8 kHz).
  The mode runs on every angular velocity update, and reports reason code 5 if no sample arrives for 100 ms.
  While the mode is not active the module only answers the commander, and runs at most every 10 ms.

## Enabling the Mode

1. Build firmware that includes the module.
   The module is off by default (`CONFIG_MODULES_MC_INDI_CONTROL`), and is not part of `px4_sitl_default`.
   For simulation use the `px4_sitl_indi` target, which enables the module on top of the SITL configuration:

   ```sh
   make px4_sitl_indi gz_x500
   ```

   The simulated vehicle has to provide rotor-speed feedback for every motor.

   For other boards enable `CONFIG_MODULES_MC_INDI_CONTROL` in the board configuration (for example with `make <target> boardconfig`).
   It requires `CONFIG_MODULES_MC_POS_CONTROL`, `CONFIG_MODULES_MC_ATT_CONTROL` and `CONFIG_MODULES_CONTROL_ALLOCATOR`.
1. Set [MC_INDI_EN](../advanced_config/parameter_reference.md#MC_INDI_EN) to `1` and reboot.
   The module is then started at boot, in addition to the stock controllers.
1. Set [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) and [identify G1 and G2](#identifying-the-control-effectiveness) for your vehicle.
1. Check that rpm telemetry is available on every motor (for example with `listener esc_status`).

The module registers an external flight mode named INDI with the commander.
The mode appears in the flight mode list of ground stations that support external modes, and can be selected from there.

If the mode is not available, the module reports the warning "INDI control: mode not available" with a reason code to the commander, as part of its arming check reply.
The commander attaches it to the INDI mode, so it does not appear for other modes.
The reason is one of the following:

| Code | Reason |
| --- | --- |
| 1 | Parameters invalid (`MC_INDI_W_MAX` is 0, `THR_MDL_FAC` outside (0, 1], or a rate or position gain configuration that is not finite or not positive, before the first valid one) |
| 2 | Geometry not supported (not a quadrotor in X configuration) |
| 3 | Rotor speed missing, stale or frozen on at least one motor |
| 4 | Vehicle is landed or in ground contact |
| 5 | Angular velocity data stale |
| 6 | Tilt above 20 degrees or body rate above 1 rad/s (checked only when entering) |
| 7 | Attitude, acceleration, position or velocity estimate missing or not valid (checked when entering, and while the mode is active for the position and velocity estimate, see [Position Loss](#position-loss)) |
| 8 | Mode selected but could not start within 100 ms |

## Behaviour

### Entry

- The mode is entered in flight only.
  It requires that arming is not allowed in the mode, so the vehicle cannot be armed while INDI is selected, and the mode is not offered while the vehicle is landed or in ground contact.
  Arm and take off with a stock mode (for example Takeoff or Position), then switch to INDI.
  Landing is also done with a stock mode.
- Entry is refused while the vehicle is tilted by more than 20 degrees from level or rotating faster than 1 rad/s (reason code 6).
  Select the mode again once the vehicle is steady.
- If the mode could not start within 100 ms of being selected, the commander leaves it (reason code 8).
- Re-entering the mode within 10 seconds of leaving it keeps the motor gains and the rate offset that were learned during the previous run, and the horizontal velocity integral (see [Position Loop](#position-loop-behaviour)).
  A longer pause or a disarm starts from the defaults.
- Missing or invalid rpm telemetry only prevents entering the mode (reason code 3), it does not prevent arming.
- Entry is bumpless.
  All controller states are initialised from the measured vehicle state at the moment the mode becomes active, and the setpoint is the vehicle's current position and yaw until a trajectory setpoint arrives.
  The acceleration demand of the position loop starts at the measured acceleration (averaged over the last few tens of milliseconds) and changes by at most [MC_INDI_ENT_JERK](../advanced_config/parameter_reference.md#MC_INDI_ENT_JERK) per second until it has caught up with the demand of the position and velocity controller, so entering at speed does not produce a step in tilt and thrust.
- The mode publishes motor commands only while it is the active mode.
  The stock multicopter controllers and the control allocator do not publish motor commands during that time.

### Setpoints

The mode follows the `trajectory_setpoint` topic (position, velocity, acceleration, yaw and yaw rate).
The topic has to be published by an external source, for example a companion computer or ROS 2 application, because no stock flight mode publishes it for an external mode.

If no trajectory setpoint newer than 200 ms is available (none received yet, or the publisher stopped), the mode holds the position and yaw at the point where the setpoint became stale.
When fresh setpoints arrive again, the mode follows them.

### Rotor-Speed Loss

A motor whose rpm becomes stale, frozen or implausible stops using the measured path at once: the state of that motor is taken from the actuator model, while the other motors stay measured.
When the rpm of that motor is usable again for 50 ms, the measured value is blended in over 100 ms, so there is no step in torque or thrust.
A loss of rotor-speed measurement shorter than 100 ms is bridged this way while the mode is active.
A longer loss makes the mode unavailable (reason code 3).

### Position Loss

If the position or velocity estimate is not valid while the mode is active, the mode keeps the last attitude and thrust setpoint for at most 1 second.
After that it commands level attitude at the current heading with the thrust of [MC_INDI_THR_HOV](../advanced_config/parameter_reference.md#MC_INDI_THR_HOV), and reports reason code 7 so that the commander applies its failsafe.
The mode does not leave itself: the commander selects the failsafe mode.
If valid estimates return before the commander has switched, the mode follows the setpoint again.

### Parameter Changes

The actuator geometry (`CA_*` parameters) and the INDI gains are read when the mode is entered.
A change made while the mode is active takes effect at the next entry.
A rate or position gain set that is not finite or not positive is refused, and the previous gains stay in use (the first set after boot must be valid, reason code 1).
The motor commands are never replaced by an invalid allocation: if the allocation cannot be computed, the commands of the previous cycle are repeated.

### Stopping the Module

`mc_indi_control stop` is refused while the vehicle is armed and the mode is active, and the module keeps running.
Stopping it then would leave the motor outputs frozen until the commander declares the mode unresponsive.

### Position Loop Behaviour

The horizontal velocity error is also integrated and added to the horizontal acceleration setpoint, which removes a steady horizontal offset such as the one caused by wind or a weak motor.
The integral gain is [MC_INDI_XY_VI_Z](../advanced_config/parameter_reference.md#MC_INDI_XY_VI_Z) times [MC_INDI_XY_VP](../advanced_config/parameter_reference.md#MC_INDI_XY_VP).
The acceleration it adds is limited to 2 m/s^2, it is held while the tilt or the thrust is at a limit, and it is cleared when the vehicle is landed.
The default of `MC_INDI_XY_VI_Z` (0.2 rad/s) is a decade below the crossover of the horizontal velocity loop, which is `MC_INDI_XY_VP`.
With the defaults the integral gain is 0.48 1/s^2.
Set `MC_INDI_XY_VI_Z` to `0` to disable it.

### Leaving the mode

The mode ends when you select another flight mode, or when the commander changes the active mode.
Control then returns to the stock mode that was selected, and the stock controllers and control allocator publish the motor commands again.
The stock flight modes are the fallback: if the mode misbehaves or becomes unavailable, switch to a stock mode such as Position or Hold.

## Identifying the Control Effectiveness

The control effectiveness parameters tell the controller how strongly the vehicle accelerates for a unit change in normalised torque.
The defaults of [MC_INDI_G1_R](../advanced_config/parameter_reference.md#MC_INDI_G1_R), [MC_INDI_G1_P](../advanced_config/parameter_reference.md#MC_INDI_G1_P), [MC_INDI_G1_Y](../advanced_config/parameter_reference.md#MC_INDI_G1_Y) and [MC_INDI_G2_Y](../advanced_config/parameter_reference.md#MC_INDI_G2_Y) are the values of the simulated 5-inch quadrotor.
They describe a simulated quadrotor with a take-off mass of about 600 g, and they are not a substitute for values that match your vehicle.
A vehicle with a different size, inertia, motors or propellers needs its own values.

| Parameter | Meaning |
| --- | --- |
| `MC_INDI_G1_R`, `MC_INDI_G1_P`, `MC_INDI_G1_Y` | Angular acceleration (rad/s^2) per unit of normalised roll, pitch and yaw torque |
| `MC_INDI_G2_Y` | Yaw rotor spin-up term (rad/s): yaw angular acceleration from the rotor inertia reaction per unit of normalised torque rate |
| `MC_INDI_W_MAX` | Rotor speed (rad/s) at full motor command |
| `MC_INDI_ACT_TC` | Actuator (motor) time constant (s) |

There is no identification tool for these parameters.
The following is a general approach based on logged flight data.

Procedure:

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
The rate bandwidth defaults (`MC_INDI_K_R`, `MC_INDI_K_P`, `MC_INDI_K_Y`, 10 rad/s) are conservative, and are intended for a vehicle whose G1 values are not yet identified.
Raise them gradually after the G1 values are identified.

## Parameters

The parameters are defined in the module and listed in the [Parameter Reference](../advanced_config/parameter_reference.md#multicopter-indi-control).
The G1 and G2 defaults are those of a simulated 5-inch quadrotor of about 600 g.

### Mode and Rotor Speed

| Parameter | Meaning | Default |
| --- | --- | --- |
| `MC_INDI_EN` | Start the INDI flight mode module. The module registers the flight mode "INDI" and publishes the motors only while that mode is active. Needs rpm telemetry from every motor, MC_INDI_W_MAX and a quadrotor in X configuration. | 0 |
| `MC_INDI_W_MAX` | Rotor speed at full motor command. Rotor speed at an actuator_motors command of 1, used to turn the ESC rpm into the measured motor state. If 0, the mode cannot be entered. THR_MDL_FAC has to match the propulsion. | 0.0 rad/s |
| `MC_INDI_FRZ_T` | Frozen rpm detection time. Time an rpm may stay unchanged while the motor command varies before the telemetry of that motor is marked as frozen. A frozen rpm is not used and the mode cannot be entered. Lowering it detects a frozen rpm sooner but may flag a slowly changing rpm. | 0.5 s |

### Control Effectiveness

| Parameter | Meaning | Default |
| --- | --- | --- |
| `MC_INDI_G1_R` | INDI roll control effectiveness. Roll angular acceleration per unit of normalised torque. Identify the value for the vehicle. | 1757.0 rad/s^2 |
| `MC_INDI_G1_P` | INDI pitch control effectiveness. Pitch angular acceleration per unit of normalised torque. Identify the value for the vehicle. | 1640.0 rad/s^2 |
| `MC_INDI_G1_Y` | INDI yaw control effectiveness. Yaw angular acceleration per unit of normalised torque. Identify the value for the vehicle. | 205.0 rad/s^2 |
| `MC_INDI_G2_Y` | INDI yaw rotor spin-up term. Yaw angular acceleration from the rotor inertia reaction per unit of normalised torque rate. Together with MC_INDI_G1_Y it sets a first order low-pass on the yaw torque increment with time constant MC_INDI_G2_Y / MC_INDI_G1_Y and unchanged steady state gain. Set to 0 to disable. | 27.0 rad/s |

### Rate Loop

| Parameter | Meaning | Default |
| --- | --- | --- |
| `MC_INDI_K_R` | INDI roll rate bandwidth. Bandwidth of the closed loop roll rate tracking. Raising it gives a faster response and more noise in the motor commands. Raise it only after identifying MC_INDI_G1_R. | 10.0 rad/s |
| `MC_INDI_K_P` | INDI pitch rate bandwidth. Bandwidth of the closed loop pitch rate tracking. Raising it gives a faster response and more noise in the motor commands. Raise it only after identifying MC_INDI_G1_P. | 10.0 rad/s |
| `MC_INDI_K_Y` | INDI yaw rate bandwidth. Bandwidth of the closed loop yaw rate tracking. Raising it gives a faster response and more noise in the motor commands. Raise it only after identifying MC_INDI_G1_Y. | 10.0 rad/s |
| `MC_INDI_ACT_TC` | INDI actuator time constant. Time constant of the first order actuator model. Used while the measured motor state is not valid and by the rate lead (MC_INDI_LEAD). If unsure, use a larger value. | 0.05 s |
| `MC_INDI_ACT_BLD` | INDI actuator state blend time constant. Time constant of the blend between the measured actuator torque (high frequency) and the modelled one (low frequency). A shorter time removes a steady gap between command and output sooner. Set to 0 to use the measured torque only. | 1.0 s |
| `MC_INDI_LEAD` | INDI rate lead scale. Scale of the rate prediction lead that cancels the actuator lag. Raising it increases the lead and the motor command noise. Set to 0 to disable. | 1.0 |
| `MC_INDI_DELAY` | INDI actuator model delay. Pure delay of the actuator model. Raising it models a slower actuator. Converted to controller cycles when the mode is entered, at most 4 (0.005 s at 800 Hz). | 0 s |
| `MC_INDI_ERPM_DLY` | INDI measured torque delay. Pure delay applied to the torque measured from the ESC rpm. Set it so that the latency matches that of the filtered angular acceleration. Converted to controller cycles when the mode is entered, at most 4. | 0.0015 s |
| `MC_INDI_INC_MAX` | INDI maximum torque increment. Limit of the rate of change of the torque per axis, in normalised torque per second. Lowering it slows the torque change. The output stays limited to [-1, 1]. | 800 /s |
| `MC_INDI_YAW_CUT` | INDI yaw feedback low-pass cutoff. Cutoff of an extra low-pass on the yaw angular acceleration and torque feedback, and on the yaw rate error. Lowering it reduces yaw noise and adds lag. Set to 0 to disable. | 0.0 Hz |

### Attitude Loop

| Parameter | Meaning | Default |
| --- | --- | --- |
| `MC_INDI_ROLL_P` | INDI roll attitude P gain. Roll rate setpoint per unit of roll angle error. Equivalent of MC_ROLL_P, which this mode does not use. | 6.5 1/s |
| `MC_INDI_PITCH_P` | INDI pitch attitude P gain. Pitch rate setpoint per unit of pitch angle error. Equivalent of MC_PITCH_P, which this mode does not use. | 6.5 1/s |
| `MC_INDI_YAW_P` | INDI yaw attitude P gain. Yaw rate setpoint per unit of yaw angle error. Equivalent of MC_YAW_P, which this mode does not use. | 2.8 1/s |
| `MC_INDI_YAW_WT` | INDI yaw weight. Priority of the yaw error against roll and pitch in the attitude loop. Equivalent of MC_YAW_WEIGHT, which this mode does not use. Lowering it gives roll and pitch more priority. | 0.4 |

### Position Loop

The thrust limits of the position loop are the multicopter parameters `MPC_THR_MIN` (minimum), `MPC_THR_MAX` (maximum) and `MPC_THR_XY_MARG` (horizontal thrust kept when the vertical thrust saturates).
The minimum has to be below `MC_INDI_THR_HOV` and the maximum above it.

| Parameter | Meaning | Default |
| --- | --- | --- |
| `MC_INDI_XY_P` | INDI horizontal position gain. Velocity setpoint per unit of horizontal position error. Raising it makes the position hold stiffer. | 1.2 1/s |
| `MC_INDI_XY_VP` | INDI horizontal velocity P gain. Acceleration setpoint per unit of horizontal velocity error. Raising it tracks the velocity setpoint more closely. | 2.4 1/s |
| `MC_INDI_XY_VI_Z` | INDI horizontal velocity integral zero. Frequency of the zero of the horizontal velocity error integral; the integral gain is this times `MC_INDI_XY_VP`. The added acceleration is limited to 2 m/s^2. 0 disables the integral. | 0.2 rad/s |
| `MC_INDI_Z_P` | INDI vertical position gain. Velocity setpoint per unit of vertical position error. Raising it makes the altitude hold stiffer. | 1.0 1/s |
| `MC_INDI_Z_VP` | INDI vertical velocity P gain. Acceleration setpoint per unit of vertical velocity error. Raising it tracks the velocity setpoint more closely. | 4.0 1/s |
| `MC_INDI_XY_VMAX` | INDI maximum horizontal velocity. Limit of the horizontal velocity setpoint of the position loop. | 12.0 m/s |
| `MC_INDI_VMAX_UP` | INDI maximum ascent velocity. Limit of the upward velocity setpoint of the position loop. | 3.0 m/s |
| `MC_INDI_VMAX_DN` | INDI maximum descent velocity. Limit of the downward velocity setpoint of the position loop. | 1.5 m/s |
| `MC_INDI_TILT_MAX` | INDI maximum tilt. Maximum angle between the thrust vector and the vertical. | 45.0 deg |
| `MC_INDI_THR_HOV` | INDI hover thrust. Normalised collective thrust that balances gravity at level attitude. Used to convert the measured acceleration to thrust. | 0.5 |
| `MC_INDI_POS_LPF` | INDI acceleration and thrust filter cutoff. Cutoff of the second order low-pass filters on the accelerometer and on the measured mean rotor thrust. Lowering it reduces noise and adds lag. Set to 0 to disable. | 10.0 Hz |
| `MC_INDI_POS_DLY` | INDI measured thrust delay. Delay of the mean rotor thrust from the ESC rpm. Set it so that the latency matches that of the accelerometer. Converted to position loop cycles of 0.01 s when the mode is entered, at most 4. | 0.01 s |
| `MC_INDI_POS_TB` | INDI collective blend time constant. Time constant of the blend that restores the thrust model at low frequency. A shorter time removes a thrust gap (e.g. weak motor, battery sag) sooner. Set to 0 to use the measured thrust only. | 0.3 s |
| `MC_INDI_ENT_JERK` | INDI jerk limit after mode entry. Limit of the change rate of the acceleration demand after entering the mode, until it has caught up with the position controller. Applies once per mode entry. Lowering it makes the entry smoother. | 30.0 m/s^3 |

## Logging

The module publishes the `indi_control_status` topic (message `IndiControlStatus`) at up to 100 Hz while the mode is active.
It contains whether the mode is active and publishing, whether the setpoint is being held, the allocator state, the stale and frozen rpm masks (`motor_rpm_stale_mask`, `motor_rpm_frozen_mask`), the measured and commanded motor state (`motor_measured`, `motor_command`), the measured torque and collective thrust, the torque and thrust increments, the priority scales (`thrust_scale`, `yaw_scale`, `roll_pitch_scale`) and the saturation flags (`saturated`, `thrust_unachieved`).

The topic is part of the debug logging profile, where it is logged at up to 20 Hz.
To record it, enable the Debug bit of [SDLOG_PROFILE](../advanced_config/parameter_reference.md#SDLOG_PROFILE).

The inputs `trajectory_setpoint`, `esc_status`, `actuator_motors`, `vehicle_angular_velocity` and `vehicle_acceleration` are logged by the default profiles.

## Limitations

- Quadrotor in X configuration only.
  Other quadrotor geometries, hexarotors, octorotors, VTOL and fixed-wing vehicles are not supported.
- Experimental.
  The mode has only been validated in simulation (Gazebo with simulated ESC rpm feedback).
  It has not been flown on hardware.
- Rotor-speed telemetry from every motor is mandatory.
- The mode is entered in flight only.
  It does not take off or land by itself, and it does not use the stock take-off and landing logic.
- The mode has no touchdown detection: the land detector disables its thrust based ground contact detection for modes that command the actuators directly, and the vehicle is not disarmed on touchdown.
  Switch to a stock mode to land.
- The mode needs an external source of `trajectory_setpoint`, otherwise it only holds position.
- Default controller gains and the G1 and G2 defaults are for a 5-inch quadrotor; identify them for other vehicles.
- The mode does not run the PID autotune, and its parameters are separate from the stock PID parameters.

## See Also

- [RAPTOR](../neural_networks/raptor.md): another experimental external flight mode.
- [Actuators Configuration](../config/actuators.md)
