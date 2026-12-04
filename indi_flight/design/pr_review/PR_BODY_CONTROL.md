# feat(mc_indi_control): INDI multicopter flight mode

Base: `pr/indi-sim` (stacked; merge that PR first). Head: `pr/indi-control`.
Docs: `docs/en/flight_modes_mc/indi.md`.

## What it is

A self-contained external flight mode "INDI" for quadrotors. When selected, the module computes motor commands itself and
publishes `actuator_motors`. Stock modules, commander and allocator are untouched: zero diff outside the mode's own
files, the build lists and the log topic list. Off by default (`CONFIG_MODULES_MC_INDI_CONTROL`, `MC_INDI_EN`).

Control uses incremental nonlinear dynamic inversion: the commanded angular and linear acceleration is turned into an
increment on the current measured actuator state, so the model needs only the control effectiveness (G1, G2), not the
full vehicle model. The measured state comes from rotor rpm feedback.

## Data flow

- `vehicle_angular_velocity` (callback) -> `IndiRateLoop` (rate error, `indi_rate_control` lib) -> torque increment ->
  `IndiAllocator` -> `actuator_motors`.
- `trajectory_setpoint` + `vehicle_local_position` + `vehicle_attitude` + `vehicle_acceleration` -> `IndiPositionLoop`
  (stock `PositionControl` P-D, then `indi_accel_control` lib) -> attitude, collective thrust, rate feedforward -> rate loop.
- `esc_status` -> `MeasuredRotor` (rpm to normalised motor state, stale and frozen detection, short-gap bridge by a model)
  -> allocator and loops.
- `SetpointHold`: holds position and yaw at the point where the setpoint went stale (200 ms) or is missing.
- `EstimatorResets`: handles estimator reset counters. `IndiControlCycle`: sequencing of one control step.
- Debug log topic `indi_control_status` (new msg `IndiControlStatus`).

## Mode registration, entry, exit

- Registers through `register_ext_component_request` (name "INDI", mode and arming check), as other external modes do.
  Publishes `setpoint_config` with direct actuators, so stock controllers and `control_allocator` stop publishing motors.
- The arming-check reply makes the mode unavailable (entry and arming in the mode blocked, arming elsewhere untouched)
  if: parameters invalid, not quad X, rpm missing, stale or frozen, landed, angular velocity stale. Reason codes are in the
  docs page.
- Entry is bumpless: states are seeded from the measured state, setpoint is the current position and yaw.
- Exit: select another mode, or any commander failsafe change of `nav_state`. The module resets and stops publishing,
  the stock stack takes over.

## Files in reading order

1. `docs/en/flight_modes_mc/indi.md`
2. `msg/IndiControlStatus.msg`
3. `src/lib/indi_rate_control/`, `src/lib/indi_accel_control/` (pure libraries with tests)
4. `src/modules/mc_indi_control/`: `MeasuredRotor`, `IndiAllocator`, `IndiRateLoop`, `IndiPositionLoop`, `SetpointHold`,
   `EstimatorResets`, `IndiControlCycle`, then `McIndiControl` (uORB shell, registration)
5. `mc_indi_control_params.yaml`, `Kconfig`, `CMakeLists.txt`
6. `ROMFS/.../rc.mc_apps`, `boards/px4/sitl/{indi,test}.px4board`, `logged_topics.cpp`, `docs/en/SUMMARY.md`

Each class has its own gtest file next to it; the libraries have theirs.

## Parameters (all new, `MC_INDI_*`, none write PID parameters)

- Mode: `EN`, `W_MAX` (rotor speed at command 1; 0 refuses the mode), `FRZ_T`, `ERPM_DLY`, `DELAY`
- Effectiveness: `G1_R`, `G1_P`, `G1_Y`, `G2_Y` (defaults are for a simulated 5-inch quad of about 600 g)
- Rate loop: `K_R`, `K_P`, `K_Y`, `LEAD`, `ACT_TC`, `ACT_BLD`, `INC_MAX`
- Attitude: `ROLL_P`, `PITCH_P`, `YAW_P`, `YAW_WT`, `YAW_CUT`, `TILT_MAX`
- Position: `XY_P`, `XY_VP`, `XY_VMAX`, `Z_P`, `Z_VP`, `VMAX_UP`, `VMAX_DN`, `POS_LPF`, `POS_DLY`, `POS_TB`
- Thrust: `THR_HOV`, `THR_MIN`

Descriptions and defaults are in the yaml.

## Build and fly in SITL

```sh
make px4_sitl_indi gz_quad5in      # from the previous PR; PX4_GZ_MODELS must contain the quad5in model
```

In the SITL shell: `param set SIM_GZ_ESC_FB 2`, `param set MC_INDI_EN 1`, `param set MC_INDI_W_MAX 2700`, reboot. Take
off in a stock mode, then switch to INDI (`commander mode ext1`, or from a ground station that lists external modes).
Land with a stock mode. The module needs `trajectory_setpoint` from an external source to move; without it, it holds.

## Known limits

- Entered in flight only; take-off and landing are done in stock modes. No touchdown detection in the mode.
- Quad X only.
- `SET_POSITION_TARGET_GLOBAL_INT` stays offboard-only.
- No offboard-loss failsafe in the mode; only the 200 ms stale-setpoint hold.
- Only SITL pre-tests have flown this mode (one flight entering, holding and leaving). No hardware, no full test plan.
- A retest campaign is pending. The earlier robustness campaign results (not passed) were on the previous architecture
  and do not carry over.

## Tests

Unit tests for each class and library are in the diff. Run them with the usual `make tests` flow. UNVERIFIED in this
description: the exact test target name for the new tests.
