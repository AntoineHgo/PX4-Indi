Key 2 of d56ef37328

# Verdict: AGREES

Findings: 0 BLOCKER, 0 MAJOR, 4 MINOR. Unit-IndiPositionLoop: 48/48 pass on the unmodified tree; tree left clean (git status empty).

## Checks against the specification

1. Reach while inactive: YES. McIndiControl.cpp:589-592 (`_acceleration_sub.update` then `sampleSpecificForce`) sits after the only early returns that precede it (should_exit, registration, `_mode_id == -1`, lines ~516-540) and before the `!_mode_active || !gyro_updated` return (~line 629). Run() is driven by the always-registered gyro callback plus ScheduleDelayed, so the average is fed while the mode is inactive. It is not a single sample at entry (only before the module is registered).
   The sample of the entry cycle is already in the average when enterMode() runs, because the update comes before the entry branch.

2. Time base (McIndiControl.cpp:590, IndiPositionLoop.cpp:82-92):
   - First sample: `_last_acceleration_sample_us` = 0 gives a huge dt, but `_seed_force_valid` is false, so the sample is taken as the average. Correct.
   - Backwards time: uint64 subtraction wraps to ~1.8e13 us, float dt ~1.8e7 s, > 0.1 s, restart. Correct.
   - dt > 0.1 s restarts; dt == 0 also restarts (see MINOR 2).
   - The weight dt/(tau+dt) is the exact backward-Euler first order step and is stable for any dt up to the gap limit.
   - Non-finite samples return before touching `_last_...` use: the loop ignores them, but McIndiControl still advances `_last_acceleration_sample_us` (correct, dt then spans the dropped sample, at most one gap).

3. Rotation lag bound (tau 30 ms, body frame average, 1 g, constant roll rate w):
   w = 200 deg/s = 3.49 rad/s, w*tau = 0.105. The filtered vector has a phase lag atan(w*tau) = 6.0 deg and an error magnitude g*w*tau/sqrt(1+(w*tau)^2) = 1.02 m/s^2, tangential. After rotation with the entry attitude this is a ~1.0 m/s^2 horizontal demand error (about 6 deg of tilt), and the magnitude shrinks by only 0.5 %.
   It is about 1 m/s^2 against the 3-5 m/s^2 (norm up to 7+ in the test) of a single sample, so it does not defeat the change. It matters only for entry during fast rotation, which a position mode entry rarely has. The error scales linearly with the rate (100 deg/s gives 0.5 m/s^2). The demand then converges under the entry jerk limit, so it is a transient.

4. Tests: they assert what they claim. Mutations (edit, rebuild, run, `git checkout -- .` after each):
   - M1 filter reset from the state sample: EntrySeedIsTheAverage... FAILS (bumpless check).
   - M2 demand from the state sample: EntrySeedIsTheAverage... and SpecificForceSamplesIgnore... FAIL.
   - M3 no gap restart: SpecificForceSamplesIgnore... FAILS.
   - M4 identity rotation of the seed: EntryDemandStartsAtTheAccelerationOfATiltedAndYawedAttitude FAILS.
   - M5 non-finite check removed: SpecificForceSamplesIgnore... FAILS.
   Every mutation is killed by at least one new test. Weak spots are in MINOR 3.

5. Style: no project ids or paths in code, comments short, names explicit (units in names). OK apart from MINOR 4.

## MINOR

1. IndiControlCycle.hpp:133 / McIndiControl.cpp:468 / IndiPositionLoop.cpp:100,109. `_cycle.reset()` (kill or disarm, `reset() = enter(EntryState())`) is documented as "zero motor state and an identity attitude", but the position loop now seeds the filter and demand from the stored average once it is valid, with identity attitude, so the reset state is no longer the zero one. Harmless, since the next enter() reseeds, but the doc comment is no longer true. Either say so in the comment or clear `_seed_force_valid` in a reset without a measurement.

2. IndiPositionLoop.cpp:86. `dt_s == 0` (duplicate `timestamp_sample`, for example a republished sample) restarts the average to one raw sample, losing the filtering at exactly the wrong moment. Ignoring `dt_s == 0` (return without restart) and restarting only for dt < 0 or dt > gap would be more robust. Negative dt cannot occur from the uint64 path (it wraps to a huge dt), so the `dt_s > 0` clause is the only practical effect. Low probability.

3. IndiPositionLoopTest.cpp:1277-1319, 1321-1342. (a) The bumpless assertion has tolerance 0.1 m/s^2 and is not run with a tilted attitude; the tilt test (M4) only checks the demand, not the filter equality. (b) The gap test uses only dt = 1 s; dt = 0 and the exact 0.1 s boundary are not covered. (c) No test covers the Run() glue (timestamp delta and feed while inactive) since McIndiControl has no unit test; check 1 rests on code reading only.

4. IndiPositionLoop.cpp:48 comment: "about the delay of the acceleration filter of the INDI law" is vague; the 30 ms is a design choice (noise versus the rotation lag in check 3). A short note on the trade-off, or a mention in the commit, would help the upstream reviewer. Optional improvement beyond the spec: rotating each sample to the world frame with the attitude of that sample before averaging removes the rotation lag error entirely. Not needed for this commit. Also the docs link `parameter_reference.md#MC_INDI_ENT_JERK` (docs/en/flight_modes_mc/indi.md:89) relies on the generated reference containing the parameter; I did not verify the anchor (generated file).
