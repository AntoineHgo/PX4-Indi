# S291 closing tests for A-62 and A-61 (no firmware change, nothing committed, ANOMALIES.md not edited)

## A-62: nav_state 23 for 2.66 s without indi_control_status (S287 log 02_56_43.ulg)
Log: results/pr_control_pretest_s287/flight/rootfs/fs/log/2026-12-04/02_56_43.ulg (ULog time = log timestamps in s). Read with pyulog.
Data:
- vehicle_status: nav_state 23 -> 18 (land) at 97.1375 (arming_state 2 = armed), stays 18 to 104.40; next sample 104.9875: nav_state 23, nav_state_user_intention 23, arming_state 1 (disarmed), latest_disarming_reason 6. So the 2.66 s are the disarm (auto land disarm) after landing, when commander falls back to the user-intended mode 23.
- McIndiControl.cpp line 535: `_mode_active = _armed && (nav_state == _mode_id)`. Disarmed gives mode_active false, so the module publishes no indi_control_status. indi_control_status 100 Hz to 97.129, 0 Hz afterwards, as expected after the exit at 97.1375.
- The module did not stop and was not driving: 97.2-104.9 s stock chain active (vehicle_torque_setpoint and vehicle_thrust_setpoint 799.9 Hz, vehicle_rates_setpoint 267 Hz, trajectory_setpoint 50 Hz, vehicle_local_position_setpoint 88.8 Hz; all 0 Hz in 90-97.13 under INDI). At 105-107.6 the stock chain is still 800 Hz, motors ~0.0007 mean command (idle/disarmed).
- actuator_motors 800 Hz in all three windows (97.14-104 mean cmd 0.10 landing, 104-107.7 ~0 disarmed).
- Logger: logger_status 95.5-107.5, is_logging 1, dropouts 0, buffer 1.5-25 kB of 204 kB, same topic set (92 subscriptions, num_messages 212 constant). No logger or subscription change. The only topics that go silent at 97.13 are INDI-owned ones.
- Clean S289 probe (results/pr_control_setpoint_probe_s289/README.md): INDI exit was commanded to Position while armed, nav_state never fell to 23 after the exit, so no such window.
Bound: signature = "nav_state == INDI mode id while disarmed after a land exit"; no flight command, actuator output (~0) or control authority exists in the window. Any P6 log showing nav_state 23 + no status while ARMED, or with non-idle motors, is a different event.
Verdict: CLOSED (cause shown: commander restores nav_state_user_intention 23 at disarm; module gates on armed; bound above).
Residual (cosmetic, not a defect of the module): analysis scripts that assume nav_state 23 implies status samples need an `armed` condition.

## A-61: 47.2 deg / 3.9 m/s / 0.15 m on a raw 5 m LOCAL_NED step
(a) Limits, read from /tmp/indi_pr_control/src/modules/mc_indi_control/ (IndiPositionLoop.cpp, McIndiControl.cpp positionConfig(), mc_indi_control_params.yaml) against stock src/modules/mc_pos_control yaml:
| item | INDI default | stock default |
| tilt limit | MC_INDI_TILT_MAX 45 deg | MPC_TILTMAX_AIR 45 deg |
| horizontal velocity limit | MC_INDI_XY_VMAX 12 m/s | MPC_XY_VEL_MAX 12 m/s |
| position P | MC_INDI_XY_P 1.2 | MPC_XY_P 0.95 |
| velocity P (accel per m/s) | MC_INDI_XY_VP 2.4 | MPC_XY_VEL_P_ACC 1.8 |
The INDI loop reuses stock PositionControl (setVelocityLimits, setPositionGains) and feeds only its velocity and acceleration setpoints to the INDI acceleration law with tilt_max. MPC_ACC_HOR (3 m/s2) is not referenced in PositionControl (grep empty); it only acts in the trajectory generators (Auto, smoothed manual), so stock Offboard with a raw position setpoint has no acceleration/jerk shaping either. Raw 5 m step arithmetic: vel setpoint = P*5 = 4.75 (stock) / 6.0 (INDI) m/s, below 12 m/s so no velocity limit binds; accel = VP*vel_sp = 8.6 / 14.4 m/s2 -> tilt atan(a/g) = 41 / 56 deg, INDI clipped at 45 by the tilt limit, stock at its own 41.
(b) Flown: stock OFFBOARD (nav_state 14, MC_INDI_EN 0), same binary build/px4_sitl_indi (stock chain), same harness as S289 modified only in mode switch (drive_pid.py: 2 s position stream, DO_SET_MODE offboard, 8 s hold, same 5 m N step at 10 Hz for 20 s). Command: `indi_flight/bench/run_wt_control.sh -n s291_pid -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/anomaly_closing_s291/drive_pid.py 1 flight_pid`. Log (untracked) flight_pid/rootfs/fs/log/2026-12-04/07_06_41.ulg, analysis ana_pid.py -> ana_pid.out. One flight, speed 1, ground truth.
| metric | PID stock OFFBOARD | INDI (S289) |
| peak tilt | 35.4 deg | 47.2 deg |
| peak speed | 2.9 m/s | 3.9 m/s |
| overshoot over target | 0.22 m | 0.15 m |
| time to 5 m | 3.3 s | ~3.2 s |
| last 10 s of leg error | 0.00-0.023 m | 0.036-0.076 m (S289 last 5 s) |
| tilt outside step | 0.18-1.9 deg | 0.5 deg |
Reading: tilt and peak speed are higher for INDI by about 1.3 (tilt 47.2 vs 35.4; speed 3.9 vs 2.9), the same factor as the gain defaults (VP 2.4/1.8 = 1.33, P 1.26) and the predicted commanded-acceleration ratio 14.4/8.6 = 1.7 once clipped at the 45 deg limit. INDI overshoot is not worse (0.15 vs 0.22 m). The 2.2 deg above the 45 deg limit is attitude tracking overshoot of the clipped command (not a missing limit; limit and velocity cap are the stock defaults and the velocity cap does not bind in either).
Bound: single flight each, 5 m step only, defaults, speed 1; PID tilt is itself 35 deg (a raw step is an aggressive command in stock too). Not judged against a spec. Reopen: a P6 row with a step where tilt exceeds MC_INDI_TILT_MAX by more than a few deg or any LOC.
Verdict: CLOSED (cause shown: MC_INDI_XY_P / MC_INDI_XY_VP defaults 1.2 / 2.4 vs stock 0.95 / 1.8 give the larger commanded acceleration on a raw step, clipped at the stock-equal 45 deg tilt limit; no INDI-only excess beyond the 2.2 deg tracking overshoot above the cap, overshoot lower than PID). The gain choice itself is an owner parameter decision, not a defect.
