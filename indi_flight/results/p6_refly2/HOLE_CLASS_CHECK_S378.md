# G2.RATE hole class check (S378)

1. Classes. GATES.md:88-94: sim = sensor_gyro, sim_ground_truth; controller = vehicle_angular_velocity, actuator_motors.
   hole_report.py:33-36 is broader: SIM adds vehicle_{attitude,angular_velocity,local_position}_groundtruth (sim-info,
   excluded from verdict, :166); CTRL adds vehicle_torque_setpoint, vehicle_local_position_setpoint (:35), and :217-247
   adds a window-only controller row for indi_control_status (100 Hz module status, INDI window, edges count as gaps).
   Per-cell hole.json (results/p6_refly2/<cell>/hole.json): in the 5 "over" cells (pitch267 s1 1.219 %, pitch400 s1
   0.545, roll400 s2 0.711, yaw267 s1 1.64, yaw400 s2 0.899) the excess is entirely indi_control_status
   (52/26/34/70/43 missing; 271-804 ms). Spot-check pitch267 s1: VAV 1 gap, actuator_motors 0 gaps, torque_sp 1.
   Counting only GATES topics: HOLES_BY_CLASS_S376 max 0.053 % ctrl, 0.0447 % sim; every cell < 0.1 %.
   I re-read hole.json for all 15 cells (matches S376 for the cells above); did not re-run the ulog parse.
2. 13 % "gap" is NOT on sim_ground_truth. It is on the *_groundtruth sim-info topics (e.g. pitch800 s2 attitude_gt
   73240 samples vs 84954 for sim_ground_truth/sensor_gyro, 11736 gaps, median still 1.25 ms). Threshold is 1.5 x own
   median (hole_report.py:6, :47), so a median at the step rate with ~14 % isolated 1-sample gaps = under-logged
   (rate-limited logging, as the docstring :22-24 says), not a threshold artefact. Same topics on 267 Hz cells have 4
   gaps. sim_ground_truth itself: 26-33 gaps/85k, 0.0447 % max. Cause of the 800 Hz logger limit not verified.
3. pitch800 s2 vehicle_local_position_setpoint (23.75 ms, 88.9 Hz): g2_rate_cell.py:532 TOPICS loads only
   indi_control_status, vehicle_attitude, vehicle_status, vehicle_land_detected, esc_status, actuator_motors;
   rate identification uses actuator_motors x B and esc_status (:22, :256). Setpoint topic not an input -> leave-out
   moot, VALID. (Its own hole is a single 12.5 ms excess, and it is not a GATES topic.)

Unverified / caveat: indi_control_status gaps of 270-800 ms in 5 cells are real silence of the status topic inside the INDI
window while actuator_motors/VAV are gap-free (checked in pitch267 s1 only). g2_rate_cell loads indi_control_status,
so if it supplies the 100 Hz status_measured/status_setpoint fields (:22), those windows need a leave-out check;
not done here. GATES names no status topic, so the rule as written does not trigger a re-fly.

RATE verdict basis: PASS as written (GATES topics all < 0.1 %), with a leave-out check on indi_control_status gaps in 5 cells open; scorer fix needed (rule B (i)) only if the owner wants the status topic held to the rule.
