# Torque and thrust produced by the measured actuator state
#
# Computed by the control allocator from ESC rpm telemetry, in the units of vehicle_torque_setpoint and
# vehicle_thrust_setpoint: the allocated control of the measured normalised thrust of each rotor,
# u_i = (omega_i / CA_ROTOR_W_MAX)^2, in place of the actuator setpoint.
# Published on each esc_status update, only while CA_ROTOR_W_MAX > 0. Without new ESC telemetry nothing is
# published, so valid does not expire by itself: consumers must check the age of timestamp_sample.

uint64 timestamp # [us] Time since system start
uint64 timestamp_sample # [us] Oldest ESC telemetry sample (esc_status) used for this torque

float32[3] torque # [-] [@frame FRD] Measured normalised torque (roll, pitch, yaw)
float32[3] thrust_body # [-] [@frame FRD] Measured normalised thrust (x, y, z), negative z is thrust upwards

bool valid # Every rotor of the first effectiveness matrix that is not failed has a fresh, online, plausible rpm sample
uint8 num_rotors # Number of rotors (motors of the first effectiveness matrix)
uint8 motor_valid_mask # [-] Bit i set if the rotor with motor index i (Motor1 = bit 0, motors 1-8 only) has a valid sample
uint8 motor_frozen_mask # [-] Bit i set if the rpm of motor i is frozen (bit-identical while its command varied), treated as offline
