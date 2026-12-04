Keyed commit: f65b3a6227 (pr/indi-control, worktree /tmp/indi_pr_control). Second review, code only.

Result: BLOCKER 0, MAJOR 0, MINOR 2. The commit does what D-MODE-SETPOINTS says.

## 1. Diff vs decision
`git show --stat`: one file, one line: `request.request_offboard_setpoints = true;` after `register_mode`
(src/modules/mc_indi_control/McIndiControl.cpp:150). No replace_internal_mode, no stock file touched. Matches the decision.

## 2. Mechanism end to end (all stock, unchanged on branch)
- Flag in message: msg/versioned/RegisterExtComponentRequest.msg:23 (default false).
- Commander copies it into the registered mode: commander/ModeManagement.cpp:344
  (inside `if (request.register_mode)`, which INDI sets, McIndiControl.cpp:149).
- Per-cycle: commander/ModeManagement.cpp:772-778 currentModeAcceptsOffboardSetpoints() returns true for OFFBOARD,
  else `_modes.mode(nav_state).request_offboard_setpoints` for a valid external mode. Called at
  commander/Commander.cpp:2187, published as vehicle_status.accepts_offboard_setpoints.
- Consumers (only three in all of src): mavlink_receiver.cpp:1340 (SET_POSITION_TARGET_LOCAL_NED, gates
  trajectory_setpoint; offboard_control_mode is published before the gate, :1330-1334);
  sim_scenario_player/SimScenarioPlayer.cpp:305 and :344. INDI subscribes at McIndiControl.cpp:551.
- mc_raptor sets the same flag at mc_raptor/mc_raptor.cpp:263, plus enable_replace_internal_mode (INDI does not).
- Setpoint reaches mc_pos_control? No: INDI publishes setpoint_config TYPE_DIRECT_ACTUATORS (McIndiControl.cpp:184),
  so the stock position controller is not enabled by the now-flowing trajectory_setpoint.

## 3. Side effects on the stock system
- Flag is read only per active nav_state (ModeManagement.cpp:777). INDI not active: false, MAVLink gate unchanged.
- No offboard-loss failsafe: mode_req_offboard_signal is set only for NAVIGATION_STATE_OFFBOARD
  (commander/ModeUtil/mode_requirements.cpp:181); offboardCheck.cpp:40-104 only affects that mask
  (failsafe.cpp:774, framework.cpp:731 mask on the same bit). External modes get no sender-loss action, as D-MODE-SETPOINTS states.
- No arming/mode-requirement change; no other mode's acceptance changes.
- SET_POSITION_TARGET_GLOBAL_INT stays OFFBOARD-only (mavlink_receiver.cpp:1464): confirmed.

## 4. Position-only setpoint, NaN trace
- McIndiControl.cpp:358-363 copies setpoint raw. SetpointHold::isUsable (SetpointHold.cpp:41-53) requires each axis to
  have one finite of pos/vel/acc and xy pairing; position-only passes, then select() returns it (:100-107).
- IndiPositionLoop.cpp:116-128 feeds stock PositionControl (NaN means unset); a_ref NaN -> 0 (indi_accel_control.cpp:328);
  a_ff NaN -> invalid, 0 (:329-330, jerk difference skipped :198-205); j_ref NaN -> derived (:339);
  yaw NaN -> estimate yaw (:496); yawspeed NaN -> 0 (:520). Final guard rejects non-finite thrust/omega_ff/q_d
  (:511-513, holdOutput). No NaN path found to thrust, attitude or allocator.

## Findings
- MINOR-1: isUsable (SetpointHold.cpp:41-53) checks pairing of x/y only; a setpoint with a finite z only and NaN xy
  position/vel/acc fails (xy all NaN) and falls to hold: safe, but a pure-altitude setpoint is unflyable. Not from this commit; docs note optional.
- MINOR-2: commit body says "never received position setpoints" and names only the commander/MAVLink; sim_scenario_player
  is also gated (SimScenarioPlayer.cpp:305,344). Accurate enough; subject/body/trailer meet F-10 (no project ids, `Assisted-by:` only,
  no Co-Authored-By). Trailer lacks a model version ("Claude Sonnet"); fine if the repo convention allows.
