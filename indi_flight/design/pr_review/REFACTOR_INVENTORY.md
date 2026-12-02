# Refactor inventory (read-only mapping, S271)

Paths relative to repo root. "fork" = src/modules/mc_indi_pos_control (MIPC = McIndiPosControl.cpp),
"stock" = src/modules/mc_pos_control (MPC = MulticopterPositionControl.cpp). PositionControl, GotoControl and Takeoff
are NOT copied: the fork links the stock libraries (mc_indi_pos_control/CMakeLists.txt:63-66), so PositionControl has
zero diff today and the refactor needs none.

## 1. Fork vs stock mc_pos_control

MIPC::Run (781-1138) is a copy of MPC::Run with the edits below. Everything not listed (goto control, vehicle
constraints, takeoff state, tilt slew, decaying velocity limits, z_deriv velocity blend, offboard want_takeoff,
skip_takeoff, takeoff status publication, mode-change setpoint clear) is identical to stock.

| # | Fork behaviour | Fork ref | Stock equivalent | Port into mc_pos_control? |
|---|---|---|---|---|
| 1 | INDI stage, after `_control.update`, edits `local_pos_sp.thrust` and `att_sp` via `ControlMath::thrustToAttitude(thr_vec, yaw_sp)` | MIPC 1056-1090, runIndiStage 112-421, thrust-to-att 342-347 | none | YES, this is the new code (gated by MPC_* param) |
| 2 | StageMode Bypass/Indi/IndiModelAccel/Hold, selected by `selectStageMode` | IndiStageMode.hpp:43-70; MIPC 235-243 | none | YES (header-only, move as is) |
| 3 | want_indi = armed && (pos or vel or climb flag) | IndiStageMode.hpp:73-76; MIPC 1035-1038 | none (stock runs whenever `flag_multicopter_position_control_enabled`) | YES. Note INDI also runs in altitude/climb-rate modes via `z_only` (deriveZOnly, 107-110): stock mc_pos_control runs only with multicopter_position_control_enabled (MPC 448, 458: the same gate the fork keeps, MIPC 891), so the stage sits inside the same block; z_only only changes which output the stage replaces |
| 4 | Ground / ramp: `model_force = !flying \|\| ground_contact \|\| maybe_landed` selects IndiModelAccel (modelled specific force, measured accel ignored) | IndiStageMode.hpp:88-91; MIPC 1040-1041; used 238-243, 300-306, 384 | Stock zeroes the setpoint with `[0,0,100]` accel when `not_taken_off \|\| flying_but_ground_contact` (MPC 523-530); same in fork 955-963 | model_force flag must be ported; the idle setpoint logic is already stock |
| 5 | Ramp: min thrust 0 until flying, so library limit = `flying ? MPC_THR_MIN : 0`; tilt limit passed in is the slewed value | MIPC 190-192, 966-975, 1090 (`_tilt_limit_slew_rate.getState()`) | stock computes the same values (MPC 531-546 area) and calls `_control.setThrustLimits/TiltLimit` | no, only pass the same numbers to the stage |
| 6 | Blend hold on the ground: `landed \|\| maybe_landed \|\| model_acc` | MIPC 320-321 | none | YES |
| 7 | Hold: zero-order hold of last INDI att/thrust (`storeHeld`, `_held_*`), hold fallback `holdFallbackThrust` (0 on ground, hover thrust in flight), hold -> run resets | MIPC 369-402, 434-451; IndiStageMode.hpp:109-112, 126-128 | none (stock never holds; `_control.update` failure goes to failsafe setpoint) | YES |
| 8 | Reset triggers: arm/disarm edge (`resetStageState`, 423-432), position control entry (`_pos_entry_pending`, refreshes held setpoint from current attitude and collective, 213-231), hold -> run, estimator reset (`_indi_jerk_reset_pending`) | MIPC 802-808, 818-823, 877-879; IndiStageMode.hpp:114-124 | none | YES |
| 9 | FailsafeSetpoint.hpp: pure function copy of `generateFailsafeSetpoint` rule table, only a header + unit test; MIPC `generateFailsafeSetpoint` (1140) wraps it | FailsafeSetpoint.hpp:36-109; MIPC 1140-1165 | MPC 667-716 is the same rules (stop and wait, blind land, blind descent) | NO, stock already has it. Drop FailsafeSetpoint.hpp (and its test) |
| 10 | EkfResetDetect.hpp (counter-change detector for xy, z, vxy, vz, heading) feeds `_indi_jerk_reset_pending` | EkfResetDetect.hpp:1-68; MIPC 869-879 | stock `adjustSetpointForEKFResets` (MPC 718) shifts the setpoint only; it does not tell the stage. | YES (small, needed for jerk-history reset). Keep `adjustSetpointForEKFResets` stock |
| 11 | SetpointExtrapolation: p += v dt + a dt^2/2, v += a dt of a copy of the held trajectory setpoint, capped at TRAJECTORY_STREAM_TIMEOUT_US, passed to `setInputSetpoint` | SetpointExtrapolation.hpp; MIPC 1012-1013 | none: stock `setInputSetpoint(_setpoint)` (MPC 579) | DECISION for the owner. It changes the PositionControl input (all modes, even with INDI off), not the INDI stage. Port only if behind the same flag, or drop |
| 12 | Jerk feed-forward: `_accel_feedforward_mps2 = _setpoint.acceleration` (after takeoff and failsafe edits, 1088); library differences it (`updateJerkDifference`, kJerkHold 0.1 s); `j_ref = NaN` so `trajectory_setpoint.jerk` is deliberately NOT used (MIPC 311-314) | MIPC 1088, 306-316; indi_accel_control.hpp:75, 103-105, 232 | none | YES: stage needs the setpoint acceleration (the `_setpoint` member, not the PositionControl-internal value) |
| 13 | IndiRateFeedforward publication: `rate_ff.valid = _omega_ff_valid`, `omega_ff` from the library, published right after `vehicle_attitude_setpoint`, every cycle; valid only when `mode==Indi && !model_force && flying && !landed && !z_only && finite` | MIPC 1107-1116, 331-333; msg/IndiRateFeedforward.msg | none | YES (message stays; publish in mc_pos_control after the att setpoint publish at MPC 643) |
| 14 | Velocity integrator: `_control.resetIntegral()` before `update` when want_indi (1049-1051) and after when `_indi_active` (1092-1095), so MPC_*_VEL_I_ACC never reaches the output | MIPC 1049-1051, 1092-1095 | stock lets the integrator run (PositionControl.cpp:204) | YES, see 3. Uses public `PositionControl::resetIntegral()`, no PositionControl change |
| 15 | Hover thrust: `setHoverThrust(hover)` only, no `updateHoverThrust` integrator shift; `hover_thrust = (flying && estimate valid) ? estimate : MPC_THR_HOVER` is also passed to the stage as thrust model `g/hover` (190-191) | MIPC 844-852, 946-948 | stock: `_control.updateHoverThrust(hte.hover_thrust)` shifts `_vel_int(2)` (MPC 424-430, PositionControl.cpp:75-92); `setHoverThrust(MPC_THR_HOVER)` when not flying (MPC 514) | YES. With the integrator zeroed every cycle the stock shift is harmless, but the stage needs `hover_thrust` as its model; keep the stock `updateHoverThrust` call, add a local copy of the same value (valid flag + value) |
| 16 | Gains: `setPositionGains(MC_INDI_XY_P, MPC_Z_P)`, `setVelocityGains(MC_INDI_XY_VP / MPC_Z_VEL_P_ACC)` (replace MPC_XY_P and MPC_XY_VEL_P_ACC) | MIPC 118-122 (offset in parameters_update, file lines ~591-596) | stock uses MPC_XY_P, MPC_XY_VEL_P_ACC | after the refactor MC_INDI_XY_P/VP vanish unless kept; see 6 |
| 17 | `trackDegraded` 0.5 s warning for IndiModelAccel/Hold (not on planned ground/ramp model force) | MIPC 453-472 | none | optional, small |
| 18 | Stage status: `indi_pos_status` publish each cycle | MIPC 326-340, 394-397; msg/IndiPosStatus.msg | none | YES for the logger/analysis, owner decides name |
| 19 | Subscriptions only the stage uses: vehicle_attitude, vehicle_acceleration (also a ScheduleOnInterval callback; native-rate force filter fed every wakeup, `pollAcceleration` 90-110, `Run` 817, registerCallback unregister at 783-786), vehicle_thrust_setpoint (`_collective_command`), esc_status, control_allocator_status, hover_thrust_estimate | MIPC 78-110, 125-146, 190-212 | stock mc_pos_control is scheduled on vehicle_local_position only | YES, includes the need to wake on vehicle_acceleration (native-rate filtering) or accept decimated accel (behaviour change, flag it) |
| 20 | Injection (`IndiPosInjection`) on the commanded acceleration | MIPC 261-285, 313-318 | none | sysid only, see 8 |

Things that change PositionControl semantics (flag): only items 11 (input extrapolation, if kept) and 14/15 (integrator
zeroing, bypassing the hover-shift). All are callers of public PositionControl API; no edit to src/modules/mc_pos_control/PositionControl.

## 2. IndiAccelControl library (src/lib/indi_accel_control)

Library only, no uORB, no params (indi_accel_control.hpp header comment lines ~40-50). Static memory.

Inputs (struct Input, hpp:91-113) and where the fork gets them:

| field | source |
|---|---|
| p, v | not used with `accel_only=true` (fork sets accel_only, MIPC 288) |
| q (body->world) | vehicle_attitude (MIPC 78-85) |
| f_b (specific force, body) | vehicle_acceleration.xyz, filtered also at native rate through `sampleSpecificForce(f, dt)` (MIPC 90-110) |
| f_b_valid | false in IndiModelAccel (library substitutes delayed modelled force) |
| mean_u, mean_u_valid | mean rotor thrust from esc_status via IndiEscThrust (MIPC 133-139, 303-304); this is the item moving to control_allocator |
| alloc_saturated | control_allocator_status: `!thrust_setpoint_achieved` or any `actuator_saturation[0..3]`, age <= 200 ms (MIPC 168-179, 305) |
| a_ref | `local_pos_sp.acceleration` after `_control.update` (+ injection) (MIPC 186, 310) |
| a_ff | trajectory setpoint acceleration (MIPC 1088) |
| j_ref | NaN (library differences a_ff) |
| yaw_ref | yaw of `att_sp.q_d` (MIPC 194) |
| dt | `stageDt(raw_dt)`, raw_dt from vehicle_local_position.timestamp_sample (MIPC 815-816) |
| z_only, thrust_dir | `deriveZOnly(flags)`, `local_pos_sp.thrust` (MIPC 289-296) |

Setters per cycle / on param update: `setThrustModel(g/hover, 1)` (MIPC 186-187), `setLimits(MPC_XY_VEL_MAX, MPC_Z_VEL_MAX_UP, MPC_Z_VEL_MAX_DN, tilt_limit_rad, thr_min(0 on ground), MPC_THR_MAX)` (188-190), `setFilter(rate, MC_INDI_POS_LPF)` with a 5-cycle rate hysteresis (148-165), `setMeasurementDelay(MC_INDI_POS_DLY)`, `setBlendTimeConstant(MC_INDI_POS_TB)`, `setBlendHold`, `setAppliedThrust` (output-point injection only). `setGains` is not called in the fork (accel_only).

Outputs (struct Output, hpp:116-128): `q_d`, `yawspeed_ff`, `thrust` (normalised collective), `omega_ff`, `a_c`, `a_f`, `t_f`, `t_c`, `j_used`, `jerk_from_difference`, `blend`, `blend_frozen`; the fork builds the att setpoint from `t_c / (g/hover)`.

State to reset: `reset(f_b, coll_cmd, mean_u)` (keeps blend) on arm/disarm edge, position-control entry, Hold -> run, and every Bypass cycle (MIPC 267-281, 410-418); `resetJerkHistory()` on any EKF reset counter change (MIPC 283-285); `resetBlend()` on arm/disarm (MIPC 424). Landed/ramp: `setBlendHold(landed || maybe_landed || model_acc)`, `f_b_valid=false` on ground/ramp, `mean_u_valid=false` there too (MIPC 301-306, 320-321).

Parameters the fork reads for the stage: MC_INDI_POS_LPF, MC_INDI_POS_DLY, MC_INDI_POS_TB, MC_INDI_W_MAX (rate control param, read by handle, MIPC ~600-604 `_w_max_handle`), plus stock MPC_THR_HOVER/MIN/MAX, MPC_XY_VEL_MAX, MPC_Z_VEL_MAX_UP/DN, MPC_TILTMAX_*. MC_INDI_XY_P/VP replace stock gains. Injection: MC_INDI_PINJ_* (sysid).

## 3. Hook point in stock mc_pos_control (src/modules/mc_pos_control/MulticopterPositionControl.cpp)

- `_control.update(dt)` and failsafe fallback: 606-629. `getLocalPositionSetpoint` 635, publish 637; `getAttitudeSetpoint` 641, publish 643. Insert the stage between 629 and 635 (the fork does the same, after getAttitudeSetpoint: MIPC 1081-1090), i.e. after both getters, before the publishes.
- Takeoff ramp: `updateTakeoffState` 501, flags 505-507, ramp edits 509-534, `updateRamp` 575. Landed: `_vehicle_land_detected_sub.update` 421, `ground_contact` 507, `[0,0,100]` idle setpoint + `resetIntegral` 523-530. Failsafe: generateFailsafeSetpoint 667-716 (calls 454, 624); EKF reset adjust 446, 718.
- Vector `_hover_thrust_estimate` read at 424-430 (`hte.valid`, `hte.hover_thrust`): add a member copy for the stage.
- Velocity integrator: PositionControl::_vel_int, integrated at PositionControl.cpp:204 inside `_velocityControl` (143), applied at 150 (`+ _vel_int`), clamped at 146, shifted by `updateHoverThrust` at 75-92, zeroed by public `resetIntegral()`/`resetIntegralXY()`. Skip by flag: call `_control.resetIntegral()` before `_control.update` when the INDI stage wants to run (as MIPC 1049-1051) and again after it when the stage was active (1092-1095). No PositionControl edit. Caveat: the first call zeroes the integrator including the z-axis one, which the fork accepts.
- Scheduling: stock `MulticopterPositionControl` schedules on vehicle_local_position only (MPC 64, 382); the stage needs vehicle_acceleration samples at native rate (MIPC 90-110, 817), see item 19.

## 4. Measured torque and collective thrust

Collective thrust, IndiEscThrust (src/modules/mc_indi_pos_control/IndiEscThrust.hpp:36-100, header-only, pure):
`meanRotorThrust(esc_status, rotor_w_max)`: rpm_max = w_max * 60/(2 pi); for each esc entry whose `actuator_function`
is MOTOR1..4, requires the online bit and `IndiRateControl::normalisedThrustFromRpm(rpm, rpm_max)` (src/lib/indi_rate_control,
u = (w/w_max)^2 with a plausibility check); valid only if all four motors are seen; thrust = mean of the 4. Hard-wired to
4 motors. Freshness 100 ms (`isFresh`, MIPC 115). Param: MC_INDI_W_MAX (a rate-control param, read by `param_find`,
MIPC 56, 604). No CA_* use. Consumer: `in.mean_u/mean_u_valid` (MIPC 303-304) and the `reset()` seed.

Measured torque, IndiMeasuredTorque (src/modules/mc_indi_rate_control/IndiMeasuredTorque.{hpp,cpp}):
per-motor sample store (u = (w/w_max)^2, fresh <= 20 ms `SAMPLE_MAX_AGE_US`, dropped frames detected by `esc_errorcount`
increment keep the old timestamp, plausibility `MAX_OMEGA_RATIO` 1.5), frozen-rpm detection (rpm bit-identical for
`MC_INDI_ERPM_FRZ` s while the command from `actuator_motors` varied by more than `FROZEN_CMD_VARIATION` 0.02; latched until
the rpm changes or disarm), then torque = `IndiControlAllocation::getControlFromActuators(u)` =
`(effectiveness * (u - trim)).emult(control_allocation_scale)` (IndiMeasuredTorque.cpp:49-54, the same expression as
`ControlAllocation::getAllocatedControl`, src/lib/control_allocation/control_allocation/ControlAllocation.hpp:146-153).
Effectiveness comes from the rate module's own `ActuatorEffectivenessMultirotor _effectiveness` (McIndiRateControl.hpp:144,
CA_ROTOR* geometry), rows with all |e| <= 0.05 zeroed as in the allocator (IndiMeasuredTorque.cpp:63-75), refreshed in
`updateMeasuredTorqueEffectiveness` (McIndiRateControl.cpp:147-163). Inputs: `actuator_motors` (cpp 177-185), `esc_status`
(187-207), `flag_armed`, MC_INDI_W_MAX, MC_INDI_ERPM_FRZ. Output: `actuator_torque_measured` (msg/ActuatorTorqueMeasured.msg:
torque[3], valid, motor_valid_mask, motor_frozen_mask, timestamp_sample), only while MC_INDI_W_MAX > 0 (cpp 167-221).

Frozen-rpm detection lives in IndiMeasuredTorque (setMotorCommand/setArmed/frozen window). It needs the per-motor command
(actuator_motors) and the armed state. The eRPM arming check (IndiErpmArmingCheck, McIndiRateControl.cpp ~225-300) takes the
same IndiMeasuredTorque object (`evaluate(measured, now, MC_INDI_ERPM_TO, armed)`), so it moves with it, or must be rewritten
against the new topic (valid, per-motor masks, age of timestamp_sample).

control_allocator today (src/modules/control_allocator/ControlAllocator.{cpp,hpp}):
- NO esc_status subscription (grep: none). `actuator_motors` is a publication (hpp:214); the commands are in
  `_control_allocation[i]->getActuatorSetpoint()`, published in `publish_actuator_controls` (cpp ~751-776).
- Effectiveness per matrix: `config.effectiveness_matrices[i]`, `config.trim[i]`, `config.linearization_point[i]` in
  `update_effectiveness_matrix_if_needed` (cpp 483-620), passed to `_control_allocation[i]->setEffectivenessMatrix(...)` at cpp
  612-613 after the failed-motor column zeroing (565-576) and the 0.05 row zeroing (594-608). CA_ROTOR* are read by
  `ActuatorEffectivenessMultirotor` (created at cpp 220).
- Run loop is a callback on `vehicle_torque_setpoint` (cpp 96, hpp:205); status published at cpp 470-473.
- Natural place for the new topic: a plain `uORB::Subscription _esc_status_sub` polled in Run() right after
  `publish_actuator_controls()` (cpp 465), so the publish rate is the torque-setpoint rate.

Without touching src/lib/control_allocation: feasible. Public in the lib: `getAllocatedControl()`, `setActuatorSetpoint`,
`getEffectivenessMatrix()`; not public: trim, `_control_allocation_scale` (no getter), and `_actuator_sp` is protected
(friend class ControlAllocator, hpp:261). Options inside control_allocator: (a) a SHADOW `ControlAllocationPseudoInverse`
member given the same `setEffectivenessMatrix(...)` call at cpp 612 (identical trim and scale), then
`setActuatorSetpoint(u_measured)` + `getAllocatedControl()`; (b) a subclass like the fork's IndiControlAllocation, kept in the module.
Behaviour differences to flag: the allocator matrix includes the failed-motor column zeroing, the fork's private copy does not; the fork
uses matrix 0 only (VTOL not supported). MC_INDI_W_MAX would need a control_allocator param (module.yaml) or stay a rate-control param read by handle.

## 5. RateSetpointWatchdog and TorqueStampTracker

- RateSetpointWatchdog (mc_indi_rate_control/RateSetpointWatchdog.{hpp,cpp}): `update(last_rx, now, armed, uses_setpoint)`; stale
  when armed, on the non-acro rate branch, and no `vehicle_rates_setpoint` for > MC_INDI_SP_TO (default 0.5 s, yaml 230-242) or none
  ever. Effect: `wd.zero_rates` zeroes `_rates_setpoint`, thrust setpoint held, PX4_WARN "rate setpoint timeout, rates zeroed, thrust
  held" (McIndiRateControl.cpp 494-532), `rate_sp_stale` in indi_rate_status (cpp 389); also feeds IndiRateFeedforwardGate (507), the
  source mask (517) and the step-injection gate (361). Stock mc_rate_control has no equivalent (it keeps the last setpoint).
- TorqueStampTracker: records timestamps of the module's own `vehicle_torque_setpoint` publishes (cpp 575); a received message whose
  timestamp is not among the last few own ones is "foreign"; flag set on it, cleared after CLEAR_COUNT consecutive own ones (cpp 449-457,
  status `foreign_torque_pub` cpp 390). Effect: warning every 2 s plus the status flag; no control change.
- Evidence of firing in gate flights: none found. indi_flight/results/stage3_s59/hover_items23/README.md:17-24: rate_sp_stale 0 of 65046
  and 0 of 65181 samples, foreign_torque_pub 0, no "rate setpoint timeout" in either px4.log; results/g3_telfrz_s185/README.md:21,33:
  rate_sp_stale 0. The same README (stage3_s59) lists the triggering paths (stop mc_att_control in flight, start mc_rate_control while INDI
  runs) as "Not covered here (G5)"; I did not confirm that a later gate exercised them. The "watchdog" in GATES.md:730,923 is the flight
  harness height/tilt watchdog, unrelated. Bounded search (4 greps), may miss logs that are not text.

## 6. Parameters

| param | yaml default | bench/params/quad5in_indi_defaults.params | 4040_gz_quad5in | stock default |
|---|---|---|---|---|
| MC_INDI_XY_P | 1.2 (mc_indi_pos_control_params.yaml:50-60) | not set | not set | MPC_XY_P 0.95 (mc_pos_control/multicopter_position_control_gain_params.yaml:15-20) |
| MC_INDI_XY_VP | 2.4 (yaml 61-72) | not set | not set | MPC_XY_VEL_P_ACC 1.8 (same yaml:35-40) |
| MPC_XY_P, MPC_XY_VEL_P_ACC | stock | not set | not set (airframe sets MPC_THR_HOVER 0.137, MPC_THR_MIN 0.05, NAV_DLL_ACT 2, CA_*, MC_INDI_W_MAX 2700, MC_INDI_ACT_TC 0.033, MC_*RATE_*, MC_ROLL/PITCH_P 8, MC_YAW_P 3) | 0.95 / 1.8 |
| MC_INDI_POS_EN | 0, reboot required | 1 (line 38) | not set | n/a |
| MC_INDI_POS_LPF / DLY / TB | 10.0 Hz / 1 / 0.3 s | same (39-41) | not set | n/a |

So the INDI xy gains used in every gate flight are 1.2 / 2.4, which is 26 % and 33 % above the stock 0.95 / 1.8, and no file in the
quad5in setup moves them. The refactor needs an owner decision: keep a second pair of values (MPC_* new params), or re-test at stock gains.
Gains are set in `parameters_update` (MIPC ~592-597); the stage only sees them through the P/D feedback inside `a_ref`.

MC_INDI_ID_OK (mc_indi_rate_control_params.yaml:75-86, default 0; McIndiRateControl.cpp:100-102): 0 = physical parameters not identified,
MC_INDI_K_R/K_P/K_Y (rate bandwidth gains) are applied at 0.5x via `indiEffectiveGainK(K, id_ok == 1)`; 1 = gains as set. No other reader in
src. Defaults file sets 0 (line 15; comment says bench runs set 1). Stays in rate control; not touched by the refactor.

## 7. One-liners

- IndiRateFeedforwardGate (mc_indi_rate_control): allows adding `omega_ff` (roll, pitch) to the rate setpoint only if the message is valid, younger than 5 cycles of the 100 Hz loop, not landed, not acro, and the setpoint watchdog has not tripped. Stays; its watchdog input disappears.
- IndiRateSetpointSource (header-only): bit mask of rate-setpoint source flags (attitude, rates, manual, offboard, stale, omega_ff_on); a change restarts the rate setpoint lead (McIndiRateControl.cpp 517-523). The stale bit goes with the watchdog.
- IndiStageMode (mc_indi_pos_control/IndiStageMode.hpp): Bypass/Indi/IndiModelAccel/Hold enum plus pure helpers (computeWantIndi, useModelledForce, deriveZOnly, isZeroThrustDir, holdFallbackThrust, reset-edge predicates, stageDt). Moves with the stage.
- IndiErpmArmingCheck (mc_indi_rate_control): refuses arming unless every motor has a fresh rpm sample and MC_INDI_W_MAX and rotor geometry are set. YES it uses the external-component arming-check API: McIndiRateControl.cpp ~228-300 publishes `register_ext_component_request` (register_arming_check = true), reads `register_ext_component_reply`, answers `arming_check_request`; mc_nn_control/mc_nn_control.cpp and mc_raptor/mc_raptor.cpp both use register_ext_component_request (grep). Commander untouched. The registration handling moves with the measured-torque object, or into control_allocator.

## 8. Sim and sysid only files (git diff --stat main...HEAD, src msg ROMFS boards)

- Sysid injection (on target, but sysid in purpose): src/modules/mc_indi_rate_control/IndiInjection.{hpp,cpp}, IndiInjectionStep.{hpp,cpp}, IndiInjectionTest.cpp, IndiInjectionStepTest.cpp; src/modules/mc_indi_pos_control/IndiPosInjection.{hpp,cpp}, IndiPosInjectionTest.cpp; params MC_INDI_PINJ_*, MC_INDI_INJ_*. Wiring: McIndiRateControl.cpp 116, 355-361; MIPC 261-285, 313-318.
- Sim only: src/modules/simulation/gz_bridge/{GZBridge.cpp,GZBridge.hpp,GZMixingInterfaceESC.cpp,GZMixingInterfaceESC.hpp,module.yaml,server.config}; src/modules/simulation/sim_scenario_player/{CMakeLists.txt,Kconfig,SimScenarioPlayer.cpp,SimScenarioPlayer.hpp}; msg/SimGroundTruth.msg, msg/SimScheduleApplied.msg; ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in, airframes/CMakeLists.txt, init.d-posix/rcS (+6, starts sim_scenario_player); boards/px4/sitl/default.px4board (+3).
- Shared wiring edited by the fork: ROMFS/px4fmu_common/init.d/rc.mc_apps (MC_INDI_EN selects mc_indi_rate_control, autotune guard, MC_INDI_POS_EN selects mc_indi_pos_control; the last branch goes with the refactor), src/lib/CMakeLists.txt (+2), src/modules/logger/logged_topics.cpp (+4), msg/CMakeLists.txt (+6); msgs ActuatorTorqueMeasured, IndiPosStatus, IndiRateFeedforward, IndiRateStatus.
- Tests that leave with removed code: pos: EkfResetDetectTest, FailsafeSetpointTest, IndiEscThrustTest, IndiPosInjectionTest, IndiStageModeTest, SetpointExtrapolationTest; rate: IndiMeasuredTorqueTest, IndiRateSetpointWatchdogTest, IndiTorqueStampTrackerTest, IndiErpmArmingCheckTest (some move rather than leave).

## Unverified

- Line numbers in McIndiRateControl.cpp 225-300 (arming check block) and the IndiMeasuredTorque frozen-window functions are approximate.
- Not checked that `flag_multicopter_position_control_enabled` is true in every mode where want_indi is true; both modules use the same gate, so no gap is expected.
- Stock MulticopterPositionControl.hpp members (for the vehicle_acceleration subscription and scheduling) were not read.
- Whether the SP_TO watchdog or foreign flag fired in a gate flight other than the READMEs found; the search was bounded.
