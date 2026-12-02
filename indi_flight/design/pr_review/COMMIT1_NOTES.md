# Commit 1 notes: measured rotor torque/thrust in control_allocator

Commit e375ef913a `feat(control_allocator): publish torque and thrust of the measured rotor speeds`.

## Files
msg/ActuatorTorqueMeasured.msg (+thrust_body[3], +num_rotors); src/modules/control_allocator/: MeasuredRotorControl.{hpp,cpp}
(new, pure class), MeasuredRotorControlTest.cpp (new), ControlAllocator.{hpp,cpp}, CMakeLists.txt, module.yaml
(CA_ROTOR_W_MAX rad/s default 0, CA_RPM_FRZ_T s default 0.5). mc_indi_rate_control untouched: it still publishes the topic
(two publishers until commit 2, accepted; its messages carry thrust_body = 0, num_rotors = 0).

## Review items
- A1: no shadow. `ControlAllocator` is a friend of `ControlAllocation`; it passes `_effectiveness`, `_actuator_trim`,
  `_control_allocation_scale` of `_control_allocation[0]` to `MeasuredRotorControl::compute()`. Lib zero diff. Because the scale
  is lazy, `_allocation_current` is cleared when a matrix is set or the instance is recreated and set after allocate();
  until then the message is published with valid = false.
- A2: computed and published on each esc_status update. A callback is registered only while CA_ROTOR_W_MAX > 0
  (`update_esc_status_callback`, also on parameter changes). Run() takes an esc-only branch (no torque setpoint pending and the
  last full run < 40 ms ago, so the 50 ms backup stays pending) that updates and publishes only this topic: no extra
  actuator_motors publication, no backup rescheduling. Otherwise the full Run also polls esc_status after publishing.
  Consumer-side delay: the value now reaches the rate loop one esc_status after the sample, the same as today's poll in its Run.
- A3: thrust column not uniform: thrust is the allocator's own attribution. Test `Symmetric...` : -thrust_z = mean(u) to 1e-5
  on the x500 quad; `UnequalThrustCoefficients...`: equals getAllocatedControl() and differs from mean(u) by > 1e-3.
  Sign: `mean_u = -thrust_body[2]`. Commit 2 must compare to IndiEscThrust (valid flag now covers all rotors of matrix 0).
- A4: ordering = column i is motor i (motors lead matrix 0, single matrix only; otherwise valid = false). Matrix is read after
  the failed-column and 0.05 row zeroing. Motors in `_handled_motor_failure_bitmask` are not required (no longer invalid).
  Test `HandledMotorFailure...`.
- A5: answered with a new field `num_rotors` (motors of matrix 0). With CA_ROTOR_W_MAX = 0 the topic is not published, so the
  arming check in commit 2 must read CA_ROTOR_W_MAX itself for the "not configured" event and use num_rotors +
  motor_valid_mask otherwise. Event text naming MC_INDI_W_MAX is still in the rate module (commit 2).
- A6: compute+publish only in the esc-only branch or after a full Run when esc_status was updated (`_esc_status_sub.update`),
  so a backup Run never republishes a sample. Cost: one 6x16 matrix-vector product per esc_status, only with W_MAX > 0.
  Consumers must check `timestamp_sample` freshness: after telemetry stops nothing is published.
- A7: two publishers accepted by the task; commit 2 removes the rate-module one.

## Tests (functional-MeasuredRotorControl, 15, all pass) and break-checks
Each break applied to MeasuredRotorControl.cpp, test rebuilt, failures listed, source restored.
- scale dropped: 3 fail (RotorSpeedsGiveAllocated, SymmetricQuad, UnequalThrustCoefficients)
- thrust rows read wrong: same 3 fail
- ignored mask unused: HandledMotorFailure fails
- missing motor counted valid: 6 fail (incl. MissingMotor, FrozenRpm)
- sample age check removed: 2 fail; negative rpm accepted: 1 fail; dropped frame used: 1 fail
- enabled() guard removed: 1 fail (test first feeds valid samples, then sets W_MAX 0); frozen motor still used: 4 fail
- frozen without command variation: 2 fail; latch not cleared by rpm change: 4 fail; arming edge no restart: 1 fail
- frozen while disarmed: survived when only one of two guards removed (compute() also gates on armed); both removed: 1 fail
Logs: scratchpad breakcheck.log / breakcheck2.log (not kept in the repo).

## Build and run (indi_project/docker/run.sh, existing build dirs in the repo)
- `make px4_sitl_default`: [1474/1474] rc 0, 0 warnings. `ninja functional-MeasuredRotorControl` in build/px4_sitl_test.
- Passing: functional ActuatorEffectivenessHelicopter 1, Rotors 4, ControlAllocationSequentialDesaturation 20, IndiErpmArmingCheck 5,
  IndiMeasuredTorque 23, MeasuredRotorControl 15; unit ControlAllocationPseudoInverse 5, IndiAccelControl 63, IndiEscThrust 10,
  IndiInjection 10, IndiInjectionStep 8, IndiPosInjection 12, IndiRateFeedforwardGate 6, IndiRateSetpointSource 3,
  IndiRateSetpointWatchdog 6, IndiStageMode 15, IndiTorqueStampTracker 6, indi_rate_control_test 77, rate_control_test 1.
- Format: Tools/astyle/check_code_style.sh on the 5 C++ files: clean. F-10 grep on added lines: no hits.
- Zero diff: `git diff main --stat -- src/lib/control_allocation src/modules/mc_rate_control src/modules/mc_att_control src/modules/commander` prints nothing.

## Unverified
- The ControlAllocator wiring (callback registration, esc-only Run branch, publish) has no unit test and no SITL flight: build only.
  A SITL run with CA_ROTOR_W_MAX set and ESC rpm telemetry should confirm the topic rate and valid = true.
- NuttX targets not built. Hexarotor/VTOL not exercised (VTOL: valid = false by design).
- No other publisher of this topic is arbitrated while both rate module and allocator publish (mixed valid/thrust fields).

## Key 2 fixes
- MINOR 1: ActuatorTorqueMeasured.msg comment: published only on new ESC telemetry, valid does not expire, consumers check the age of timestamp_sample.
- MINOR 6: Sample member u renamed thrust_normalized (hpp, cpp), no logic change.
- MINOR 5: new test TorqueAndThrustAreEvaluatedRelativeToTheActuatorTrim (nonzero trim, expected = effectiveness * (u - trim) scaled, and differs from untrimmed).
- Result: functional-MeasuredRotorControl 16 pass (was 15) via indi_project/docker/run.sh; astyle check clean.
- Break-check: trim subtraction removed in compute(): the new test fails, other 15 pass; restored, 16 pass.
