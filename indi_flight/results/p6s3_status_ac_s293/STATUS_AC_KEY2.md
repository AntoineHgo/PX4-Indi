# Second review: acceleration_setpoint in indi_control_status, commit `9d52af48d5` (parent f65b3a6227)

Verdict: APPROVE. No BLOCKER, no MAJOR, 3 MINOR. Read-only review; break-check not re-run (build dir exists, README results taken as given).

## 1. Is the field the a_c the law uses
Yes. Trace: IndiPositionLoop.cpp:157 `acceleration_setpoint_m_s2 = accel_output.a_c`;
src/lib/indi_accel_control/indi_accel_control.cpp:360-364 computes a_c (accel_only: a_c = a_ref, NaN -> 0 at :328),
:427 `t_c = t_f + (a_c - a_f)` uses that same vector, :523 `out.a_c = a_c`. Nothing modifies a_c between :364 and :523.
- Not a pre-limit/pre-feedforward value: a_ref is PositionControl `_acc_sp` (PositionControl.cpp:265), which already holds
  the velocity P term plus the setpoint acceleration feedforward. Tilt and thrust limits act on `_thr_sp`/`body_z`
  (:166-223), never on `_acc_sp`; the lib saturation acts on t_c after a_c. Jerk feedforward goes only to omega_ff (:501-508).
- Not previous-cycle: copied in the same update() call that produced q_d/thrust.
- Msg comment is accurate. The commit body says "only the velocity limits shape it"; it also contains the setpoint
  acceleration feedforward (MINOR 3).

## 2. _position_accepted / held
`held` (IndiPositionLoop.hpp:120, .cpp:88-92) = update() rejected the inputs (bad dt, bad q, PositionControl invalid,
accel lib false) and returned the previous output. A held cycle repeats the last accepted a_c, and the rate loop keeps
using the same stored q_d/thrust (IndiControlCycle.cpp:165,187), so status and actuators stay consistent. No cycle shows
a value that is not the one in use. Before the first accepted cycle the status is NaN while the rate loop runs on the
reset q_d; this is the specified case. enter() clears the flag (:120) and re-seeds the output (:118), so re-entry is NaN
again (tested). Estimator resets: onAttitudeReset (:199-201) rotates q_d only, a_c is NED so it stays valid; position
reset does not touch a_c.

## 3. Status only
Confirmed from `git show 9d52af48d5`: production changes are one msg field, one bool, one const accessor reading
`_position_output`, one copyTo in publishStatus (McIndiControl.cpp:477). No write to controller state, no change to
updatePosition's return value or to any input of updateRate.

## 4. Tests
- IndiPositionLoopTest.AccelerationSetpointIsPositionAndVelocityErrorThroughTheGains: compares to
  Kv*(Kp*e - v) with independent arithmetic, so it fails if the plumbing reads a_f or a wrong field.
- IndiControlCycleTest.AccelerationSetpointIsNaNUntilThePositionLoopHasRun: fails if the accessor returns zeros or the
  flag is not reset on enter().
Gaps: MINOR 1 (no test that a held first cycle stays NaN), MINOR 2 (publishStatus copyTo not covered by a unit test).

## Findings
- MINOR 1: IndiControlCycleTest.cpp:412-427 never feeds a rejected (held) cycle, so the `!held` condition at
  IndiControlCycle.cpp:141 is untested (e.g. dt out of range right after enter() must stay NaN).
- MINOR 2: McIndiControl.cpp:477 is only compile-checked; a wrong copy there would pass all unit tests.
- MINOR 3: IndiControlStatus.msg:16 says "has run" but the NaN lasts until the first accepted (non-held) cycle; say
  "accepted". Commit body "only the velocity limits shape it" omits the setpoint acceleration feedforward.
- Style: names, short comments and the doc comment in IndiControlCycle.hpp:146 are fine; no project ids.
