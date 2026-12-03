# P4.d2.2 IndiControlStatus message
Commit: fbb353541c on pr/indi-control (worktree /tmp/indi_pr_control), message `feat(msg): add IndiControlStatus`.
Files: msg/IndiControlStatus.msg (new), msg/CMakeLists.txt (+1 line, alphabetical after HoverThrustEstimate.msg).
Fields: timestamp, timestamp_sample, mode_active, outputs_published, setpoint_hold, allocator_valid,
 motor_rpm_stale_mask, motor_rpm_frozen_mask (uint8 bitmasks), motor_measured[4], motor_command[4],
 torque_measured[3], thrust_measured, torque_increment[3], thrust_increment,
 thrust_scale, yaw_scale, roll_pitch_scale, saturated, thrust_unachieved.
Placement: msg/ (unversioned), like RateCtrlStatus/HoverThrustEstimate; versioned/ is for API topics shared with ROS 2/external
 components (RaptorStatus is versioned only because it ships with the ROS 2 interface); a flight-log debug status needs no stable ABI.
Build: run_wt_control.sh -n d22 -t 1800 -- "make px4_sitl_default" configured OK (the make target name uorb_generate_messages
 does not exist); then `ninja uorb_msgs` in build/px4_sitl_default: 917/917 built, uORB/topics/indi_control_status.h generated.
Not done: full SITL link (module does not exist yet); mode_active/outputs_published semantics follow MODE_DESIGN, not cross-checked line by line.
