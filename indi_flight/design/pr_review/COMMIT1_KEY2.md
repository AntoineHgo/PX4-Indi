# Commit 1 (e375ef913a) second key: code vs specification

Reviewed by reading ControlAllocator.{cpp,hpp}, MeasuredRotorControl.{hpp,cpp}, the test, msg, module.yaml against
REFACTOR_DESIGN A + A1/A2 and review items A3-A7, and against the old IndiMeasuredTorque / McIndiRateControl::updateMeasuredTorque.
COMMIT1_NOTES.md read only after the findings below were formed; its claims hold. Nothing was built or run.

## Checked and found correct
- Math: effectiveness, trim and scale are the live `_control_allocation[0]` members, read after its allocate() (flag
  `_allocation_current`); the formula `(E * (u - trim)).emult(scale)` is the body of getAllocatedControl() with the measured u.
  Row zeroing, failed-column zeroing, dropDependentAxes and the lazy normalisation scale are inherited. Servo columns stay at trim.
- Mapping: `actuator_function - MOTOR1`, `esc_online_flags` bit j, rpm * 2pi/60, u = clamp((omega/omega_max)^2, 0, 1) are line for
  line the old code. Motors lead matrix 0 (type loop order), so column i = motor i.
- Timing (A2): ScheduleNow does not cancel the hrt backup call (ScheduledWorkItem.cpp), so the esc-only branch leaves the 50 ms
  backup pending as the comment says. Branch needs no torque setpoint pending, so no stock allocation is skipped; a setpoint that
  arrives meanwhile re-queues the item. Command time is actuator_motors.timestamp (same hrt base as esc.timestamp); commands are
  fed before the samples of the same run, as the old module did.
- PID (W_MAX = 0): `enabled()` short-circuits the esc branch, command feed and compute; callback never registered
  (unregisterCallback on a never-subscribed node is a no-op); topic never advertised. Behaviour, scheduling and outputs are
  identical to stock. Only new state: `_last_full_run` and `_allocation_current` writes, two params, one static class.
- Zero diff vs main confirmed for src/lib/control_allocation, mc_rate_control, mc_att_control, commander (empty `git diff main --stat`).
- F-10: added lines contain no project ids, indi_flight/indi_project paths, owner/gate/freeze words. Only grep hits are licence text.

## Findings
### MINOR-1 ControlAllocator.cpp:853-900: `valid` cannot expire without a publication
Evidence: topic is published only on esc_status updates (A6). If telemetry stops or one ESC stops, the last message keeps
`valid = true`; the old module recomputed every rate cycle and dropped to invalid after 20 ms. msg/ActuatorTorqueMeasured.msg says
nothing about this. Fix: add one line to the msg ("consumers must age-check timestamp (or timestamp_sample); nothing is published
after the telemetry stops") and make commit 2 apply ERPM_TO to `now - timestamp_sample` (notes A6 already say so).

### MINOR-2 ControlAllocator.cpp:884: single-matrix VTOL / helicopter airframes get valid = true
Evidence: guard is `_num_control_allocation == 1`; tiltrotor and helicopter have one matrix, so torque is evaluated with the tilt
or swash servos at trim while the notes say "VTOL: valid = false by design". Spec says "Matrix 0 only (no VTOL)". Fix: also require
`!_is_vtol` (or the multicopter effectiveness source) or state in CA_ROTOR_W_MAX long description that it is for multicopters only.

### MINOR-3 MeasuredRotorControl.cpp:145 (`omega >= 0`): reverse-rotation motors make the result invalid
Evidence: EscReport.esc_rpm is negative for reverse rotation; runtime-reversible (failure mode reverse-opposite) and CA_R_REV
motors then give u_valid = false, so `valid` falls to false (safe). If an ESC reports the magnitude only, u >= 0 has the wrong
sign for a negative command and `valid` stays true. Only `_handled_motor_failure_bitmask` is ignored, not `_runtime_reversible_bitmask`.
Fix: treat motors in `_runtime_reversible_bitmask | CA_R_REV` as not measurable (invalid), and say so in the doc comment.

### MINOR-4 ControlAllocator.cpp:326-332: stale-setpoint cadence changes with W_MAX > 0
Evidence: when no torque setpoint arrives, an esc update >= 40 ms after the last full run takes the full path (republishes
actuator_motors, status), so the backup cadence is up to 25 Hz instead of 20 Hz. Harmless (same values) and only with W_MAX > 0;
mention in the commit notes, no code change needed.

### MINOR-5 tests: wiring and scale/mapping coverage
Evidence: MeasuredRotorControlTest covers compute() well (x500 scale is about 0.31 roll/pitch, 0.0385 thrust, so a dropped or
swapped scale and a wrong motor index in compute() are caught; unequal-CT and failed-motor cases present). Not covered: esc_status ->
motor index (`actuator_function`), `esc_online_flags` bit j, `_allocation_current`, the esc-only branch, setMotorCommand feed
(notes confirm: build only). A nonzero trim is never tested (trim = 0), so a missing `- trim` on the u side would pass.
Fix: add a test with nonzero trim; move the esc_status -> setMotorSample loop into a small testable function (e.g.
`MeasuredRotorControl::updateFromEscStatus(const esc_status_s &)`) with one test using actuator_function = MOTOR3 first in the
report, and run one SITL check that the topic is valid at the esc rate before commit 2 relies on it.

### MINOR-6 MeasuredRotorControl.hpp:121 style
Evidence: member `float u` and local names `u` in tests; F-10 asks for explicit names. Fix: rename to `thrust_normalized`.

## Count
BLOCKER 0, MAJOR 0, MINOR 6.
