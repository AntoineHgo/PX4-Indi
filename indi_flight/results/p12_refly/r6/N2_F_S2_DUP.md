# N2 F s2 check-b failure (n_motor_dup = 1): TIMING ARTEFACT
Read-only analysis of build/p12_r6/n2_F_s2.ulg (t_req 58.41 s), freeze 95a59131.
## (1) actuator_motors around 80.0425 s
Records are 1.25 ms apart (800 Hz). Index 45975 and 45976 both carry timestamp = timestamp_sample = 80.042500
(log timestamp equal too); the next record is 80.045000 (2.5 ms gap). The slot 80.04375 has no record. Totals:
50412 records, span/1.25 ms = 50420 slots, i.e. the count is not inflated, no extra record exists.
control[0..3]: 45974 .08112 .07686 .07832 .07967 | 45975 .08112 .07685 .07832 .07967 | 45976 .08050 .07621 .07769 .07904 | 45977 .08051 ...
The 45976 values are the next step of the same staircase (steps of -0.0006 at idx 45967, 45976, 45985: every
9 samples = the 90 Hz attitude/rate update cadence). Continuous allocator family, nothing out-of-family.
So record 45976 is the 80.04375 sample whose timestamp_sample was stamped 80.0425 (one slot).
## Upstream of the allocator
The same duplicated stamp 80.0425 appears in vehicle_angular_velocity, vehicle_torque_setpoint,
vehicle_thrust_setpoint (dt0 = 1 each), sensor_gyro, sensor_accel and the *_groundtruth topics (dt0 = 1).
Logged message: "[vehicle_imu] 0 - gyro 1310988 timestamp error timestamp_sample: 80042500, previous timestamp_sample: 80042500"
(and accel). So the sim sensor sample carried a repeated timestamp, the rate controller and allocator just copied it.
Not seen in the other 17 cells (no vehicle_imu timestamp error in p98 n2_F_s2 or p12 n2_F_s1 checked).
## (2) Module and mode state
indi_control_status is NOT in these logs (topic absent), so the "published/active after t_req" counts are not
measurable from the ulg (n_status_after = None); that half of check b is silent, not passed on evidence.
vehicle_control_mode: 137 samples, flag_control_allocation_enabled = 1 at every sample (samples at 79.25, 79.75,
80.25 s all 1; flag changes at 30.0, 42.0, 73.4, 82.8 s are other flags / disarm, none touch allocation).
control_allocator_status is regular at 5 ms (79.905, 79.91, ...), torque/thrust_setpoint_achieved = 1, no failure mask.
No mode change near 80.04 s.
## (3) Interval distribution (intervals < 0.5 x median 1.25 ms of timestamp_sample, t_req on)
before t_req: 0 in all 18 cells (9 p12 r6, 9 p98 g5b). After t_req: 0 in 17 cells, 1 in p12 n2_F_s2 (dt 0.0 at 80.0425).
Median 1.25 ms in every cell; max interval 1.25 to 8.75 ms (jitter gaps, no short ones elsewhere). Whole-flight
dt == 0 count of actuator_motors timestamp_sample: 1 (this one).
## (4) Can the module publish actuator_motors while not active?
McIndiControl.cpp: publishMotors (line 513) is called only from the rate cycle, which runs only when
_mode_active && gyro_updated && _cycle_running (line 755); it also returns when flag_control_allocation_enabled
(true throughout this flight). The only other publisher is stopAndReset (line 546, call at line 679), which
publishes NAN controls (disarmed output), and would not produce a value-continuous record. Path while refused: none.
## Verdict: TIMING ARTEFACT
A real second publisher would add a record with its own (module) values, wouldn't repeat a gyro timestamp that
vehicle_imu itself flags, and could not pass the module guards. Limits: one flight, indi_control_status not logged.
Consequence for the scorer: check b counts dt < 0.5 x median, which an upstream sensor stamp repeat trips. A fix
would be a scorer change (or a re-fly), not a firmware change; not done here.
