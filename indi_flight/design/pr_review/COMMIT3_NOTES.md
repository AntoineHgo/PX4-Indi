# Commit 3 notes: INDI acceleration stage in mc_pos_control

Firmware commit f02f235959 `feat(mc_pos_control): add the INDI acceleration stage behind MPC_INDI_EN`.
Source of the behaviour: src/modules/mc_indi_pos_control/McIndiPosControl.cpp (runIndiStage 112-421, Run 781-1138). The design
note section B with the review resolutions B1 (full contract) and B2 (arming check) applies; MINORs of B3/B4 below.

## Files
- New: src/modules/mc_pos_control/IndiAccelStage.{hpp,cpp} (class IndiAccelStage : ModuleParams), IndiAccelStageTest.cpp
  (functional, 6 tests), multicopter_indi_params.yaml (MPC_INDI_EN; MC_INDI_POS_LPF/DLY/TB moved here from the fork yaml).
- Moved with git mv from mc_indi_pos_control (the fork still includes them through its include path to mc_pos_control):
  IndiStageMode.hpp + IndiStageModeTest.cpp (15 tests), EkfResetDetect.hpp + EkfResetDetectTest.cpp (5 tests). Their CMake
  test entries moved with them.
- Changed: MulticopterPositionControl.{hpp,cpp} (every addition inside `#ifdef MC_POS_CONTROL_INDI`), mc_pos_control CMakeLists
  (sources, yaml, IndiAccelControl dependency, tests only when the Kconfig symbol is set; PUBLIC compile definition so the
  functional test sees the same class layout), PositionControl.{hpp,cpp} (flag), PositionControlTest.cpp (+1 test), Kconfig,
  boards/px4/sitl/default.px4board (`CONFIG_MC_POS_CONTROL_INDI=y`; no board variant, that is commit 6).
- Fork (commit 4 removes it): Kconfig `depends on MC_POS_CONTROL_INDI` (it needs the moved yaml/headers), CMake lost the two moved tests,
  yaml lost MC_INDI_POS_LPF/DLY/TB. Behaviour of the fork is unchanged.
- Kconfig symbol is `MC_POS_CONTROL_INDI`, not `MODULES_MC_POS_CONTROL_INDI` as in the design: cmake/kconfig.cmake treats every
  `CONFIG_MODULES_*` entry as a module directory and stops with "Couldn't find path". Same pattern as EKF2_* options.
- Zero diff: mc_rate_control, mc_att_control, src/lib/control_allocation, commander, control_allocator, rc.mc_apps.

## Design points that differ from the written plan
- Hook order: stage runs after both `getLocalPositionSetpoint` and `getAttitudeSetpoint` (review B3 "call order"), before both
  publications. The two stock getters/publishes were reordered (get, get, publish, publish), content identical.
- Wake-up: IndiAccelStage owns the `vehicle_acceleration` SubscriptionCallbackWorkItem; the module registers it only when
  MPC_INDI_EN is 1 at start (`requested()` latched in init(); the parameter is reboot_required). With the stage off the module
  wakes on vehicle_local_position only, as stock.
- Measured collective: the stage reads `actuator_torque_measured.thrust_body[2]` (commit 1) in place of the fork's esc_status mean
  (IndiEscThrust). Valid = msg.valid && finite, fresh <= 100 ms by msg.timestamp (fork: esc_status age <= 100 ms).
- Gains: the stage uses the stock `MPC_XY_P` / `MPC_XY_VEL_P_ACC` of the shared PositionControl (design D; the fork used
  MC_INDI_XY_P/VP). Defaults differ (0.95/1.8 vs 1.2/2.4), so reproducing the fork needs those two set; P6 flies them.

## Row-by-row port table (REFACTOR_INVENTORY section 1, B and B1)
| # | Fork behaviour | Now |
|---|---|---|
| 1 | stage after `_control.update`, edits local_pos_sp.thrust and att_sp via thrustToAttitude | IndiAccelStage::update, same call (ControlMath::thrustToAttitude), same two outputs |
| 2 | StageMode Bypass/Indi/IndiModelAccel/Hold, selectStageMode | IndiStageMode.hpp moved as is |
| 3 | want_indi = armed && (pos or vel or climb) | computeWantIndi in the stage and in Run (integrator flag); stage sits inside the stock `flag_multicopter_position_control_enabled` block, as the fork |
| 4 | model_force = !flying or ground_contact or maybe_landed | useModelledForce(cycle.flying, ground_contact, maybe_landed); test GroundAndRampUseTheModelledForce |
| 5 | ramp: min thrust 0 until flying, slewed tilt limit | setLimits(..., cycle.tilt_limit_rad, flying ? MPC_THR_MIN : 0, MPC_THR_MAX); Run passes `_tilt_limit_slew_rate.getState()` |
| 6 | blend hold landed or maybe_landed or modelled accel | same expression |
| 7 | Hold (zero-order hold, storeHeld, fallback thrust, Hold -> run reset) | ported unchanged; test StaleAttitudeHoldsTheLastSetpoint |
| 8 | resets: arm/disarm, position-control entry, Hold -> run, estimator reset | onArmedChange (shouldResetStageState in Run), onPositionControlEntry (shouldResetOnPosControlEntry), shouldResetOnHoldToRun in update, onEstimatorCounters |
| 9 | FailsafeSetpoint | not ported: stock generateFailsafeSetpoint serves (B4); file stays in the fork until commit 4 |
| 10 | EkfResetDetect feeds jerk reset | EkfResetDetector inside the stage, fed from Run with the five vehicle_local_position counters; `adjustSetpointForEKFResets` stock |
| 11 | SetpointExtrapolation | not ported (no measured justification, B4); offboard re-flight list for P5/P6 |
| 12 | jerk feed-forward: a_ff = `_setpoint.acceleration`, j_ref NaN | `Cycle::accel_feedforward_mps2` = `_setpoint.acceleration` after the stock takeoff/failsafe edits; j_ref NaN; setFeedforward(true) |
| 13 | indi_rate_feedforward every cycle after the att setpoint publish, valid only for mode Indi && !model_force && flying && !landed && !z_only && finite | publishRateFeedforward(att_sp.timestamp), called right after the attitude publish, same validity expression |
| 14 | integrator zeroed before and after update when want_indi | `setVelocityIntegratorEnabled(!indi_wanted)` before `_control.update`, keyed on want_indi (B3) |
| 15 | hover thrust = flying && estimate valid ? estimate : MPC_THR_HOVER | same rule computed in Run into `Cycle::hover_thrust`; stock updateHoverThrust kept for PositionControl |
| 16 | gains MC_INDI_XY_P/VP | dropped here, stock MPC_XY_P/MPC_XY_VEL_P_ACC (see above) |
| 17 | trackDegraded 0.5 s warning | kept (text shortened) |
| 18 | indi_pos_status each cycle | kept, published by the stage (fields `inject`, `t_c_applied` = t_c, no injection) |
| 19 | subscriptions: attitude, acceleration, thrust_setpoint, esc_status, control_allocator_status, hover estimate | attitude, acceleration (callback only when enabled), vehicle_thrust_setpoint (collective), actuator_torque_measured (replaces esc_status), control_allocator_status (saturation, 200 ms), hover estimate copy in Run |
| 20 | injection (sysid) | dropped (feat branch only) |
| B1 | acceleration freshness hysteresis kAccRecoverTime 20 ms; stageIntervalOk/true dt; filter re-configuration hysteresis 5 cycles | ported (kAccelerationRecoverTime, kRateDeviationCycles) |
| B1 | z_only with zero thrust-direction fix | ported (deriveZOnly, isZeroThrustDir) |
| B1 | INDI thrust written into local_pos_sp.thrust (hover estimator, land detector read it) | ported; asserted in FlightReplacesPidThrustAndPublishesFeedforward |
| B1 | "INDI stage cond 0x.." info print (capped 20) | dropped (debug print, not a behaviour) |

## B2 arming check
IndiAccelStage::updateArmingCheck registers an external arming-check component the way mc_indi_rate_control and mc_nn_control do
(register_ext_component_request/reply, unregister on exit), and answers each arming_check_request with can_arm_and_run = an
`indi_rate_status` newer than 500 ms (or already armed). Event `mc_pos_control_indi_no_rate_controller` after 2 s of refusal,
every 10 s. Active only when MPC_INDI_EN was 1 at start. The rc.mc_apps start-time error print is commit 4 (rc.mc_apps untouched).

## MINORs handled (REFACTOR_DESIGN_REVIEW B3, B4)
- B3 scheduling: callback registered in init() only when enabled, unregistered in the should_exit path.
- B3 hover thrust rule stated and implemented (row 15).
- B3 integrator flag follows want_indi, default bit-identical (stock PositionControlTest and the functional test unchanged and pass).
- B3 call order: after both getters (design text said before getLocalPositionSetpoint; reality of the fork wins).
- B3 ramp/frames reuse stock takeoff state, tilt slew, [0,0,100] idle setpoint: no edit of Takeoff.
- B4 SetpointExtrapolation and FailsafeSetpoint not ported; P5/P6 re-fly the offboard cases.
- A/C/D MINORs: not in scope of this commit.

## Tests and break-checks (docker run.sh, build/px4_sitl_test)
New: functional-IndiAccelStage 6 (FlightReplacesPidThrustAndPublishesFeedforward, GroundAndRampUseTheModelledForce,
EstimatorResetClearsTheJerkDifference, StaleAttitudeHoldsTheLastSetpoint, DisarmedIsBypass, ArmingNeedsTheRateController);
PositionControlTest.VelocityIntegratorDisabledStaysZero (unit-PositionControl now 18, 17 unchanged).
Break-checks (break, rebuild, run, restore; final run all pass):
- round A, four breaks at once, exactly the four matching tests failed and the other two passed: INDI thrust not written to
  local_pos_sp (Flight...), estimator counters ignored (EstimatorReset...), want_active forced true (DisarmedIsBypass),
  arming always allowed (ArmingNeedsTheRateController); PositionControl `_vel_int.setZero()` removed: VelocityIntegratorDisabledStaysZero failed.
- round B, two breaks: model_force forced false (GroundAndRamp... failed), q_d not restored in Hold (StaleAttitude... failed); the other four passed.
Results: `make px4_sitl_default` rc 0, 0 warnings. ctest -R "Indi|indi|PositionControl|Takeoff|ControlMath|EkfReset|MeasuredRotor|ControlAllocat|
ActuatorEffectiveness|GotoControl": 25/25 pass (IndiStageMode 15, EkfResetDetect 5, IndiAccelControl 63, functional
MulticopterPositionControl 18, unit-PositionControl 18, all Indi* rate-side tests). Stage-off compile: MulticopterPositionControl.cpp
compiled with the compile command of px4_sitl_default minus `-DMC_POS_CONTROL_INDI`: rc 0 under -Werror. Format: Tools/astyle/check_code_style.sh clean on all changed C++.
F-10 grep over the added lines and new files: clean (only the licence text contains "OWNER").

## Unverified / remaining
- No SITL flight (separate task): the PID before/after flight with MPC_INDI_EN=0 and an INDI flight with 1 are not done.
- B2 handshake tested with a faked commander reply only. Not verified against a real commander: that indi_rate_status is
  published while disarmed (it is published from the rate loop whenever rates control is enabled), and the arming-denied event text in QGC.
- Board builds without the Kconfig symbol were not built (no ARM toolchain in the image); only the stage-off compile above.
- Stage-off path of the module is the stock code behind `#ifdef`; the stock functional test ran with the symbol set and MPC_INDI_EN=0.
- Gain defaults (see above) and MC_INDI_POS_* / MPC_INDI_EN names: renames and docs are commit 6; commit 4 must keep the
  MC_INDI_POS_* definitions in multicopter_indi_params.yaml when the fork yaml is deleted (they already live there).
- mc_indi_rate_control still publishes indi_rate_status only when it runs: MPC_INDI_EN=1 without MC_INDI_EN=1 is refused at arming, not at start.
