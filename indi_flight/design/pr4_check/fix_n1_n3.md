# Fix of N1, N2, N3 (key_abcd.md), 2026-12-27

Worktree /tmp/indi_upstream, pr/indi-control-upstream, 495b5515d9 -> dd4eb90006. Not pushed.

## Commits
- e4724ecfb9 N1: position loop thrust limits (and limit test of the integral) scaled by the mean motor gain, max
  capped at 1; applied in updateThrustModel(), so they follow the gain.
- e5af8e399f N2: contact stage (collective to a minimum, horizontal integral held, rate loop closed), landed stage on
  maybe_landed/landed (collective to 0, rate loop landed).
- dd4eb90006 N3: output older than 50 ms: rate and yaw-rate ff dropped; land flags evaluated in updateRate
  (RateInput gains ground_contact).

## Deviation from the plan (owner to confirm)
maybe_landed is NOT reached at MPC_THR_MIN: this mode has no climb rate control flag, so the detector needs
thrust <= MPC_MANTHR_MIN + 0.01 = 0.09, against a floor of 0.12 (run: maybe_landed never, lowest 0.120). A ramp to
MPC_THR_MIN would never land. The contact stage ramps to min(MPC_MANTHR_MIN, MPC_THR_MIN) = 0.08 by default
(existing parameters, MPC_MANTHR_MIN is newly read by the module).

## Before (495b5515d9) / after (dd4eb90006), bench/pr4_review law/touchdown_stages (new), host programs
| Check | Before | After |
|---|---|---|
| gain 0.8/0.9/1.0 x hover 0.137/0.16/0.2/0.5, landed | 9 of 12 (never: 0.137 g0.8, g0.9; 0.16 g0.8) | 12 of 12, 1.16 to 1.20 s after contact |
| false contact 0.1 / 0.2 s, 0.7 m/s down, trim .03, hover 0.137: max tilt | 25.9 / 85.3 deg | 0.0 / 0.0 deg |
| same 0.3 / 0.4 / 0.5 s | 180 deg | 0.0 deg, drop 0.13 / 0.24 / 0.39 m |
| false contact in hover, 0.5 s | no effect | no effect (cannot fail on the old code: guard only) |
| stalled position topic, yawing 1 rad/s: heading off q_d 0.9 s later | 20.1 deg | 0.5 deg |
| stalled topic in touchdown, flags lost | stays in touchdown | leaves, thrust back to 0.120 |

## Regressions (both trees)
- unsaturated_sync, random_upsets (0/200), weak_motor, sanity, heading_reset, wind_steady_state, ground_contact:
  identical. latch_cases passes (60 unsaturated steps, was 55).
- tilt limit (inc_max_and_jerk_ff): identical, 49.7 / 47.3 deg at 45, 33.8 / 32.0 at 30. The program no longer
  built on either tree (max_increment renamed); one line updated.
- held_ff_and_frame, stalled topic: tilt reached 57.0 -> 45.6 deg. touchdown.cpp false contacts: up to 146 -> 0.0 deg.
- astyle clean; modules__mc_indi_control builds in Docker (SITL).

## Not verified / limits
- No SITL/Gazebo flight, no unit test run, no NuttX build.
- The sim holds the vehicle level on the ground: rocking or a slope with the rate loop closed at 0.08, and
  maybe_landed flicker (collective then steps back from 0 to the contact value), are not exercised.
- Airframes with MPC_MANTHR_MIN 0 (e.g. 4020, 4041, 4052) get a contact minimum of 0: with airmode off a long false
  contact loses torque authority. Sim: 2.8 deg at 0.5 s, longer not run.
- docs/ not edited: the two stages and MPC_MANTHR_MIN need to be described there.
