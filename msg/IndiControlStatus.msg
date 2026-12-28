# Status of the INDI multicopter control mode
#
# Published by mc_indi_control while the mode is active, and when it is left.
# For log analysis and tuning of the mode.

uint64 timestamp # [us] Time since system start
uint64 timestamp_sample # [us] Timestamp of the data this status is based on

bool mode_active # Mode is selected and running
bool outputs_published # Mode is publishing actuator motor commands
bool setpoint_hold # Setpoint is held because the input is stale or missing

bool allocator_valid # Solution computed from at least one measured motor

uint8 motor_rpm_stale_mask # [-] Bit i set: motor i rpm feedback is stale
uint8 motor_rpm_frozen_mask # [-] Bit i set: motor i rpm feedback is not changing while commanded

float32[4] motor_measured # [-] [@range 0, 1] Normalised motor state from rpm feedback
float32[4] motor_command # [-] [@range 0, 1] Normalised motor command
float32[4] motor_gain # [-] [@range 0.5, 1.2] Estimated fraction of its command each motor delivers

float32[3] acceleration_setpoint # [m/s^2] [@frame NED] [@invalid NaN until the loop has run since mode entry] Commanded acceleration of the position loop, velocity limits applied

float32[3] torque_measured # [-] [@frame FRD] Normalised roll, pitch, yaw torque
float32 thrust_measured # [-] [@range 0, 1] Normalised collective thrust along body -Z axis

float32[3] torque_increment # [-] [@frame FRD] Rate law increment (commanded minus feedback torque), normalised roll, pitch, yaw
float32 thrust_increment # [-] Collective thrust setpoint minus the filtered base, normalised, along body -Z axis

float32 thrust_scale # [-] [@range 0, 1] Ratio of delivered to requested collective thrust
float32 yaw_scale # [-] [@range 0, 1] Priority scale applied to the yaw torque demand
float32 roll_pitch_scale # [-] [@range 0, 1] Priority scale applied to the roll and pitch torque demand

bool saturated # At least one motor command is at its limit
bool thrust_unachieved # Collective thrust demand could not be fully allocated
bool fault # Rate law rejected the cycle, the previous command is kept
bool measurement_in_use # Rate law uses the measured torque, not the actuator model
