# P12.C2 second key: allocator saturation (commit 559856b9ab)

Reviewed independently: code (worktree /tmp/indi_pr_control) against DECISIONS.md "D-PR3-C2", reference stock
ControlAllocationSequentialDesaturation (mixAirmodeDisabled, mixYaw, desaturateActuators) and PositionControl.cpp:168-180.
Unit tests built and run: unit-IndiAllocator (39), unit-IndiAccelControl (71), unit-IndiPositionLoop (62),
unit-IndiControlCycle (41), all pass on the unmodified commit.

## Verdict: AGREE WITH MINORS (one MAJOR integration finding to settle before flight)

Every requirement of D-PR3-C2 is implemented as written. The one MAJOR is not a deviation from the written text but
a consequence of it that the cycle does not compensate (F1). 0 BLOCKER, 1 MAJOR, 7 MINOR.

## 1. Requirement trace

| Requirement | Where | Result |
| --- | --- | --- |
| Base clamped per motor into [0, gain_i] | IndiAllocator.cpp:432-436 | OK |
| roll/pitch and thrust mixed together, only collective reduced, may go below the base collective | IndiAllocator.cpp:343-368 (fitCollective: `needed` starts at 0, so never increases), 447-466 | OK; reduction not limited by the base collective |
| roll/pitch scaled only if no collective reduction fits | 451-464 (scale 0 probe, then bisection on a convex, monotone feasibility set) | OK |
| yaw last, margin above the upper limit, collective gives it back, yaw scaled if still no fit | 468-495; margin on the upper limit only (479), as stock `_actuator_max += range * MINIMUM_YAW_MARGIN`; `needed` in fitCollective gives it back | OK, equals gain x 1.15 |
| priority roll/pitch > thrust > yaw | thrust only reduced to make room for roll/pitch (451); yaw scaled after, collective reduced again for it | OK |
| thrust ceiling MPC_THR_MAX, floor MPC_THR_MIN, margin MPC_THR_XY_MARG, read by the module | McIndiControl.cpp:107-109, McIndiControl.hpp:254-256, indi_accel_control.cpp:469-495 | OK; equals stock: z <= sqrt(max^2 - min(h, margin)^2), then h <= sqrt(max^2 - z^2); the tilt limit is also re-applied after z is lowered (480) |
| validation | indi_accel_control.cpp:44, IndiControlCycle.cpp:47,62 (finite, margin >= 0, min < hover < max) | OK |
| scale_thrust | 506-515: applied over requested absolute collective, 1 if not reduced | OK, reading consistent with msg comment |
| thrust_unachieved | 519: collective reduction > tolerance | OK |
| saturated | 520: clipped, collective reduced, any scale < 1 | OK |
| MC_INDI_THR_MIN removed | params yaml, 4040 airframe, docs; grep finds no remaining reference | OK |
| position loop anti-windup sees the ceiling | IndiPositionLoop.cpp:240 `thrust_limited` from accel output | OK |

## 2. Edge cases (traced)

| Case | Result |
| --- | --- |
| non-finite input | sanitised to 0 (403-419), `valid=false`; all outputs finite (constrain of finite values; quad-X check makes every `decrease(i)` > 0, so no inf*0) |
| geometry invalid | zero Output returned (394), valid=false |
| zero gain | impossible: _gain constrained to [kGainMin=0.5, kGainMax] (232, 327), init 1 |
| gain < measured | base clamped (435); covered by two tests |
| all motors saturated | collective reduced to give roll room (CollectiveGivesWayBelowTheBaseForRollPitch); no room at all gives scale 0 and clip flag |
| yaw only | scaled by bisection after the margin; tested |
| negative collective (increment takes motors below 0) | scale_roll_pitch 0, yaw 0, clipped at 0, saturated=true; not tested (F5) |
| bisection | 8 steps, `low` only moves on a fitting scale, so the result always fits; resolution 1/256 |
| invalid allocation published | u_cmd always in [0,1] (501-502); a flagged `valid=false` command is still published by publishMotors (McIndiControl.cpp:477), unchanged from before C2 |

## 3. Findings

| ID | Severity | Where | Evidence |
| --- | --- | --- | --- |
| F1 | MAJOR | IndiControlCycle.cpp:295-311 with IndiAllocator.cpp:435 | The cycle builds the increments against the unclamped filtered base (`torque_base`, `thrust_z_base` from `u_base`), the allocator then adds them to the base clamped to [0, gain]. With base above gain the command is B^-1 x target + (clamped - base), i.e. lower than the target by the excess on every such motor (example: base 0.95, gain 0.8, target state 0.6 -> state 0.45). C1's invariant "unsaturated command delivers the rate-law torque and position thrust whatever the base" (test IndiControlCycleTest UnsaturatedCommandDeliversTheTorqueOfTheRateLawWhateverTheBase) no longer holds for base > gain, and no cycle test covers it. The allocator tests pass increments relative to the clamped base, so they cannot see it. Bounded by (u_meas - gain) and closed by the measurement loop, but it biases collective and torque exactly in the case the clamp targets. Fix: compute `torque_base`/`thrust_z_base` from the base clamped with `_allocator.gain()` (or have the allocator take the target instead of increments), and add a cycle test with base > gain. Owner decision if it is accepted as is. |
| F2 | MINOR | IndiAllocatorTest.cpp:444 | MeasuredStateAboveTheGainDoesNotLatchTheIncrements passes with the base clamp removed (mutation): the new collective reduction already brings the state to the limit. Only OneMotorMeasuredAboveItsGain... (468) fails then. The named latch case is therefore not discriminating by itself. |
| F3 | MINOR | IndiAllocator.cpp:451-464 | roll and pitch share one scale; stock desaturates roll then pitch separately (pitch only sees what roll left). Documented in spec as "roll/pitch scaled"; acceptable, but not a mirror. Stock also centres with a second half step (`0.5 * gain`) which is not reproduced. |
| F4 | MINOR | IndiAllocator.hpp:67-68 | kCollectiveMinEffect is relative to the largest effect (0.2 x max), stock uses an absolute 0.2 on the mix entry. Equivalent for normalised quad X, differs for other scalings; doc comment line is wrapped oddly. |
| F5 | MINOR | IndiAllocatorTest.cpp | No test for a negative collective increment (motors below 0 at scale 0), nor for thrust_unachieved/scale_thrust semantics when the requested collective is ~0 (scale_thrust 0 branch, 513-514). |
| F6 | MINOR | indi_accel_control.cpp:480, IndiAllocator.cpp:493, IndiAllocator.hpp:104, IndiControlCycle.cpp:62, IndiPositionLoop.cpp:168, IndiPositionLoopTest.cpp | Lines above 120 columns (122-124 with tab = 4). C1 minors already routed such lines to C8. |
| F7 | MINOR | msg/IndiControlStatus.msg:25 | `thrust_scale` comment still says "priority scale applied to the collective thrust demand"; semantics changed to applied/requested absolute collective. Routed to C8 with the other msg comments. |
| F8 | MINOR | McIndiControl.cpp:107-109, McIndiControl.hpp:254-256 | The module reads MPC_THR_MIN/MAX/XY_MARG, which belong to mc_pos_control's parameter file. McIndiControl is not compiled by the unit-test build (not by this review either), so the three reads and the board dependency (mc_pos_control must be in the same build) are untested. A SITL or board build of the module is needed before flight. |

Mutation checks on the allocator tests (each reverted, build and 39 tests re-run green at the end):
base clamp removed -> 1 test fails (F2); yaw margin 0 -> 4 fail; scale_thrust forced to 1 -> 3 fail; collective allowed to
increase -> 8+ fail. Ceiling and xy margin tests (IndiAccelControlTest.cpp:213, IndiPositionLoopTest.cpp:574) assert the
margin value, the whole-demand-kept case and the no-margin case, so removal of the margin would fail them.

## 4. F-10 comments

No project ids (D-.., C2, gate, freeze, owner, session ids), no indi_flight paths in added lines (grep clean). Comments
are short and name behaviour. The words "stock" appear (indi_accel_control.cpp:471 and the header), which refers to PX4
and is fine. Names are explicit (`reduction_roll_pitch`, `scale_yaw`, `thrust_unachieved`); `unused` out-parameters
(451-463, 493) are slightly opaque but local.

## Implementer notes vs key 2

(Added after the verdict above was written.)

The two UNVERIFIED readings of C2_IMPL.md (read only after the verdict above).

1. Yaw margin as g_i x 1.15. Agree. Stock `mixYaw()` raises `_actuator_max` by `(max - min) * MINIMUM_YAW_MARGIN` (0.15)
   for the yaw desaturation only; with the range [0, g_i] that is g_i x 1.15 on the upper limit and nothing on the
   lower limit, which is what IndiAllocator.cpp:479 does. The only alternative (0.15 of the unit range, independent of
   the gain) would let a motor with g_i = 0.5 exceed its delivered limit by 0.15 g_i x 2, which is not what stock does
   for a range that is the motor's real range.
2. scale_thrust as applied over requested absolute collective. Agree. The old reading (fraction of the thrust
   increment) is undefined once the collective goes below the base (the applied increment is then negative, or the
   requested increment is zero), so only the absolute ratio stays meaningful and monotone in [0, 1]. Gain learning
   uses `saturated`, which is set whenever the collective is reduced (IndiAllocator.cpp:520), as it was with
   scale_thrust < 1 before, so that behaviour is unchanged.

The implementer's break-check table agrees with my mutations (including the finding that the uniform latch test does
not catch a missing clamp, F2). Its "McIndiControl not compiled" note is F8. It does not mention F1.
