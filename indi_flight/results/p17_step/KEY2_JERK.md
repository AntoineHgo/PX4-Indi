# Key 2: leftover jerk feedforward and the roll/pitch step overshoot

Script: `indi_flight/bench/key2_jerk_leftover.py` (`--selftest` passes). Run with `/usr/bin/python3`, no flights.
Code read on `/tmp/indi_pr_control` (`pr/indi-control`); `IndiAccelControl.cpp`, `IndiPositionLoop.cpp` and
`McIndiControl.cpp` are unchanged since 4d47c8d3.

## Code claim: CONFIRMED

- `McIndiControl.cpp:447-452` copies position, velocity, acceleration, yaw and yawspeed, not `jerk`.
  `IndiPositionLoop::Input::Setpoint::jerk_m_s3` stays NaN, so the difference is used for every source.
  In the topic the field is 0 (offboard), not NaN.
- `updateJerkDifference()` holds the last difference for `kJerkHold`: 101 ms after detection (9 loops), then a
  10 Hz second-order low-pass. `omega_ff = j . y_b / c` is added to the rate setpoint in `IndiRateLoop.cpp:106-111`.
- Setpoints arrive every 20.0 ms, loops run every 11.25 ms. The last ramp increment is 0.0677 m/s^2 (jerk 4 and 8),
  so the leftover is 6.02 (1 loop) or 3.01 (2 loops) m/s^3.
- The feedforward is not logged. The jerk is replayed. The loop interval is also read directly from
  `indi_control_status.acceleration_setpoint`, and it agrees with the replay.

## Flights (jerk 4, overshoot key 1 filtered, leftover in m/s^3, duration 101 ms on all)

| flight | 4d47c8d3 (`p16_refly`) | 95a59131 (`p12_step`) | 688d81b6 (`r3f_688d`, the "v4" columns) |
|---|---|---|---|
| roll s1 | 15.01 / 3 | 22.39 / 6 | 13.77 / 3 |
| roll s2 | 14.10 / 3 | 23.66 / 6 | 24.03 / 6 |
| roll s3 | 14.72 / 3 | 23.79 / 6 | 22.98 / 6 |
| pitch s1 | 23.45 / 6 | 14.89 / 3 | 13.91 / 3 |
| pitch s2 | 23.68 / 6 | 23.05 / 6 | 15.05 / 3 |
| pitch s3 | 22.63 / 6 | 14.60 / 3 | 13.81 / 3 |

The leftover separates the groups on 18 of 18 (9 high, 9 low). `build/p12_step` is not the set behind the v4
columns. Jerk 8 (not grouped): 43.7 to 56.2 %, leftover 6 (one flight 10.1).

## Causal claim: CONFIRMED for the vehicle attitude, about half of the scored group difference

Model: one axis, attitude P 9, rate loop first order 8.5 rad/s plus 10 ms, linear drag from the log with INDI
compensation, the logged loop times and setpoints. No parameter fitted for this comparison.

| high group minus low group | flight | model, present hold | model, jerk ends at the ramp |
|---|---|---|---|
| tilt acceleration, peak difference [m/s^2] | 0.158 (truth attitude) | 0.157 | 0.008 |
| tilt overshoot up to ramp end + 0.45 s [points] | 4.9 (35.4 - 30.5) | 5.9 | 0.0 |
| overshoot of linear acceleration [points] | 8.9 (23.3 - 14.4) | 4.7 to 6.0 | -0.5 to -1.4 |

Model linear-acceleration overshoot, high / low (three rate-loop settings):
hold 16-17 / 11-12 %, jerk ending at the ramp 5-7 / 6-8 %, exact jerk 3-5 / 4-6 %, no feedforward 0 / 0 %.

- The leftover of 3 costs about 5 points too, the leftover of 6 about 10 to 11.
- Without the leftover: flight minus the model change gives about 10 % (low) and 13 % (high), still above 5 %.
  The model alone gives 5 to 8 %.
- About 4 points of the group difference and 6 to 7 points of the level are in the truth linear acceleration and not
  reproduced by the model. A lever-arm term would fit this; not checked here.
- Limits: absolute model tilt overshoot is high with the hold (42 / 36 % vs 35 / 31 % flight). With a free
  rate-loop fit per flight, single tilt traces fit the cut variant better (rms 0.11-0.15 m/s^2) than the hold
  (0.15-0.24). The group difference, which cancels common model error, matches only with the hold.
- "Jerk ends at the ramp" is an oracle. A causal fix cannot know the ramp has ended before one setpoint period.

## Who uses the difference path

All sources, because `jerk` is never read: offboard, flight-mode-manager modes (auto, position, altitude), the hold.
Only the entry limit (`limitDemand`) supplies its own jerk. A change to the function therefore reaches every gate
row with a changing acceleration setpoint. A change that reads `trajectory_setpoint.jerk` would give zero
feedforward in offboard (field 0, not NaN).

One log each in `build/p16_refly` (changing finite acceleration while INDI is active):

- G3: lemniscate (150 runs of `g3/`, one `g3b_abort93` log checked). The one-corner and one-lhs `g3b` logs checked
  had no acceleration setpoint.
- G4: cruise quiet, typical, harsh. Not hover.
- G5: g52, g53m, g55 o2 to o7, lem6. Not g53h, vstep.
- r6: g57, g59k (these also have non-zero `jerk` in the topic on 30 % and 22 % of messages).
- G2: the roll/pitch acceleration step. Not the yaw step.
- N rows: not checked (`n5_en1` has no `indi_control_status`; `rc*` and `linkq*` have no active INDI samples).
