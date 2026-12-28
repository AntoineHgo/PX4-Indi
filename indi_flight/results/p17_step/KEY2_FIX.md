# Independent review: jerk feedforward fix (/tmp/indi_pr_control, uncommitted diff)

Verdict: no BLOCKER. One MAJOR to fix, or to accept in writing, before the freeze.
Method: reading only. No replay, build, test run or flight. Paths are under `src/modules/mc_indi_control/` unless given.

## MAJOR

1. `IndiAccelControl/IndiAccelControl.cpp:192-193`: the interval is floored only at kMinDt (0.1 ms), and some
   stamps are arrival times, not sample times.
   - MAVLink stamps on receipt (`src/modules/mavlink/mavlink_receiver.cpp:1342,1466`).
   - uXRCE-DDS uses arrival time when the client stamp is 0, or lies ahead of the PX4 clock
     (`Tools/msg/templates/ucdr/msg.h.em:172-174`).
   - Failure case: 50 Hz offboard ramp of 5 m/s^3 (0.1 m/s^2 per sample) on a link that delivers in pairs 1 ms apart,
     with a position cycle between the two. Jerk = 0.1/0.001 = 100, clamped to 50 m/s^3 (10 times the true value).
     It is HELD until the next sample, about 39 ms, so much of it passes the low-pass. At hover, 50/9.81 = 5 rad/s,
     so omega_ff reaches the 3 rad/s clamp.
   - This is a new exposure: the old code divided by loop time, never less than one position period.
   - Smallest change: floor the interval at the loop `dt` (`math::max(interval, dt)`). It bounds the case above to
     10 m/s^3 at a 100 Hz loop and adds no phase dependence for streams slower than the loop. Streams faster than the
     loop are under-read on their short intervals. This departs from the specification in that case only.
   - No effect on FlightModeManager setpoints, stamped at a regular publish (`FlightModeManager.cpp:363`).
   - Add a test with two samples stamped 1 ms apart.

## MINOR

2. `IndiAccelControl.cpp:212`: a stream that repeats each value (100 Hz publisher fed by a 50 Hz planner) never changes
   twice in a row, so its jerk is always zero. The old code gave the slope. This follows the specification; know it
   before choosing the flight setpoint source.
3. `IndiAccelControl.cpp:219-222`: a stream slower than 10 Hz (SetpointHold accepts up to 200 ms age) always gets zero
   jerk, because every gap clears `_a_ff_prev_changed`. Near 10 Hz, stamp jitter switches the jerk on and off.
4. `IndiAccelControl.cpp:173-185` (older than this diff): `resetJerkHistory()` leaves `_jerk_difference_filtered`.
   A `setFilter()` between reset and the first update re-seeds `_lpf_j` with the previous cycle's jerk (same file, end
   of `setFilter`). Fix: `_jerk_difference_filtered.zero();`.
5. `IndiPositionLoop.hpp:98` and `IndiAccelControl/IndiAccelControl.hpp:107`: "changes with every new setpoint/sample"
   omits that the held setpoint is 0. Suggest "time of the setpoint sample, 0 for a held setpoint".

## Checked, no defect found

- NaN axis and its return; follow -> hold (stamp goes to 0: jerk 0); equal or backward stamps (no division, no jerk).
- reset(): stamp, age, valid and changed flags are all cleared. A held setpoint after reset stores nothing.
- hold -> follow: the first sample gives no jerk. The second, if it differs, gives the slope between the two real samples.
- Loop skipping samples (stream faster than loop): change over stamp difference stays the right average slope.
- Estimator reset re-base changes position and yaw only, not the stamp or acceleration.
- `SetpointHold::select` and `IndiPositionLoop::update` are the only production path to `a_ff`. Trajectory jerk is not
  copied, as before; the entry-limit `j_ref` still overrides.
- Cycles that return before `updateJerkDifference` give a longer stamp interval later, hence a smaller jerk, not a spike.
- Style: no project ids, dead members or new includes. I see no clearly smaller diff with the same behaviour.
