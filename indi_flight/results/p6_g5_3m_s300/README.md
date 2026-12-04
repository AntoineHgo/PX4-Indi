# G5.3 waypoint mission, S300 flights, scored with two keys (S301)

## What was flown (drive.py, drive_pid.py, run_*.out, sim_schedule.txt)
- 4 waypoints (north, east, m from the entry point): (20,0) (20,20) (0,20) (0,0), a 20 m square, 4 legs of 20 m.
- Cruise 5.0 m/s (MPC_XY_CRUISE 5.0 in the ULog), so a leg ramp lasts 4.0 s; hold 3.0 s after each leg; first leg starts
  1.0 s after the schedule anchor; mission window 28 s (anchor+1 s to anchor+29 s). Altitude held, z setpoint 0 offset (hover ~5 m).
- Setpoint shape (sim_schedule.txt, one `pva` row every 0.1 s): during a leg, position = previous waypoint + 5 m/s ramp,
  velocity feed-forward 5 m/s along the leg (a step 0 -> 5 m/s at leg start); at leg end position = waypoint and velocity
  feed-forward steps 5 -> 0 m/s (no deceleration ramp); then held 3 s. Acceleration feed-forward 0.
- INDI (s1 s2 s3): MC_INDI_EN 1, W_MAX 2700, the player sets mode INDI (nav_state 23) and anchors at the switch.
- PID (pid_s1 pid_s2 pid_s3): MC_INDI_EN 0, same setpoints, stock OFFBOARD (nav_state 14, anchored at the OFFBOARD switch).
- Both: GPS delay 110, seeds from run args, 3 runs each. Wind in these runs: not checked here (unverified).

## Test text
- GATES.md G5.3 mission part (about lines 459-461): every waypoint reached = min truth horizontal distance <= 1.0 m;
  max truth horizontal speed over the mission legs <= 1.1 x configured cruise speed.
- design/pr_review/MODE_GATE_AMENDMENTS.md line 65: "1.0 m acceptance, speed <= 1.1 x cruise"; waypoints flown as a
  trajectory_setpoint sequence by the player. Limit here: 1.0 m and 5.5 m/s.

## Results (truth = vehicle_local_position_groundtruth)
Leg numbers are 0-based; "after" = seconds after that leg's start where vmax occurs (own computation, matches validity.json
vmax_leg for s1 and pid_s1; no validity.json for the others).
| run | key 1 worst wp (m) | key 1 vmax (m/s) | key 1 | key 2 worst wp (m) | key 2 vmax (m/s) | key 2 | vmax at |
|---|---|---|---|---|---|---|---|
| s1 (INDI) | 0.075 | 7.262 | FAIL | 0.054 | 7.262 | FAIL | leg 1, 1.48 s |
| s2 (INDI) | 0.061 | 7.275 | FAIL | 0.061 | 7.275 | FAIL | leg 1, 1.48 s |
| s3 (INDI) | 0.022 | 7.244 | FAIL | 0.022 | 7.244 | FAIL | leg 1, 1.47 s |
| pid_s1 | 0.115 | 6.265 | FAIL | 0.115 | 6.265 | FAIL | leg 3, 1.91 s |
| pid_s2 | 0.105 | 6.298 | FAIL | 0.105 | 6.298 | FAIL | leg 3, 1.91 s |
| pid_s3 | 0.149 | 6.268 | FAIL | 0.149 | 6.268 | FAIL | leg 2, 1.92 s |
All six runs: waypoints reached (all <= 0.15 m), speed limit 5.5 m/s exceeded; nav_state 23 (INDI) / 14 (PID) throughout.
Keys agree on verdict and vmax in all 6 runs. Worst-wp differs only for s1 (0.075 vs 0.054): key 1 reports 0.075 in its
per-leg window and 0.054 in its own whole-window field (`wp_min_dist_whole_window_m`), which equals key 2's number
(key 2 uses the whole mission span). Pass/fail is unaffected.

## Reproduce (from this directory)
    python3 ../../bench/g53_mission_check.py --waypoints waypoints.json --nav-state 23 --json s1/g53_mission_check.json s1   # also s2 s3
    python3 ../../bench/g53_mission_check.py --waypoints waypoints.json --nav-state 14 --json pid_s1/g53_mission_check.json pid_s1   # also pid_s2 pid_s3
    python3 ../../bench/g53_mission_key2.py --nav-state 23 s1 s2 s3; python3 ../../bench/g53_mission_key2.py --nav-state 14 pid_s1 pid_s2 pid_s3
    python3 ../../bench/tests/test_g53_mission_key2.py        # key 2 self-test (output in KEY2_RUNS_S301.txt)

## Unverified
- Wind profile and whether the limit is judged against the leg ramp setpoint (5 m/s) as intended: not checked.
- Key 1 json for s1 s2 s3 pid_s1 were produced before S301 (not rerun); pid_s2 pid_s3 were run in S301.
