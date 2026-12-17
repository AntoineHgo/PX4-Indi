# P14 equivalence check: pr/indi-control-upstream (f133b84f75) vs 03b1f01046

Run in /tmp/indi_upstream.

## Commands and results
`git diff 03b1f01046 HEAD --stat -- <path>`:
- msg/IndiControlStatus.msg: empty
- src/lib/indi_rate_control: empty
- src/lib/indi_accel_control: empty
- src/modules/mc_indi_control (params, Kconfig, tests, code): empty
- docs/en/flight_modes_mc/indi.md: 2 insertions, 3 deletions (the two SIM_GZ_ESC_FB rewrites, see COMMITS.md; not rebase-forced, sim-PR dependency)
- src/modules/simulation/gz_bridge/GZMixingInterfaceESC.{cpp,hpp}: differ by the removed sim harness only; vs upstream base the change is exactly the 2-line counter fix.

Shared files (they also contain upstream's own changes since 7d362c6f38, so a direct diff vs 03b1f01046 is not meaningful).
Check: sorted added/removed lines of `git diff a3764f9dab 03b1f01046 -- <f>` equal those of `git diff 923020339e HEAD -- <f>`:
SAME for msg/CMakeLists.txt, src/lib/CMakeLists.txt, src/lib/events/enums.json, ROMFS/px4fmu_common/init.d/rc.mc_apps,
src/modules/logger/logged_topics.cpp, boards/px4/sitl/test.px4board, docs/en/flight_modes_mc/index.md, docs/en/SUMMARY.md.
All eight INDI patches applied with `git apply --3way` cleanly (no conflict markers).

## Forced changes (count: 2)
1. gz_bridge fix 2504b1d44a: cherry-pick conflicted in GZMixingInterfaceESC.hpp (context was the sim harness members); resolved to keep only `uint16_t _esc_status_counter{0};`. Reason: harness dropped.
2. boards/px4/sitl/indi.px4board: now upstream default.px4board (923020339e) + INDI line instead of the old board derived from the old default (differences: failure injection, zenoh, ADSB, temperature compensation etc. now come from upstream default; MAVLINK_DIALECT and scenario player lines gone). Reason: directive (RAPTOR-style board, no harness).
Non-forced content edit: the two docs rewrites above.
Line-level context changes in shared files (neighbours such as `instance_param` in src/lib/CMakeLists.txt, SUMMARY sibling entries) are upstream drift, not edits to the INDI lines.

## Upstream changes 7d362c6f38..923020339e touching what the module uses
Module includes/subscribes (grep): topics actuator_armed, actuator_motors, arming_check_*, esc_status, hover_thrust_estimate, parameter_update, register_ext_component_*, setpoint_config, trajectory_setpoint, unregister_ext_component, vehicle_acceleration, vehicle_angular_velocity, vehicle_attitude, vehicle_control_mode, vehicle_land_detected, vehicle_local_position, vehicle_status, vehicle_thrust_setpoint. Libs: mathlib (AlphaFilter, LowPassFilter2p, Functions), matrix, ActuatorEffectivenessMultirotor, ControlAllocationPseudoInverse, PositionControl, AttitudeControl, perf, events. Params: CA_R_REV, IMU_GYRO_*, IMU_DGYRO_CUTOFF, MC_*RATE_MAX, MPC_THR_*, MPC_TILTMAX_AIR, MPC_XY_VEL_MAX, MPC_Z_VEL_MAX_*, THR_MDL_FAC (all still defined upstream).

No change (no diff in msg/ or code): every topic above except as listed below; PositionControl, AttitudeControl, ActuatorEffectivenessMultirotor, ControlAllocationPseudoInverse, AlphaFilter, LowPassFilter2p, Functions.
Changed but not behaviour-relevant: ControlAllocator and ActuatorEffectivenessRotors/Tilts/ControlSurfaces (param member renames, overflow-safe time compare), Matrix.hpp (`nans<Type,M,N>` template, setAll cast; module does not use nans), mathlib FilteredDerivative removed (not used by the module), perf_counter (Zephyr ifdef), mc_att_control_main (time compare), VehicleAngularVelocity (only a TOPICS line added: new vehicle_angular_velocity_imu instance).
All used params still exist with the same names.

## BEHAVIOUR-RISK (flagged, not resolved)
1. RegisterExtComponentRequest v2 -> v3 (new fields enable_fallback_mode, fallback_mode) and SetpointConfig timeout text. The module value-initialises the request (`request{}`), so the new fields are false/0 = old behaviour, and it sets `px4_ros2_api_version = LATEST_...`. Low risk, but the module was never run against the v3 registration path (ModeManagement.cpp +253 lines: new validation, unregistration while armed now leaves reaction to the failsafe instead of switching to Hold; module refuses stop while armed and active).
2. Land detector (LandDetector.cpp, MulticopterLandDetector.cpp): new movement detection (specific-force change, aided velocity > 1 m/s, uncorrected gyro check) feeds `vehicle_land_detected`, which the module uses for the "landed or in ground contact" entry refusal and the landed zeroing of increments. Could change landed / ground_contact timing in sim: re-score would be needed to know.
3. Commander failure detector (FailureDetector.cpp, failure_detector_params.yaml): FD_FAIL_R/FD_FAIL_P (absolute roll/pitch, 60 deg, 0.3 s) replaced by FD_TILT_ERROR (tilt vs attitude setpoint, 60 deg, 1.0 s, only when flag_control_attitude_enabled), plus new FD_RATE_ERR (default 0 = off). I did not check whether an external direct-actuator mode sets flag_control_attitude_enabled, so INDI may now see a different (or no) tilt failsafe. UNVERIFIED.
4. Commander setpoint_types.cpp/mode_requirements.cpp (+110/16 lines): setpoint type handling for DirectActuators/Trajectory was restructured; module's setpoint_config types (TYPE_DIRECT_ACTUATORS, TYPE_TRAJECTORY) still exist in SetpointConfig.msg; semantics not diffed line by line. UNVERIFIED.

Items 2 to 4 are upstream behaviour changes outside the module; nothing in the module code or params needed editing. Per the directive, the owner decides whether this warrants Q70/WAIT_OWNER.

## Not done / unverified
No build, unit tests, `make format`/pre-commit, or SITL run (out of scope here). Diff of the whole commander ext-mode path was sampled, not read in full.
