# P15: Gazebo comparison of the reviewed INDI branch, old head against new head (PR #4, item 7)

`new` = `/tmp/indi_upstream_c` (65a0faf934), `old` = `/tmp/indi_upstream_old` (20ef24f7a2). gz_x500 headless, parameters
of `bench/p15_fly/fly.py`, 2026-12-27. Commands run in `indi_flight/bench/p15_fly`; ulgs in `build/p15_fly/`.

## Flights
| Command (`./run.sh` + ...) | ulg | Outcome |
|---|---|---|
| `td1 new --scenario touchdown`, `td2 ...` (2) | td1, td2 | landed, auto disarm |
| `tdold old --scenario touchdown` | tdold | no auto disarm, mode flapped INDI/Return, forced disarm |
| `yaw1 new --scenario yaw_step`, `yawold old ...` | yaw1, yawold | converged, landed |
| `fast1 new --scenario fast_entry`, `fastold old ...` | fast1, fastold | entry refused, landed |
| `smoke1`, `new2 new`, `new3 new` | smoke1, new2, new3 | smoke pass |
| `old1 old`, `old2 old`, `old3 old` | old1, old2, old3 | smoke pass |
| `rpmnew new --scenario rpm_loss --param SYS_FAILURE_EN=1`, `rpmold old ...` | rpmnew, rpmold | Return, landed before re-entry could be tried |
| same + `--param MIS_TAKEOFF_ALT=30`: `rpmrenew new`, `rpmreold old` | rpmrenew, rpmreold | Return, re-entry tried (below) |
| `spnew new --scenario sp_stop`, `spold old ...` | spnew, spold | stayed in INDI, stopped, resumed |
| `cli1 new --entry cli` | cli1 | smoke pass |
| `s1k20 new --param MC_INDI_K_R=20 --param MC_INDI_K_P=20 --param MC_INDI_K_Y=20` | s1k20 | smoke pass |

`proof_1.ulg` and `head_65a0faf934.ulg` are also in `build/p15_fly/`; no command or log was found for them, not used.
Driver change: `rpm_loss` now watches 3 s (was 10 s) after the failure and records the mode 3 s after the rpm returns.

## Before / after
| Scenario | old | new |
|---|---|---|
| Touchdown (z setpoint to 1 m below ground) | ground_contact set and cleared about every 0.9 s, motors 0 to 1.0, max tilt 4.9 deg, up speed 0.10 m/s, INDI/Return flapping, forced disarm (n=1) | landed 0.82 s after contact, disarm at 2.83 s, max tilt 0.03 deg, no bounce (n=2) |
| Yaw step 120 deg + 3 m | error 0.024 m, max tilt 38.5 deg | error 0.047 m, max tilt 39.4 deg |
| Entry at about 31 deg tilt | refused, stayed OFFBOARD, max tilt 43.4 deg | same |
| rpm loss: exit to Return | 0.24 s | 0.22 s |
| Re-entry, rpm still lost | refused | refused |
| rpm back | **returns to INDI by itself** (0.2 s after the rpm is back) | stays in Return |
| Same mode selected again | not applicable | refused |
| Loiter selected, then INDI | not applicable | accepted |
| Setpoint stream stops 3 s | stays in INDI, at rest at x = 2.40 m, resumes, error 0.019 m | same, x = 2.51 m, error 0.014 m |

## rpm loss (`failure esc off -i 1`, findings 14 and 28)

- `esc_status` loses motor 1 through PX4's failure injection; the simulated motor keeps turning.
- Failsafe message and Return (nav_state 5) 0.22 to 0.36 s after the command, in all four flights.
- From 2.5 m: Return lands at home, disarm about 7 s after the failure. Max tilt 1.0 deg (new), 0.5 deg (old),
  altitude loss 2.51 m and 2.46 m (this is the landing).
- From about 18 m: max tilt 0.4 deg (new), 0.7 deg (old) in the first 10 s. Altitude loss in 10 s 12.1 m (new, stays in
  Return) and 8.3 m (old, back in INDI after 6 s).
- Not measured: the hover was at the home position, so no horizontal return leg was flown.

## Setpoint stop

Old and new behave alike: from 3.3 m/s the vehicle overshoots to x = 3.14 m, comes back and rests short of the last
setpoint (2.97 m new, 3.06 m old). z stays within 0.1 m. No mode change and no message. The 100 ms timeout itself is not
logged here; "it acted" is read from the vehicle not holding the last setpoint.

## Smoke, 3 + 3 (`compare.py`, self-test OK), mean [min, max]

| Metric | old | new |
|---|---|---|
| hold std x (m) | 0.0121 [0.0079, 0.0171] | 0.0131 [0.0108, 0.0147] |
| hold std y (m) | 0.0137 [0.0127, 0.0142] | 0.0102 [0.0087, 0.0116] |
| hold std z (m) | 0.0075 [0.0056, 0.0088] | 0.0073 [0.0021, 0.0142] |
| rise to 90 % (s) | 1.15 [1.13, 1.17] | 1.15 [1.13, 1.17] |
| overshoot (%) | 9.87 [9.6, 10.1] | 9.53 [9.43, 9.61] |
| settle to 5 % (s) | 2.32 [2.28, 2.36] | 2.33 [2.32, 2.36] |
| end error (m) | 0.0156 [0.0125, 0.0179] | 0.0209 [0.0152, 0.0313] |
| max tilt (deg) | 41.5 [41.3, 41.8] | 41.4 [41.4, 41.5] |
| altitude deviation (m) | 0.129 [0.129, 0.130] | 0.130 [0.126, 0.138] |
| motors at a limit (%) | 0 | 0 |

Outside the old spread: hold std y (all new lower), end error (mean above the old maximum; new2 has 0.031 m), hold std z
(new range wider), overshoot (new mean just under the old minimum). All are centimetres or tenths of a percent; no log
shows a cause. `--entry cli` (n=1) is close to the group: overshoot 9.44 %, settle 2.28 s, max tilt 41.7 deg.

## S1: K = 20 (new, n=1)

- Stayed in INDI, converged (0.003 m), motors never at a limit, body rate at most 0.019 rad/s in the last 3 s.
  Overshoot 10.4 %, max tilt 39.0 deg. K = 16 was therefore not flown.
- The rpm path is an echo here too: `gz_bridge` builds `esc_status` from the `command/motor_speed` topic PX4 publishes.
  Its rate could not be checked (logged at 10 Hz); the review's case assumes 250 Hz.
- Other differences from `bench/pr4_review/law/echo_k20.cpp`: no 1 rad yaw step with the position step, entry from a
  settled hover, Gazebo motor lag 12.5 ms up / 25 ms down (review: 25 ms).
- This flight does not show the descent, and does not refute it for the review's case.

## Not covered

- One flight per case except touchdown (new) and smoke. Flat ground, no wind, nominal hover thrust.
- An accepted entry at high tilt; a false ground contact in flight; rpm loss during a manoeuvre or a horizontal Return.
- The reason for the fast-entry refusal is not printed; it rests on the tilt value (31 deg against a 20 deg limit).
- K = 20 with a yaw step.
- A 3 m step tilts 39 to 42 deg on both heads; not compared with the stock controller.

## After the review fix (82bfd5e4bb)

`./run.sh td3 new --scenario touchdown`: maybe_landed 0.48 s, landed 0.82 s, auto disarm 2.84 s after contact, max tilt 0.05 deg, no
upward motion, same as td1 and td2. The fixed case (position lost after landing) was not flown. All other rows are on 65a0faf934.

## K = 20 with a yaw step (S1)

Command: `cd bench/p15_fly && ./run.sh s1k20yaw new --scenario yaw_step --param MC_INDI_K_R=20 --param MC_INDI_K_P=20 --param MC_INDI_K_Y=20` (ulg: build/p15_fly/s1k20yaw.ulg)
- Driver: stayed_in_indi true, end_error_m 0.019, end_yaw_error_deg 0.007, max tilt 37.0 deg, nav_states [4, 17, 4, 23, 18, 4]
- INDI window (nav_state 23): 17.04 s; final position 2.99 m from INDI-entry position, max deviation 3.16 m (pyulog; driver reference differs)
- z (NED) range -2.54 to -2.13 m, end z -2.53 m (vehicle_local_position)
- Max tilt 36.96 deg from vehicle_attitude over the INDI window
- Max |body rate| in last 3 s of INDI window: 0.018 rad/s (roll 0.013, pitch 0.018, yaw 0.002)
- actuator_motors any motor >= 0.99 or <= 0.01: 5.8% of INDI samples (10 of 171)
- Sample rates by timestamp: esc_status 10 Hz (logged rate, 450 samples), actuator_motors 10 Hz (logged), vehicle_local_position 125 Hz
- Outcome: stayed in INDI through the step with no saturated descent; z stayed within 0.4 m of hover. Last 3 s is the end of the INDI window, not a landing touchdown.
