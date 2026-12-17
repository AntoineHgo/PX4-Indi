# P14 behaviour risk: upstream 7d362c6f38..923020339e vs the INDI module

Read-only analysis of worktree /tmp/indi_upstream (module identical to 03b1f01046). "old" = 7d362c6f38, "new" = 923020339e.
Paths below are relative to the repo root. Nothing was built or run; all verdicts are from source.

## Summary

| # | Item | Verdict |
|---|------|---------|
| 1 | Registration, setpoint_config, arming_check_reply | NO CHANGE (one conditional note on unregistration) |
| 2 | Land detector movement detection | NO CHANGE for the fields the module reads (only `at_rest` changes) |
| 3 | FD tilt check | NO CHANGE for INDI (not protected before, not protected now); PID shares a stock change |
| 4 | setpoint_types / mode_requirements | NO CHANGE for multicopter DirectActuators / Trajectory |
| 5 (new) | Commander stick override now applies to external modes | CHANGE (upstream stock, hits INDI, not PID) if manual_control is valid and moving during an INDI run; UNKNOWN for our harness |

## 1. Registration, mode entry/exit, setpoint_config, arming_check_reply: NO CHANGE

Module side (identical in both module trees):
- `src/modules/mc_indi_control/McIndiControl.cpp:187-197` registerMode: `register_ext_component_request_s request{}`, sets name, request_id, `px4_ros2_api_version = LATEST_PX4_ROS2_API_VERSION`, register_arming_check, register_mode, request_offboard_setpoints. Every other field is value-initialised.
- `McIndiControl.cpp:225-232` configureSetpoint: `setpoint_config_s config{}`, sets source_id, type, should_apply. `timeout_ms` stays 0.
- `McIndiControl.cpp:281-318` replyToArmingCheck: request_id, registration_id, can_arm_and_run, mode_req_* via `ArmingCheckEvents.hpp:48-58`.

Upstream:
- `msg/versioned/RegisterExtComponentRequest.msg` MESSAGE_VERSION 2 -> 3 adds `enable_fallback_mode` (false) and `fallback_mode` (0). `LATEST_PX4_ROS2_API_VERSION` is still 2 on both revisions (line 10), so the reply/version handshake is unchanged. Commander rejects only `enable_fallback_mode` combined with replace or with an out-of-range fallback (`src/modules/commander/ModeManagement.cpp:293-303`); both are false/0 for us, so the request stays valid. `fallback_nav_state` stays NAV_STATE_NONE (0xff) for INDI, so no fallback is ever taken (`checkFallbackAndHandover`, ModeManagement.cpp:~510-575).
- New setpoint timeout (`checkSetpointTimeout`, ModeManagement.cpp:849-935): runs only when `mode.setpoint_timeout_ms != 0` (line 273 of the diff hunk, `if (mode.setpoint_timeout_ms == 0 || ...) return`). INDI sends timeout_ms = 0, so the timeout and the new `setpoint_timed_out` flag in `externalChecks.cpp` are never set. The setpoint-type reset on mode change also zeroes the timeout (ModeManagement.cpp ~730).
- Registration while armed is still rejected (same code as old; reply version field now filled with LATEST).
- Unregistration (`ModeManagement.cpp:407-445` new, `:386` old): the module unregisters only in `should_exit` (McIndiControl.cpp:612). Old: removed selected mode -> user intention set to Hold (`NAVIGATION_STATE_AUTO_LOITER`), applied by Commander only while disarmed. New: same for a mode without a fallback (`allow_change_while_armed = false`, ModeManagement.cpp:~440). Behaviour is the same; the module refuses stop while armed and active anyway (`stopAllowed`).
- `externalChecks.cpp` diff: reply handling for mode_req_* unchanged for a non-replacing mode; only the replace path gained `setReplacedByExternalMode`. INDI does not replace a mode.
- Arming-check fields: no change in `msg/versioned` ArmingCheckReply/Request (not in the msg diff).

Remaining risk: none found. Not run against v3 in SITL, but nothing in the used path differs.

## 2. Land detector: NO CHANGE for fields the module reads

Module reads (`McIndiControl.cpp:256, 372, 431, 504-505`): `landed`, `ground_contact`, `maybe_landed`. It does not read `at_rest`.

Upstream diff (`src/modules/land_detector/LandDetector.cpp`):
- New movement sources feed `_time_last_move_detect_us`: specific-force change > 0.3 m/s^2 (new `:~105-125`), aided |v_xy| > max(1 m/s, 5*evh) (`:~150-162`), gyro check now ignores the corrected-rate trigger when uncorrected `sensor_combined.gyro_rad` < 1.5 deg/s (`:~133-148`).
- `_time_last_move_detect_us` is consumed only in `UpdateVehicleAtRest()` -> `_at_rest = elapsed > 1 s` (new line 289, old line 246) and published as `at_rest = landed && _at_rest` (line 184). It does not enter `_get_ground_contact_state`, `_get_maybe_landed_state`, `_get_landed_state` (MulticopterLandDetector.cpp). So `landed`, `ground_contact`, `maybe_landed` timing/values are unchanged in take-off, hover and landing.
- `MulticopterLandDetector.cpp` diff is only overflow-safe time comparisons and a param member rename (`lndmc_alt_gnd`). `GroundImpactDetector` is fixed-wing only.
- Who consumes `at_rest`: EKF2 (`src/modules/ekf2/EKF2.cpp:2776`, `EKF/control.cpp:58`) and GNSS checks (`VehicleGPSPosition.cpp:452`). Only meaningful while landed. Effect is on the ground (zero-velocity/gyro updates after landing), a stock upstream change shared by PID, not INDI-specific. A hover-phase effect is not possible because `at_rest` requires `landed`.

## 3. Failure detector FD_FAIL_R/P -> FD_TILT_ERROR: NO CHANGE for INDI

- `commander/ModeUtil/setpoint_types.cpp:51-53` (new and old, same line): `SetpointType::DirectActuators` -> "Nothing enabled". The INDI mode sets this type at entry (`McIndiControl.cpp:404`). So while INDI is active `flag_control_attitude_enabled` and `flag_control_rates_enabled` are false.
- Old (`FailureDetector.cpp:59`): `if (vehicle_control_mode.flag_control_attitude_enabled) {roll/pitch check}` else flags cleared. Not evaluated in INDI.
- New (`FailureDetector.cpp:66`): tilt check needs `flag_control_attitude_enabled` and `FD_TILT_ERROR > 0` (default 60 deg, 1 s); rate check needs `flag_control_rates_enabled` and `FD_RATE_ERR > 0` (default 0 = off). Both are reset to false in INDI.
- Topics the new check reads: `vehicle_attitude` and `vehicle_attitude_setpoint` (`FailureDetector.cpp:151-185`; level reference if the setpoint is older than 500 ms; rate check reads `vehicle_rates_setpoint` and `vehicle_angular_velocity`). The INDI module publishes none of the setpoint topics (publications: actuator_motors, vehicle_thrust_setpoint, indi_control_status, registration/arming/setpoint_config). So even if the check were enabled in INDI it would compare against level once the PID setpoint went stale (> 500 ms).
- Conclusion: no false failsafe and no new protection in the active INDI mode. INDI had no FD attitude protection before and has none now. In the PID phases and in the INDI "selected but not yet active" window (type TRAJECTORY, attitude enabled), the new check compares against the live `vehicle_attitude_setpoint` from mc_pos_control, which is fresh, and after INDI exit the stale-setpoint fallback is level with a 1 s hysteresis, so a hand-back within the 20 deg entry tilt cannot trigger it.
- Shared stock change (PID too): absolute roll/pitch 60 deg / 0.3 s (old `FD_FAIL_R/P`, `FD_FAIL_R_TTRI`) -> tilt vs setpoint 60 deg / 1.0 s. More lenient in time, stricter for a tilt that deviates from the setpoint without exceeding 60 deg absolute. Also FD_EXT_ATS is now evaluated in all modes (was only with attitude enabled), default off. FD_ALT_LOSS gating moved to `flag_control_climb_rate_enabled`; default 0 and false in INDI.
- Failsafe flag mapping: `failureDetectorCheck.cpp` `fd_critical_failure = fd_tilt || fd_ext || fd_rate` (was roll || pitch || ext).

## 4. setpoint_types / mode_requirements: NO CHANGE for a multicopter

- `getControlMode` (setpoint_types.cpp): DirectActuators (line 51) and Trajectory (line ~72) cases are identical old vs new. The diff only renames the Rover* types to SurfaceVehicleThrust* and removes `flag_control_velocity_enabled` from them (rover only).
- `isSetpointTypeValid` (old :173, new :170): DirectActuators still Success. For Trajectory/Rates/Attitude/ThrustAndTorque/PositionTriplet new code returns Unsupported only for `VEHICLE_TYPE_ROVER`; rotary wing is Success as before. TYPE_DIRECT_ACTUATORS and TYPE_TRAJECTORY still exist in SetpointConfig.msg (only the ROVER_THROTTLE constants were renamed).
- `mode_requirements.cpp` diff only adds `mode_not_supported` for rover; no change for internal modes on rotary wing. External mode requirements come from the arming_check_reply via `externalChecks.cpp:210-227` (unchanged), not from this file.
- Allocator/controller disabling: DirectActuators leaves `flag_control_allocation_enabled`, rates, attitude, position all false, so control_allocator stays off and mc_*_control stay off while INDI is active; the module's own checks of `flag_control_allocation_enabled` (McIndiControl.cpp:517, 536, 577) see the same values. `ControlAllocator.cpp` diff is param renames and overflow-safe time compares only.

## 5. Other findings in the diff

### 5a. Stick override now applies to external modes (CHANGE, upstream stock, INDI-specific exposure)
- Old `src/modules/commander/Commander.cpp:3185`: `overridable_mode = flag_control_auto_enabled || flag_control_offboard_enabled`. External modes set neither (control_mode.cpp:155-157 uses only `getControlMode(setpoint_type)`), so INDI could not be overridden by sticks.
- New `Commander.cpp:3218-3222` (commit c8c12a6213, "allow stick override out of external modes (#30223)"): `external_mode` (nav_state in EXTERNAL1..8 and not flown with sticks) is added. INDI declares `mode_req_manual_control = false` (ArmingCheckEvents.hpp:58), so it counts as overridable. If `manual_control_setpoint.valid && sticks_moving` (MAN_OVERRIDE_SPD default 1) on a rotary wing, Commander switches to POSCTL ("Pilot took over using sticks").
- Phase: any armed INDI phase (hover, tracking, landing approach). Affects INDI only; PID's Position/Offboard/Auto modes were already overridable or are manual. SITL sets `COM_RC_IN_MODE 1` (rcS:167), so MAVLink MANUAL_CONTROL is accepted.
- Status: UNKNOWN for our runs. The harness (design/key_k114_stick.md) injects manual_control stick profiles; whether it keeps sending changing stick values while INDI is the active mode is not checked here.
- Single observation to settle: in one INDI SITL run, grep the ulog/console for "Pilot took over using sticks" (event commander_rc_override) or check `vehicle_status.nav_state` leaves the INDI mode id without a failsafe; or check that `manual_control_setpoint.valid` is false / `sticks_moving` stays false during INDI.

### 5b. flight_mode_manager / trajectory_setpoint
The INDI mode reads `trajectory_setpoint` published from MAVLink offboard setpoints (mavlink_receiver handlers unchanged in this region; `accepts_offboard_setpoints` via request_offboard_setpoints). INDI sets neither `flag_control_auto_enabled` nor offboard, so FlightModeManager's new Takeoff task (`FlightModeManager.cpp:~209-222`, `FlightTaskTakeoff`) and the Auto task rework are not selected while INDI is active. They matter for PID Takeoff/Mission/Hold, not INDI. FlightTask.cpp dropped `_acceleration` from local position (PID flight tasks only).

### 5c. Sensors
`VehicleAngularVelocity` gained per-IMU instances and a 3-IMU median, but only when `SENS_IMU_MODE` is 2 or 3. Default is 1 (`sensor_params.yaml:197`); gz SITL does not override it (only mavlinksim/x-plane set 0). So `vehicle_angular_velocity` (the module's callback and `xyz_derivative`) is produced by the same single `VehicleAngularVelocity` as before. The notch-filter parameter lookup changed to `instance_param::Family` (same param names). Gyro filter chain values unchanged for a single IMU. `vehicle_acceleration`, `vehicle_attitude` producers have no change that alters values for the module besides the shared EKF2 changes below.

### 5d. EKF2 (shared with PID, not INDI-specific)
Large EKF2 diff (optical flow rework, mag, wind, drag, EKF2Selector, ZeroGyroUpdate/ZeroVelocityUpdate using at_rest). Not diffed line by line. Can alter `vehicle_attitude`/`vehicle_local_position` values and `evh` in sim only through changed fusion logic. Any change would show equally in the PID baseline; settle by re-scoring PID baseline on the new base.

### 5e. Libs and params used by the module
`src/lib/mathlib` (FilteredDerivative removed, not used by the module), `matrix` (nans template), `perf` (Zephyr), `rate_control/gain_compression.cpp` (time compare) and `PositionControl`, `AttitudeControl`, `ActuatorEffectivenessMultirotor`, `ControlAllocationPseudoInverse`: no behaviour change. MPC_* yaml diffs are `unit:` lines only; `hover_thrust_estimate`, `CA_R_REV` (ControlAllocator now names the member `_param_ca_r_rev`, same param), `THR_MDL_FAC` unchanged. `vehicle_control_mode`, `vehicle_land_detected`, `hover_thrust_estimate`, `actuator_motors`, `vehicle_thrust_setpoint` msgs: no diff. `FailureDetectorStatus` and `FailsafeFlags` msg changed (fd_roll/fd_pitch -> fd_tilt/fd_rate; geofence_breached split), not used by the module. New events enum entries only.
`escCheck.cpp`: new ESC init wait and battery-missing handling on the ground (disarmed), motor failure detector logic otherwise unchanged; INDI publishes `actuator_motors` as before.

## Not verified
No build or SITL run. EKF2, optical flow and mavlink diffs were skimmed by stat and targeted hunks, not read in full.
