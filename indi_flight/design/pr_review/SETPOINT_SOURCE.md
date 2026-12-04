# INDI mode: how trajectory_setpoint can reach it

All line refs are on `main` unless noted. Read-only study, nothing built or flown.

## 1. Mechanism on main
- `msg/versioned/RegisterExtComponentRequest.msg:23`: `bool request_offboard_setpoints`
  ("registered mode wants offboard trajectory setpoints via MAVLink"). Default false.
- `commander/ModeManagement.cpp:344` copies it into the registered mode;
  `ModeManagement.cpp:770-780` `currentModeAcceptsOffboardSetpoints()` returns true for
  NAV_STATE_OFFBOARD, else the mode's flag.
- `commander/Commander.cpp:2187` publishes it as `vehicle_status.accepts_offboard_setpoints`.
- `mavlink/mavlink_receiver.cpp:1340` (SET_POSITION_TARGET_LOCAL_NED, handler at 1236) publishes
  `trajectory_setpoint` only if `accepts_offboard_setpoints`.
- `mavlink_receiver.cpp:~1464` (SET_POSITION_TARGET_GLOBAL_INT, handler at 1355) gates on
  `nav_state == NAVIGATION_STATE_OFFBOARD` only. The flag does NOT help GLOBAL_INT.
- `sim_scenario_player` on pr/indi-sim (`SimScenarioPlayer.cpp:305,344`) gates on the same flag.
- mc_raptor: `mc_raptor.cpp:263` sets `request_offboard_setpoints = true` (also
  `enable_replace_internal_mode` + OFFBOARD replacement via param, :261-262). It subscribes to
  `trajectory_setpoint` (mc_raptor.hpp:22,136).
- mc_nn_control: `mc_nn_control.cpp:290-297` registers WITHOUT the flag (same as INDI today), so it
  is hold-only over MAVLink too; it only sees setpoints a ROS 2 / onboard publisher writes directly.
- mc_indi_control (pr/indi-control `McIndiControl.cpp:143-150` `registerMode()`): flag not set.
  It subscribes to `trajectory_setpoint` (:550) and holds after 200 ms of staleness (:662).

## 2. Minimal fix (inside mc_indi_control only)
In `McIndiControl::registerMode()` add one line:
    request.request_offboard_setpoints = true;
Optionally, mirroring mc_raptor, nothing else (do not enable `replace_internal_mode`: that would
take over stock OFFBOARD, against the "own flight mode" design).
- MAVLink LOCAL_NED reaches the mode. GLOBAL_INT does not (needs nav_state OFFBOARD); say so in
  docs, or leave it, since fixing it means touching stock mavlink (out of scope).
- Onboard publishers (ROS 2 / sim_scenario_player on pr/indi-sim) write `trajectory_setpoint`
  directly; ROS 2 needs no flag, sim_scenario_player needs the flag. Same one-line change.
Side effects:
- Offboard-loss failsafe: `mode_requirements.cpp:181` sets `mode_req_offboard_signal` only for
  NAV_STATE_OFFBOARD, and `failsafe.cpp:774` tests that mask, so an external mode gets no
  offboard-signal-lost failsafe. Staleness handling stays the module's own 200 ms hold. Verify:
  no failsafe action when the sender stops (expected: hold, as today).
- Arming checks: `offboardCheck.cpp` is mask-gated to OFFBOARD, so no new arming requirement.
- MAVLink still publishes `offboard_control_mode` (:1330ff) when it accepts; the INDI mode does
  not need it. Harmless.
- Protocol: a GCS sees nothing new; the flag only affects publishing of trajectory_setpoint.
- ABI: field exists in the current versioned msg, so no translation node change.

## 3. Fix probe (one SITL flight)
Arm, take off, switch to INDI, hold 10 s. Then send SET_POSITION_TARGET_LOCAL_NED (position-only
type mask, frame LOCAL_NED, 5 m N of the hold point, same altitude, 2 Hz or faster) for 20 s.
Pass: `vehicle_status.accepts_offboard_setpoints == 1` in INDI; `trajectory_setpoint` publishes
at the sender rate; vehicle moves to and holds within 0.5 m of the target; no failsafe nav_state
change. Then stop the sender: expect hold (200 ms staleness) with no failsafe. Optional second
leg: same via sim_scenario_player.

## Unverified
- Exact text of the ~1464 gate was read, but the handler boundary (1355) was inferred from the
  function list; the 1464 block sits inside GLOBAL_INT.
- Whether McIndiControl needs the latest setpoint frame/NaN conventions for a position-only mask.
- Not checked: pr/indi-sim `sim_scenario_player` behaviour beyond its gate lines.
