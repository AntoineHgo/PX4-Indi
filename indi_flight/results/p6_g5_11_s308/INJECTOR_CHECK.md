# G5.11 estimator reset injector check (S308, read-only)

Mechanism: MAVLink command from the host harness, not a px4 shell, gz plugin, parameter or uORB injector.
- Yaw reset: MAV_CMD_EXTERNAL_ATTITUDE_ESTIMATE (620), +5 deg, sent via sim.cmd at T0+3 s. indi_flight/bench/g5_events.py:96-98 (f_yaw); header doc at :10.
- Horizontal reset: MAV_CMD_EXTERNAL_POSITION_ESTIMATE (43003), 1 m, at T0+12 s. g5_events.py:107.
- Harness send path: indi_flight/bench/run_scenario.py:380 (cmd(), wait_ack default True).
- Runner: fly.sh (results/g511_fix_s161/fly.sh:9-12) runs g5_events.py inside indi_project/docker/run.sh, which mounts the main repo only.
- Verdict input: bench/g511_check.py:16 reads quat_reset_counter (vehicle_attitude) and xy_reset_counter (vehicle_local_position) from the ulog.
- Note: g5_events.py:13 says the ekf z reset is NOT injectable; g5_events.py:270-271 repeats this.

Worktree /tmp/indi_pr_control (pr/indi-control, HEAD e544a526e2): present.
- src/modules/commander/Commander.cpp:1771-1773 accepts 43003 and 620 as vehicle commands.
- src/modules/ekf2/EKF2.cpp:574 handles 43003 (position estimate); EKF2.cpp:624 handles 620 (attitude estimate).
- src/modules/mavlink/mavlink_receiver.cpp:612 lists 43003 only in the COMMAND_INT-supported list; 620 is not listed there (it goes through the COMMAND_LONG path, not checked).

Wrapper: indi_flight/bench/run_wt_control.sh exists (mounts /tmp/indi_pr_control, takes -n/-t/-c/-e and `-- <command>`). It can pass the same g5_events.py command through unchanged. Not run.

Unverified:
- Whether EKF2.cpp:624 and the reset_counter fields behave the same at HEAD e544a526e2 as at the S161 firmware (not diffed).
- mavlink_receiver COMMAND_LONG path for 620 and 43003 (not read).
- Whether the g5_events scenario needs the worktree's sim/params to match (not checked).
- Nothing was built or run; no commit.
