# Final review, 20ef24f7a2..65a0faf934 (read-only, code tracing, nothing built or flown)

## R1 MAJOR: a lost position estimate after touchdown steps the collective from zero/minimum to hover, on the ground
Where: `src/modules/mc_indi_control/IndiControlCycle.cpp:380-382` (`_touchdown.reset()`) with `:423-424`.
Sequence: land in INDI (land detector at maybe_landed/landed, collective 0), then for more than 1 s before the disarm
the position loop accepts no cycle: `v_xy_valid` false (optical flow close to the ground), so PositionControl rejects
and the output is held, or `vehicle_local_position` stops.
Trace: `positionLost(now)` true -> `_touchdown.reset()` (factor 1) -> thrust = `_hover_thrust * meanGain()` ->
allocator -> `runRate` publishes it (the mode stays active until the commander switches). Nothing else gates it:
`landed` only stops the rate loop increments, not the collective. `updatePosition` cannot restart the touchdown
while the output is held. Consequence: hover collective on a landed vehicle, level setpoint, no altitude control;
it can hop or lift until the failsafe mode takes over. The hover-on-loss path predates these commits; the touchdown
that it now undoes is new (a129c19bef). Traced, not run.
Smallest fix: delete the three lines `if (position_lost) { _touchdown.reset(); }`. `updateLandDetector`, called just
above on every rate cycle, already ends the touchdown once no land detector flag is set. A unit test that expects the
this tree, so re-run the host touchdown program with a position loss added.

## R2 MINOR: a slow commanded descent leaves the rate loop closed on the ground, and the docs do not say so
Where: `TouchdownState.hpp:95-101`; `IndiControlCycle.cpp:407`; `docs/en/flight_modes_mc/indi.md:275`.
Sequence: a companion lands with velocity setpoint vz = 0.2 m/s (below 1.1 x LNDMC_Z_VEL_MAX = 0.275), or with a position
setpoint only at ground level. No descent evidence, so no touchdown: no disarm, and `ground_contact` no longer stops the
torque increments. The docs name only the acceleration-only case. Consequence: the vehicle sits at minimum thrust with
integrating torque; with a low hover thrust, tipping cannot be excluded (not proven, not run).
Smallest fix (docs only): say on line 275 that any setpoint without a descent of at least that speed does the same.

## The 2 known MINOR (rekey_n1_n3.md)
- Thrust step when a touchdown stage ends: no fix before a push; it restores thrust, it does not cut it.
- Contact command near the maybe_landed threshold with very unequal gains: no fix before a push; it fails towards not
  disarming and needs a 0.5 / 1.0 gain spread.

## Traced, nothing found
- Zero base: unsaturated command unchanged; non-finite input still repeats the last command. Saturated roll/pitch scaling
  now acts on the whole request, as intended.
- Thrust limits x mean gain: `setLimits` cannot be rejected for gain in [0.5, 1.2] with sane MPC_THR_*; lost and contact
  thrust use the same units.
- Latch: set only while active (selected, armed, not killed), cleared when another mode is selected; `Landed` is excluded
  in that state.
- 100 ms timeout: the commander runs it only while armed and not landed; kill and mode exit give back the trajectory type.
- Rotor readiness, stale/lost timestamps (no underflow found), feedforward dropping and rotation into the body frame.

## Not covered
No build, unit test, host program or flight. Not reviewed: MeasuredRotor DShot frame rejection, SetpointHold,
EstimatorResets, message/parameter yaml wording, docs beyond the touchdown, reason and timeout lines, hover thrust
estimator behaviour during the contact stage, finding 23.
