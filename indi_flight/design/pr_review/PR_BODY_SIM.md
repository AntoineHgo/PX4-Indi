# Simulation support for a rotor-feedback flight mode in Gazebo SITL

Base: `main`. Head: `pr/indi-sim`. The next PR (INDI flight mode) is stacked on this one.

Status: the commit list below is the current content of the branch and will be updated after the branch is pruned.

## What it adds

- `fc6d274` fix(gz_bridge): report esc_status esc_rpm in rpm
- `8ddafbd` feat(gz_bridge): simulate rotor rpm and eRPM telemetry
- `45e0215` fix(gz_bridge): express the simulated baro pressure at the world altitude
- `f01e7e7` feat(simulation): publish SimGroundTruth at the physics step rate
- `e0f0391` feat(gz_bridge): add simulation fault injectors
- `5713d63` feat(simulation): add sim_scenario_player
- `172e838` feat(airframes): add 4040_gz_quad5in

## Why each piece exists

The flight mode in the next PR needs measured rotor speed, and it has to be tested under degraded conditions and
repeatably. Stock gz has none of that.

- rpm unit fix and rpm/eRPM telemetry: the mode closes its loop on `esc_status` rpm. The simulated ESC reported the
  command in rad/s. `SIM_GZ_ESC_FB` now selects command (default), rotor joint speed, or a bidirectional DShot eRPM model
  (latency, rounding, dropouts, dead and frozen motors via `SIM_GZ_ERPM_*`).
- baro fix: gz-sensors ignores the world reference altitude, so the baro and GNSS disagreed by about 488 m and EKF2 stepped
  the baro offset out at start. Needed for clean estimator behaviour in long runs.
- SimGroundTruth: a queued `sim_ground_truth` topic so the logger records the true pose at every physics step. Needed to
  measure tracking error without estimator error.
- fault injectors: actuator, IMU and GNSS delay, thrust scale, extra IMU noise, rotor-tied vibration. All off by default.
- sim_scenario_player: plays arm, takeoff, mode switch and offboard setpoints from a schedule file in simulation time, so
  runs are repeatable at speed factors above 1 and do not depend on a MAVLink runner. Applied rows are published on
  `sim_schedule_applied`.
- `px4_sitl_indi` board variant: SITL with the player enabled (a copy of the raptor variant without the policy).
- `4040_gz_quad5in`: a 5-inch quad airframe (X geometry, linear thrust model, 14-pole eRPM telemetry). The Gazebo model
  `quad5in` is not part of PX4-gazebo-models; point `PX4_GZ_MODELS` at it.

## Files in reading order

1. `msg/SimGroundTruth.msg`, `msg/SimScheduleApplied.msg`, `msg/CMakeLists.txt`
2. `src/modules/simulation/gz_bridge/module.yaml` (all new `SIM_GZ_*` parameters)
3. `GZMixingInterfaceESC.hpp/.cpp` (rpm and eRPM model)
4. `GZBridge.hpp/.cpp` (baro, ground truth, delays, noise, vibration)
5. `src/modules/simulation/gz_bridge/server.config`
6. `src/modules/simulation/sim_scenario_player/` (new module)
7. `ROMFS/px4fmu_common/init.d-posix/rcS`, `boards/px4/sitl/indi.px4board`
8. `ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in` and its `CMakeLists.txt` entry

## Build and run

```sh
make px4_sitl_indi gz_quad5in      # PX4_GZ_MODELS must contain the quad5in model
```

Rotor feedback: set `SIM_GZ_ESC_FB` to 1 (joint speed) or 2 (eRPM model). Scenario player: put `sim_schedule.txt` in the
SITL working directory before start; `rcS` then starts `sim_scenario_player`. Without that file nothing starts.

## Stock behaviour changes for other gz users

- `esc_status` `esc_rpm` is now in rpm instead of rad/s (the default `SIM_GZ_ESC_FB` still reports the command).
- The simulated baro now reports pressure at the world altitude. Setups that relied on the old offset will see the
  altitude baseline move.
- `server.config` sets `dynamic_pose_hertz` to 10000 for every gz world. The bridge reads the `dynamic_pose/info` topic
  that this feeds. This raises the pose message rate on the gz side.
- `SIM_GZ_SEED` now also seeds the IMU noise. The `parameter_update` subscription in the bridge is no longer rate limited.
- Everything else is off by default. `px4_sitl_default` is unchanged.

## Not covered

No new unit tests. Checked only by running SITL flights with the next PR.
