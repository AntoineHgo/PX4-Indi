# PR #1 round 1 refactor: design (S271)

Source: owner plan 7355967856 (accepted, Q38), TRIAGE.tsv s1-s5, facts in REFACTOR_INVENTORY.md.
Zero diff kept: mc_rate_control, mc_att_control, src/lib/control_allocation, commander.
Changed with owner leave: mc_pos_control (+ PositionControl), control_allocator.

## A. Measured torque and thrust in control_allocator (s3)
- Existing `ActuatorTorqueMeasured.msg` (torque[3], valid, motor_valid_mask, motor_frozen_mask, timestamp_sample) moves
  its publisher from mc_indi_rate_control to control_allocator and gains `thrust_body[3]` (normalised, same units as
  vehicle_thrust_setpoint; equals the old IndiEscThrust mean u on a symmetric quad, any geometry otherwise).
- control_allocator polls `esc_status` after `publish_actuator_controls()`; u_i = (omega_i / omega_max)^2; torque and
  thrust = getAllocatedControl() of a shadow ControlAllocationPseudoInverse given the same setEffectivenessMatrix()
  call (same trim, scale, failed-motor and 0.05-row zeroing: the failed-motor zeroing is an intended, small change).
  No edit of src/lib/control_allocation. Matrix 0 only (no VTOL), as today.
- `MC_INDI_W_MAX` -> `CA_ROTOR_W_MAX` (rad/s, rotor property). 0 = not configured: topic not published.
- Frozen/stale rpm detection moves here (MC_INDI_ERPM_FRZ -> CA_RPM_FRZ_T); command time = the allocator's own `actuator_motors` timestamp, same time
  base as `esc.timestamp` (closes inline 4774696466 by construction).
- Published only when CA_ROTOR_W_MAX > 0 and esc_status is present, so PID users see no new work or topic.
- mc_indi_rate_control drops IndiMeasuredTorque/its matrix copy and subscribes the topic. The eRPM arming check stays
  in the rate module (external-component API, like mc_nn_control/mc_raptor) and reads `valid`/`all_valid`; missing
  topic = refuse (keeps the Q36/Q37 behaviour: no rpm or W_MAX 0 -> no arming). Modelled fallback (O-5) unchanged.

## B. INDI acceleration stage inside mc_pos_control (s2)
- New class `IndiAccelStage` in src/modules/mc_pos_control (owns IndiAccelControl, StageMode, the EKF-reset edge
  handling, the vehicle_acceleration subscription and filter, the jerk feed-forward). Called between
  `_control.update(dt)` and `getLocalPositionSetpoint()`; when active it writes the attitude setpoint in place of
  `getAttitudeSetpoint()`. F-7 kept: INDI from arming through ramp and landing (modelled specific force while landed
  or in the ramp, as the fork does); stock take-off/landing/failsafe/goto logic now serves INDI directly.
- PID scheduling unchanged: the native-rate vehicle_acceleration sampling/filter runs only when the stage is
  enabled (callback registered on enable, or a separate work item on the same work queue); with the stage off,
  mc_pos_control wakes on vehicle_local_position only, as stock. Hover thrust: stock updateHoverThrust() kept, the
  stage gets its own copy of the estimate (valid + value).
- Compile switch Kconfig `MODULES_MC_POS_CONTROL_INDI` (default n; y in px4_sitl_indi); runtime `MPC_INDI_EN`
  (default 0). With either off, the PID path is the stock code.
- Velocity integrator: a flag in PositionControl (`setVelocityIntegratorEnabled`, default true; owner plan) that
  skips integration and zeroes the term (also after the updateHoverThrust shift); default keeps stock
  behaviour bit-identical. Alternative without PositionControl diff: resetIntegral() before/after update (fork).
- Removed with the fork: McIndiPosControl, FailsafeSetpoint (stock rules apply), SetpointExtrapolation (inline
  4731324267: no measured justification; re-added only if a P6 A/B probe shows a gain), EkfResetDetect file (logic
  folded into IndiAccelStage), IndiEscThrust (topic of A), IndiPosInjection (sysid, feat branch only).
- Feed-forward (inline 4774696455): topic `indi_rate_feedforward` kept, published by the stage. mc_att_control stays
  zero diff, so the attitude-setpoint route is out. The combination MPC_INDI_EN=1 with MC_INDI_EN=0 is refused: the
  stage does not activate and a critical message names the cause. No silent drop.

## C. Rate module trim (s1)
- Remove TorqueStampTracker and the foreign-publisher refusal (rc.mc_apps starts one rate controller).
- Remove RateSetpointWatchdog and MC_INDI_SP_TO: PID has none, stale setpoints are a commander failsafe matter, and no
  gate log shows it firing (rate_sp_stale 0 of ~130k samples). Supersedes the archive review's timeout item.

## D. Parameters, packaging (s4, s5)
- MC_INDI_XY_P/XY_VP -> MPC_XY_P/MPC_XY_VEL_P_ACC. Firmware defaults stay stock (0.95/1.8); the validated INDI values
  (1.2/2.4) go into the INDI SITL airframe and the docs page; P6 flies them.
- MC_INDI_ID_OK removed; MC_INDI_K_* defaults become half the current ones (= today's default behaviour with ID_OK 0).
- MPC_*_VEL_I_ACC documented as unused while the stage is active. INJ/PINJ params leave indi-fw-pr.
- px4_sitl_indi board variant; sitl/default.px4board reverted. indi_*_status to the debug logging profile. docs/en page
  with the experimental badge. Sim tooling and sysid stay on feat/indi-flight only (review 6156569729).

## Commit order (each its own commit; behaviour changes never mixed with clean-up)
1 msg + allocator topic + CA_ROTOR_W_MAX (two keys, unit tests) -> 2 rate module consumes it (two keys) ->
3 IndiAccelStage + PositionControl flag + MPC_INDI_EN (two keys; stock tests + one PID SITL before/after) ->
4 remove mc_indi_pos_control, rc.mc_apps -> 5 rate trim -> 6 params, logging, board, docs -> port to indi-fw-pr.
Each control-law commit gets a break-checked test. FREEZE-10 lifted for touched files: gate evidence for G2, G3, G4,
G5, G6 rests on this code and is re-planned in P5.

## What would overturn this
- A: allocator matrix differs from the rate law's assumed normalisation (torque scale off) -> keep a matrix copy.
- B: the stage cannot reproduce the fork's take-off/landing behaviour without editing stock Takeoff -> ask owner.
- C: a P6 probe loses control in a case the watchdog or extrapolation would have covered -> re-add with the log.
