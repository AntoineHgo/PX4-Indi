# S289 setpoint probe: INDI mode follows a MAVLink position setpoint (SETPOINT_SOURCE.md section 3)

Flown: worktree /tmp/indi_pr_control, HEAD f65b3a6227 (binary built 07:33:53, after the one-line edit 07:33:48, commit 07:34:30; no rebuild needed).
Firmware untouched, nothing committed. Log (untracked): flight/rootfs/fs/log/2026-12-04/06_38_02.ulg. One flight, speed 1, 4040_gz_quad5in.
Command: `indi_flight/bench/run_wt_control.sh -n s289_probe -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/pr_control_setpoint_probe_s289/drive.py`
Analysis: `python3 ana.py flight` (ana.out), detail.out (setpoint edges, tilt per window, x(t)). drive.py = S287 harness (MC_INDI_EN 1, W_MAX 2700, MAVLink manual control) + the probe.
Sequence (ULog s): takeoff 3 m, Position 10 s, `commander mode ext1` @52.58 (nav 23), hold 10 s, SET_POSITION_TARGET_LOCAL_NED (mask 0b110111111000
pos only, LOCAL_NED, x = hold + 5.0 N, same z) at 10 Hz for 20 s (62.58-82.58), sender off 10 s, Position, land. t_rel below = s after INDI entry.
First attempt (old_nosend/) never sent (driver bug: sp overridden), vehicle stayed put; rerun is the valid flight.

## Pass items
1. accepts_offboard_setpoints == 1 on every vehicle_status sample while nav_state 23 (min=max=1); 0 outside. PASS
2. trajectory_setpoint in leg (t_rel 10-30): 9.5 Hz measured (sender 10 Hz, dt 0.100/0.100/0.110 min/med/max), x=5.00 N, z unchanged. 0 samples in hold phase before the leg except the first at t_rel 9.98. PASS
3. Ground truth (vehicle_local_position_groundtruth): reaches 5 m at t_rel ~13.2 (overshoot 5.15 at 14.5), last 5 s of leg 0.036-0.076 m from target (mean 0.059); LPE 0.012-0.049 m. Within 0.5 m. PASS
4. nav_state 23 throughout 52.58-92.57, no failsafe flag in vehicle_status, no nav_state change when the sender stops (only my commanded exit to Position at t_rel 40). PASS
5. After stop (t_rel 30-40): setpoint_hold goes 0->1 at t_rel 30.13 (stale hold). Position held: GT drift start->end 0.055 m, max excursion 0.07 m (LPE 0.017 / 0.041 m); dist to target 0.026-0.069 m. PASS
Other: max tilt 47.2 deg at t_rel 10.5 (step response of a 5 m step, 0.5 deg in all other windows; 3.9 m/s peak speed). No NaN in any float field of indi_control_status (3982 samples).
In hold phase setpoint_hold = 1 (0.999), in leg 0.0.

## Result: PASS (all 5 items)
Unverified / notes: 47 deg tilt on a 5 m step is large (no tilt/speed limit seen in this path; not judged vs. a spec). Sender sim-time rate was
used (sim speed 1, so = wall). Post-stop "no failsafe" read from vehicle_status.failsafe only (not events). Trajectory NaN samples at t_rel 40.0-40.4
are the stock Position chain after my exit. sim_scenario_player leg (optional second leg) not flown.
