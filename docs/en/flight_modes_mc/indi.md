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
  A motor only counts as measured after 50 ms without a sample older than 20 ms, so every ESC should report about 100 times per second or more.
  The ESC driver also has to set `actuator_function` in `esc_status`.
  The `voxl_esc`, `vertiq_io` and Cyphal drivers do not, so with them the rotor speed is reported as missing and the mode is not available.
- [MC_INDI_W_MAX](../advanced_config/parameter_reference.md#MC_INDI_W_MAX) set to the rotor speed at full motor command.
  The default `0` means "not set", and the mode cannot be entered.
- [THR_MDL_FAC](../advanced_config/parameter_reference.md#THR_MDL_FAC) matching the propulsion (1 for an rpm linear motor command with thrust proportional to the square of the rotor speed).
  It has to be in the range (0, 1]; use `1` for an rpm-linear motor command with thrust proportional to the square of the rotor speed.
- A source of `trajectory_setpoint` messages to move the vehicle (see [Setpoints](#setpoints)).
  Without it the mode holds the position.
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

   The mode cannot be entered with the stock `gz_x500` airframe (`4001_gz_x500`) as it is:
   `MC_INDI_W_MAX` and `THR_MDL_FAC` default to `0`, which is reported as reason code 1.
   See [Simulation Example](#simulation-example) for the parameters.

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
| 1 | Parameters invalid (`MC_INDI_W_MAX` is 0, `THR_MDL_FAC` outside (0, 1], `MPC_THR_HOVER` not between `MPC_THR_MIN` and `MPC_THR_MAX`, or an invalid rate or position loop parameter: a value that is not finite, negative, or zero where it has to be positive, such as a rate bandwidth or G1) |
| 2 | Geometry not supported (not a quadrotor in X configuration) |
| 3 | Rotor speed missing, stale or frozen on at least one motor |
| 4 | Vehicle is landed or in ground contact (checked while the mode is not active or the vehicle is disarmed) |
| 5 | Angular velocity data stale |
| 6 | Tilt above 20 degrees or body rate above 1 rad/s (checked only when entering) |
| 7 | Attitude, acceleration, position or velocity estimate missing or not valid (checked when entering, and while the mode is active for the position and velocity estimate, see [Position Loss](#position-loss)) |
| 8 | Mode selected but could not start within 100 ms |

## Simulation Example

The stock Gazebo x500 reports rpm telemetry on every motor (the motor speed command is echoed as rpm, without motor dynamics).
The G1 and G2 defaults of the mode are derived for this model with a motor command that is linear in rotor speed.
Set the following parameters, for example in the PX4 shell, and restart the simulation:

```sh
param set MC_INDI_EN 1
param set MC_INDI_W_MAX 1000
param set THR_MDL_FAC 1
param set SIM_GZ_EC_MIN1 0
param set SIM_GZ_EC_MIN2 0
param set SIM_GZ_EC_MIN3 0
param set SIM_GZ_EC_MIN4 0
param set MPC_THR_HOVER 0.592
param save
```

- `MC_INDI_W_MAX` is the rotor speed at full command, the `SIM_GZ_EC_MAX` of the airframe (1000 rad/s, unchanged).
- `THR_MDL_FAC` `1` makes the thrust proportional to the square of the rotor speed, and `SIM_GZ_EC_MIN` `0` makes the command proportional to the rotor speed.
  The G1 and G2 defaults assume both.
  They also change the thrust curve of the stock modes, so `MPC_THR_HOVER` is set to the matching hover thrust ((rotor speed at hover / `MC_INDI_W_MAX`)^2).
- The stock x500 model has no joint state publisher, so the reported rotor speed is exactly the command and `MC_INDI_ACT_TC` does not describe the simulated motors.

Then take off in a stock mode and switch to INDI from the PX4 shell (`ext1` is the first registered external mode, which is INDI if no other external mode is running):

```sh
commander takeoff
commander mode ext1
```

To move the vehicle, publish `trajectory_setpoint` without commanding another mode: send the MAVLink `SET_POSITION_TARGET_LOCAL_NED` message, or run a ROS 2 node that only publishes `trajectory_setpoint`.

## Behaviour

### Entry

- The mode is entered in flight only.
  It requires that arming is not allowed in the mode, so the vehicle cannot be armed while INDI is selected, and the mode is not offered while the vehicle is landed or in ground contact.
  Arm and take off with a stock mode (for example Takeoff or Position), then switch to INDI.
  Landing is also done with a stock mode.
- Entry is refused while the vehicle is tilted by more than 20 degrees from level or rotating faster than 1 rad/s (reason code 6).
  Select the mode again once the vehicle is steady.
- If the mode could not start within 100 ms of being selected, or its entry was refused, the arming check reports that the cycle is not running (reason code 8) and the commander leaves the mode.
- After a fault in the mode or a refused entry, the mode stays unavailable with that reason until you select another mode.
  The commander therefore does not return to it on its own once the cause has cleared.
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
The topic has to be published by an external source, for example a companion computer sending the MAVLink `SET_POSITION_TARGET_LOCAL_NED` message or a ROS 2 application, because no stock flight mode publishes it for an external mode.

If no trajectory setpoint newer than 200 ms is available (none received yet, or the publisher stopped), the mode holds the position and yaw at the point where the setpoint became stale.
When fresh setpoints arrive again, the mode follows them.

### Rotor-Speed Loss

A motor whose rpm becomes stale, frozen or implausible stops using the measured path at once: the state of that motor is taken from the actuator model, while the other motors stay measured.
When the rpm of that motor is usable again for 50 ms, the measured value is blended in over 100 ms, so there is no step in torque or thrust.
A loss of rotor-speed measurement shorter than 100 ms is bridged this way while the mode is active.
A longer loss makes the mode unavailable (reason code 3).
So does a motor that has not been measured for 150 ms, for example because its samples keep dropping out.
The stale motors keep using the actuator model, which is driven by the commands sent and the [MC_INDI_ACT_TC](../advanced_config/parameter_reference.md#MC_INDI_ACT_TC) time constant, with the motor gain it had before the loss.
The mode does not leave itself.
The commander sees that the mode cannot run and engages its failsafe (see [Failsafe](../config/safety.md)).
In Gazebo, with the rpm of one motor lost in hover and default failsafe settings, the vehicle switched to Return about 0.2 s after the loss.
Once the rpm is back, the vehicle stays in Return, and the mode can be entered again only after another mode has been selected.
The commander also engages its failsafe if the mode sends no motor command for 100 ms while the vehicle is armed and not landed.

### Position Loss

If the position or velocity estimate is not valid while the mode is active, the mode keeps the last attitude and thrust setpoint for at most 1 second.
After that it commands level attitude at the current heading with the hover thrust latched at entry, and reports reason code 7 so that the commander applies its failsafe.
The mode does not leave itself: the commander selects the failsafe mode.
If valid estimates return before the commander has switched, the mode follows the setpoint again.

### Parameter Changes

The actuator geometry (`CA_*` parameters) and the INDI gains are read when the mode is entered.
A change made while the mode is active takes effect at the next entry.
A rate or position gain set with a value that is not finite, negative, or zero where it has to be positive (such as a rate bandwidth or G1) makes the mode unavailable (reason code 1). If it is set while the mode is active, it is refused and the previous gains stay in use.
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

### Leaving the Mode

The mode ends when you select another flight mode, or when the commander changes the active mode.
Control then returns to the stock mode that was selected, and the stock controllers and control allocator publish the motor commands again.
The mode does not read the sticks: moving them faster than [MAN_OVERRIDE_SPD](../advanced_config/parameter_reference.md#MAN_OVERRIDE_SPD) hands control to the stock Position mode (Altitude mode without a position estimate), as in Auto and Offboard modes.
A negative `MAN_OVERRIDE_SPD` disables this override, also in Auto and Offboard modes.
The stock flight modes are the fallback: if the mode misbehaves or becomes unavailable, switch to a stock mode such as Position or Hold.

## Identifying the Control Effectiveness

The control effectiveness parameters tell the controller how strongly the vehicle accelerates for a unit change in normalised torque.
[MC_INDI_G1_R](../advanced_config/parameter_reference.md#MC_INDI_G1_R), [MC_INDI_G1_P](../advanced_config/parameter_reference.md#MC_INDI_G1_P) and [MC_INDI_G1_Y](../advanced_config/parameter_reference.md#MC_INDI_G1_Y) are the angular acceleration per unit of normalised roll, pitch and yaw torque.
[MC_INDI_G2_Y](../advanced_config/parameter_reference.md#MC_INDI_G2_Y) is the yaw rotor spin-up term.
The defaults are the values of the stock Gazebo x500 (take-off mass about 2.06 kg) with the parameters of the [Simulation Example](#simulation-example), and they are not a substitute for values that match your vehicle.
A vehicle with a different size, inertia, motors or propellers needs its own values.

There is no identification tool for these parameters.
The following is a general approach based on logged flight data.

Procedure:

1. Fly the vehicle in a stock mode and log the angular velocity, the motor commands and the ESC rpm (`esc_status`), with the [logging profile](#logging) that records them at a high rate.
1. Apply small roll, pitch and yaw rate steps (or use the logged response of a normal flight with enough excitation), and compute the angular acceleration from the angular velocity.
1. Fit the angular acceleration against the normalised torque (computed from the motor commands with the allocation of your geometry).
   The slope is `MC_INDI_G1_R`, `MC_INDI_G1_P` and `MC_INDI_G1_Y` for the three axes.
1. The yaw spin-up term `MC_INDI_G2_Y` (rad/s) is the extra yaw acceleration caused by the change of rotor speed, per unit of normalised torque rate.
   The normalised torque is proportional to the square of the rotor speed, so `MC_INDI_G2_Y` varies as 1 over the rotor speed across the throttle range: identify it near the hover throttle.
   If you cannot identify it, set it to `0` (this disables it).
1. Determine `MC_INDI_W_MAX` from the maximum rotor speed reported by the ESCs at full motor command, and the motor time constant `MC_INDI_ACT_TC` from the response of the rpm to a step in the motor command.

The actuator model is a first order lag with the time constant `MC_INDI_ACT_TC`, discretised exactly (`1 - exp(-dt / tau)`) in both the rate loop and the control allocator.
Under-estimating `MC_INDI_G2_Y` is benign, over-estimating it is the weak side of the margin.
The rate bandwidth defaults (`MC_INDI_K_R`, `MC_INDI_K_P`, `MC_INDI_K_Y`, 10 rad/s) are conservative, and are intended for a vehicle whose G1 values are not yet identified.
Raise them in small steps after the G1 values are identified, and repeat a large yaw step at each value.
In a simplified simulation with the rpm echoed from the motor command at 250 Hz and `MC_INDI_ACT_TC` at twice the real motor time constant, a 3 m position step combined with a 1 rad yaw step was stable up to 16 rad/s and led to a loss of control at 18 rad/s and above.

## Parameters

The parameters of the module are listed in the [Parameter Reference](../advanced_config/parameter_reference.md#multicopter-indi-control).

The delays [MC_INDI_DELAY](../advanced_config/parameter_reference.md#MC_INDI_DELAY), [MC_INDI_ERPM_DLY](../advanced_config/parameter_reference.md#MC_INDI_ERPM_DLY) and [MC_INDI_POS_DLY](../advanced_config/parameter_reference.md#MC_INDI_POS_DLY) are converted to whole controller cycles when the mode is entered.
The stock x500 simulation has a 250 Hz IMU (4 ms cycle), so the default `MC_INDI_ERPM_DLY` of 0.0015 s becomes 0 cycles there.

### Limits and Hover Thrust

The limits of the position loop are the multicopter parameters:

- velocity: `MPC_XY_VEL_MAX` (horizontal), `MPC_Z_VEL_MAX_UP` (ascent) and `MPC_Z_VEL_MAX_DN` (descent)
- tilt: `MPC_TILTMAX_AIR`, limited to 85.9 degrees
- thrust: `MPC_THR_MIN` (minimum), `MPC_THR_MAX` (maximum) and `MPC_THR_XY_MARG` (horizontal thrust kept when the vertical thrust saturates)

The attitude loop limits the rate setpoint to `MC_ROLLRATE_MAX`, `MC_PITCHRATE_MAX` and `MC_YAWRATE_MAX`.
Its setpoint reference model uses `MC_REF_W_N`, `MC_REF_FF` and `MC_REF_FF_MAX`, as the stock attitude controller does.

The hover thrust used to convert the measured acceleration to thrust is the `hover_thrust_estimate` when it is valid and between `MPC_THR_MIN` and `MPC_THR_MAX`, otherwise `MPC_THR_HOVER`.
It is read when the mode is entered and kept while the mode is active, so a change of the estimate takes effect at the next entry.
`MPC_THR_HOVER` has to be above `MPC_THR_MIN` and below `MPC_THR_MAX`.

## Logging

The module publishes the `indi_control_status` topic (message `IndiControlStatus`) at up to 100 Hz while the mode is active.
It contains whether the mode is active and publishing, whether the setpoint is being held, the allocator state, the rate law `fault` and `measurement_in_use` flags, the stale and frozen rpm masks (`motor_rpm_stale_mask`, `motor_rpm_frozen_mask`), the measured and commanded motor state (`motor_measured`, `motor_command`), the measured torque and collective thrust, the torque and thrust increments, the priority scales (`thrust_scale`, `yaw_scale`, `roll_pitch_scale`) and the saturation flags (`saturated`, `thrust_unachieved`).

The topic is part of the debug logging profile, where it is logged at up to 20 Hz.
To record it, enable the Debug bit of [SDLOG_PROFILE](../advanced_config/parameter_reference.md#SDLOG_PROFILE).

The default profile is too slow to fit G1 from the angular acceleration: it logs `esc_status` and `actuator_motors` at 10 Hz and `vehicle_angular_velocity` at 50 Hz.
For identification also enable the System identification bit (full-rate angular velocity, acceleration and motor commands) and the High rate bit (`esc_status` at 200 Hz), that is `SDLOG_PROFILE` 57 together with the default and Debug bits.

## Limitations

- Quadrotor in X configuration only.
  Other quadrotor geometries, hexarotors, octorotors, VTOL and fixed-wing vehicles are not supported.
- Experimental.
  The mode has only been validated in simulation (Gazebo with simulated ESC rpm feedback).
  It has not been flown on hardware.
- Rotor-speed telemetry from every motor is mandatory.
- The mode is entered in flight only.
  It does not take off or land by itself, and it does not use the stock take-off and landing logic.
- Touchdown: the mode detects ground contact only together with its own commanded descent.
  When the land detector reports ground contact after the position loop has commanded a vertical velocity of at least 1.1 times [LNDMC_Z_VEL_MAX](../advanced_config/parameter_reference.md#LNDMC_Z_VEL_MAX) for 0.5 s, the mode keeps attitude control active and lowers the collective thrust to the smaller of [MPC_MANTHR_MIN](../advanced_config/parameter_reference.md#MPC_MANTHR_MIN) and `MPC_THR_MIN`, which the land detector needs to go on.
  Once the land detector reaches "maybe landed", the mode lowers the collective thrust to zero (at a rate that takes 0.5 s from the full position loop thrust) and stops the torque control, and the vehicle can disarm as set by [COM_DISARM_LAND](../advanced_config/parameter_reference.md#COM_DISARM_LAND).
  The touchdown ends when no land detector flag is set or when the vertical velocity setpoint is a climb of more than 0.1 m/s, and the thrust returns.
  A setpoint that gives only an acceleration, or a descent slower than 1.1 times LNDMC_Z_VEL_MAX, is not a commanded descent: the mode then stays at its minimum thrust on the ground and the vehicle does not disarm.
  A false "maybe landed" flag during a commanded descent lowers the thrust and stops the torque control for as long as the flag lasts.
- The mode needs an external source of `trajectory_setpoint`, otherwise it only holds position.
- Default controller gains and the G1 and G2 defaults are for the stock Gazebo x500 with the [Simulation Example](#simulation-example) parameters; identify them for other vehicles.
- The mode does not run the PID autotune, and its parameters are separate from the stock PID parameters.

## See Also

- [RAPTOR](../neural_networks/raptor.md): another experimental external flight mode.
- [Actuators Configuration](../config/actuators.md)
