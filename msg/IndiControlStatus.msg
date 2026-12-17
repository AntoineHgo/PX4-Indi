# Status of the INDI multicopter control mode
uint64 timestamp		# [us] time since system start
uint64 timestamp_sample		# [us] timestamp of the data this status is based on

bool mode_active		# the mode is selected and running
bool outputs_published		# the mode is publishing actuator motor commands
bool setpoint_hold		# the setpoint is held because the input is stale or missing

bool allocator_valid		# the allocator has a valid effectiveness model and produced a solution

uint8 motor_rpm_stale_mask	# bit i set: motor i rpm feedback is stale
uint8 motor_rpm_frozen_mask	# bit i set: motor i rpm feedback is not changing while commanded

float32[4] motor_measured	# [-] normalised motor state from rpm feedback, [0, 1]
float32[4] motor_command	# [-] normalised motor command, [0, 1]
float32[4] motor_gain		# [-] estimated fraction of its command each motor delivers, [0.5, 1.2]

float32[3] acceleration_setpoint	# [m/s^2] commanded acceleration of the position loop, NED frame, velocity limits applied, NaN until the loop has run since mode entry

float32[3] torque_measured	# [-] normalised roll, pitch, yaw torque, body frame
float32 thrust_measured		# [-] normalised collective thrust along body -Z axis, [0, 1]

float32[3] torque_increment	# [-] rate law increment (commanded minus feedback torque), normalised roll, pitch, yaw, body frame
float32 thrust_increment	# [-] collective thrust setpoint minus the filtered base, normalised, along body -Z axis

float32 thrust_scale		# [-] ratio of delivered to requested collective thrust, [0, 1]
float32 yaw_scale		# [-] priority scale applied to the yaw torque demand, [0, 1]
float32 roll_pitch_scale	# [-] priority scale applied to the roll and pitch torque demand, [0, 1]

bool saturated			# at least one motor command is at its limit
bool thrust_unachieved		# the collective thrust demand could not be fully allocated
