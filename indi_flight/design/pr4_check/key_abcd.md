# PR #4 second key, groups a to d (20ef24f7a2..fe55de27b5), 2026-12-27

"run" = host programs on an export of fe55de27b5 (bench/pr4_review plus small variants, /tmp/indi_key/prog), simple
rigid body, ideal estimator, ported land detector: they show a mechanism, not gate evidence. "read" = code only.
Paths are under src/modules/mc_indi_control unless stated.

## Findings

| # | Verdict | Where | Evidence |
|---|---|---|---|
| 1 | fixed | IndiControlCycle.cpp `updateRate`, zero `u_meas` | run: random_upsets 0/200 in all five cases, unsaturated_sync and latch_cases pass. read: allocate() has no model fallback when `u_meas_valid` is false; priority stays roll/pitch > thrust > yaw |
| 4 | fixed | IndiAllocator.cpp `largestScaleInBetween`, `allocate` | read: with a zero base scale 0 fits for any thrust in range, so the 1/8 grid is hardly reachable from the cycle |
| 2 | fixed | McIndiControl.cpp:249-257 | read: Landed is reported only while not (mode active and armed) |
| 3 | partly | TouchdownState.hpp; IndiControlCycle.cpp `rate_input.landed` | contact without a commanded descent is ignored (read). A false contact during a descent now removes all torque: N2 |
| 30 | fixed | docs/en/flight_modes_mc/indi.md | read. The text does not say that the touchdown can be missed (N1) |
| 5 | fixed | src/lib/indi_accel_control/indi_accel_control.cpp:383-452 | run: 49.7 deg at a 45 deg limit (47.3 with ff off), 33.8 at 30 deg (32.0): the residual the review accepted |
| 18 | partly | IndiPositionLoop.cpp `holdOutput` | held output: fixed (read). A position loop that stops being run keeps the last ff: N3 |
| 19 | fixed | IndiRateLoop.cpp:108-120 | run: rate stays at the 60 deg/s limit, errors small with ff on. read: R(q)^T R(q_d) applied to setpoint-frame rates, sign right |
| 20 | fixed | IndiControlCycle.cpp:456-465 | run: 0 rate setpoint kick in both orders, 30 and 90 deg, level and tilted |
| 7 | fixed, but causes N1 | IndiControlCycle.cpp end of `updateRate`; IndiPositionLoop.cpp `updateThrustModel` | run: thrust_unit publishes the command. N1 |
| 10 | fixed | IndiAllocator.hpp `setHoverThrust` | run: weak_motor learns 0.7 at hover 0.100 and 0.137, tilt at most 20 deg |
| 8 | fixed | IndiControlCycle.hpp `RotorSpeedReadiness` | read only |
| 11 | fixed | IndiControlCycle.cpp blend `u_model + w (meas - u_model)` | read only |
| 12 | fixed | McIndiControl.cpp `input.dshot` | read: src/drivers/dshot/DShot.cpp:1068 sets the DSHOT type |

Finding 7, gain drift (read): no unwanted feedback. The collective is incremental, so a wrong `hover_thrust * gain`
scales the vertical loop gain and leaves no static offset. Gain not yet learned at entry (1.0, true 0.8): loop gain
1.25 times until learned. Sag after entry: loop gain falls with the gain. Position lost: target/gain is the latched
command, as the stock controller would hold it.

## New defects

### N1 BLOCKER: touchdown missed with a light hover command and a motor gain below 1 (run)
The position loop floors the DELIVERED thrust at MPC_THR_MIN, so the motors are commanded MPC_THR_MIN / gain, and that
command is now what is published (fe55de27b5). The land detector needs thrust <= THR_MIN + 0.6 (hover - THR_MIN)
for `ground_contact`, so TouchdownState never starts when 0.12 / gain is above it (hover 0.137: gain below about 0.92;
hover 0.16: below about 0.85).
Run (0.7 m/s descent to the ground): hover 0.137 gain 0.9 and hover 0.16 gain 0.8: ground_contact, touchdown,
maybe_landed, landed all never, motors stay at 0.133 / 0.150. Same code with the detector fed the delivered thrust (the
old publication): all reached, landed 1.17 s after contact. Gain 1.0, or hover >= 0.2: reached.
Effect: vehicle on the ground, rate loop not told it is landed, no disarm: findings 2/3 again. Battery sag is enough.
Fix: scale the position-loop limits by the gain (`thrust_min * _motor_gain`, `thrust_max * _motor_gain`), so that the
command floor is MPC_THR_MIN as in stock. Run with thrust_min scaled: all cases land, 1.17-1.18 s. Add a test with
gain < 1 and hover 0.137.

### N2 MAJOR: a false ground contact during a descent leaves the vehicle without any attitude control (run, flag forced)
On activation the rate increments are zeroed at once and the collective ramps to 0; with airmode off the trim torque goes
with it. Before this PR the collective stayed, and the held torque with it.
Flag forced during a 0.7 m/s descent, roll trim 0.03, hover 0.137: 0.1 s -> 34 deg; 0.2 s -> 85 deg, 1.9 m drop;
0.3 s -> 180 deg, 7.8 m. Trim 0.01: 26 deg at 0.2 s, 54 deg at 0.3 s. Hover 0.5: at most 15 deg.
The real detector clears the flag only after |vz| > 0.25 m/s: with the ramp that is about 0.16 s plus estimator lag
(estimate, not run), so the range that matters is reachable. It needs a false contact first (updraft or ground effect
holding |vz| small at low throttle, or a stuck vz estimate).
Fix to try (not run): while only `ground_contact`, ramp to MPC_THR_MIN and keep the rate loop closed; zero thrust and
set `landed` in the rate loop from `maybe_landed`. Or at least say in the docs that attitude control stops.

### N3 MINOR: feedforward and touchdown freeze when the position loop is not run (read)
`updatePosition` runs only on a new local position (McIndiControl.cpp, `_position_updated`). If the topic stalls, the
last rate and yaw-rate feedforward stay applied, and the touchdown state is not re-evaluated, for up to
kPositionLossMax_us = 1 s. Fix: zero both in `updateRate` when `_position_output_time_us` is older than a few periods.

Not covered: no SITL/Gazebo run, no unit test suite run, groups e to h.
