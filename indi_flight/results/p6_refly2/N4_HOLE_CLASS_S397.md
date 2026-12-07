# N4 hole class check (S397)

Read only: `results/p6_refly2/n1n4_hover_seed2.hole.txt`, `results/p6_refly2/n1n4_hover_seed2.hole.json`, `results/p6_refly2/n1n4_move1.hole.txt`, `results/p6_refly2/n1n4_move1.hole.json`, `GATES.md` (lines 88-94), `bench/hole_report.py` (CTRL_TOPICS, INDI_TOPIC, LIM_FRAC, class aggregation). No scorer re-run.

GATES-class topics: sim = sensor_gyro, sim_ground_truth; controller = vehicle_angular_velocity, actuator_motors. Limits: sim 0.05 %, controller 0.1 %.

| run | topic | GATES class | rate Hz | missing samples | miss % | max ms |
|---|---|---|---|---|---|---|
| hover_seed2 | indi_control_status (window 25 s) | no (window-only, scorer controller) | 100 | 26 (1 hole) | 1.0412 | 271.25 |
| hover_seed2 | vehicle_angular_velocity | yes, controller | 800 | 25 | 0.0366 | 2.50 |
| hover_seed2 | actuator_motors | yes, controller | 800 | 21 | 0.0308 | 2.50 |
| hover_seed2 | sensor_gyro | yes, sim | 800 | 17 | 0.0249 | 2.50 |
| hover_seed2 | sim_ground_truth | yes, sim | 800 | 10 | 0.0147 | 2.50 |
| hover_seed2 | vehicle_torque_setpoint | not GATES (scorer adds) | 800 | 16 | 0.0332 | 2.50 |
| hover_seed2 | vehicle_local_position_setpoint | not GATES (scorer adds) | 88.9 | 0 | 0.0000 | 0.00 |
| move1 | indi_control_status (window 25 s) | no (window-only, scorer controller) | 100 | 27 (1 hole) | 1.0809 | 281.25 |
| move1 | vehicle_angular_velocity | yes, controller | 800 | 31 | 0.0380 | 2.50 |
| move1 | actuator_motors | yes, controller | 800 | 24 | 0.0294 | 2.50 |
| move1 | sensor_gyro | yes, sim | 800 | 22 | 0.0270 | 2.50 |
| move1 | sim_ground_truth | yes, sim | 800 | 16 | 0.0196 | 2.50 |
| move1 | vehicle_torque_setpoint | not GATES (scorer adds) | 800 | 22 | 0.0357 | 2.50 |
| move1 | vehicle_local_position_setpoint | not GATES (scorer adds) | 88.9 | 0 | 0.0000 | 0.00 |

Findings:
- The single >10 ms hole in each run is in `indi_control_status`, a 100 Hz module status topic that is not in the GATES controller class. The reported controller-class 1.04 % / 1.08 % equals this one row alone, so the controller FAIL comes from that topic.
- Every GATES-class topic is under its limit on both runs: max controller-class missing 0.0380 % (move1, vehicle_angular_velocity) against 0.1 %; max sim-class missing 0.0270 % (move1, sensor_gyro) against 0.05 %. All GATES-class holes are 2.50 ms max (excess 1.25 ms).
- Caveat: the `indi_control_status` hole is in the scorer's controller class per `hole_report.py` (INDI_TOPIC checked inside the INDI window), not in the GATES.md list. Whether that counts toward the GATES 0.1 % rule is a classification question for the owner, not settled here.
