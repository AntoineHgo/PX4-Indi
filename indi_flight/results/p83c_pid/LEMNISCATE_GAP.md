# Lemniscate gap, tuned PID vs INDI set B (seed 1), P8.3.c diagnosis (2026-12-10, analysis only, no flights)
Logs: PID build/p82e4_heldout/pid_lem_s1/flight.ulg; INDI build/p82e3_training/lem_s1/flight.ulg. Window = traj event (17.8 s). Truth = metrics.truth_local_position.
Scripts were throwaway (/tmp/gap*.py), not kept. Acceleration in NED, ff = trajectory_setpoint.acceleration (ZOH), command = PID vehicle_local_position_setpoint.acceleration / INDI indi_control_status.acceleration_setpoint.

## a) Is the command clipped? No.
- Code: stock PositionControl.cpp has no MPC_ACC_HOR_MAX limit (only velocity limit MPC_XY_VEL_MAX, thrust limits, limitTilt(MPC_TILTMAX_AIR) in _accelerationControl). MPC_ACC_HOR_MAX is not read there (grep: only trajectory-generator side), so the "PID limits 7.2 to 5" hypothesis is false.
- Log: max |ff| 7.65, max |command| 8.25 (INDI 8.71). Command above 5 m/s^2 in 46 % of the window (INDI 50 %). Attitude-setpoint tilt max 40.1 deg < 45 (0 % of samples above 44.5); thrust z -0.129..-0.172, never at limits; |v_sp| max 6.6 << 12 (trajectory_setpoint v max 4.24). Command gain vs ff at the dominant lines is 0.97-1.02 (x 2.45 line 1.02, y 2.12 line 0.98). No clipping, deficit ~0.
## b) Does the vehicle deliver the command? Late, by the stock attitude loop.
- Attitude lag, setpoint tilt -> truth tilt (cross-correlation): PID roll 180 / pitch 165 ms; INDI 90 / 65 ms.
- Delivered acceleration vs ff, 2D lag: PID 110 ms (cross-spectral at the dominant ff lines, 1.4-1.9 rad/s: 109-158 ms, gain 0.91-0.95); INDI 30 ms (gain 1.02-1.06).
- Truth acc vs ff rms error: PID x 0.41 / y 0.84 m/s^2; INDI 0.16 / 0.39.
- Position error: PID 0.64 m rms, 0.59 along-track (mean -0.53 m, i.e. behind the reference, ~155 ms at mean speed 3.4 m/s), 0.26 cross-track; INDI 0.21 rms, along-track mean -0.16 m, cross 0.10. The gap is almost all along-track lag. Estimator is not the cause (est-truth rms 0.06 m, est vel lag 0 ms, same for both).
## c) Feedback share
- rms(command - ff)/rms(ff): PID x 0.55 (1.30 m/s^2), y 0.20 (0.90); INDI x 0.11, y 0.09. PID feedback is large because it is correcting a lag the ff does not remove.
## d) Run settings differing from INDI? None found that matter
- Same trajectory_setpoint stream (33 Hz, pos+vel+acc finite 100 %, jerk field present, yaw const, yawspeed NaN). Same MPC_XY_VEL_MAX 12, TILTMAX_AIR 45, ACC_HOR 3/5, DECOUPLE 1, MC_ROLL_P/PITCH_P 8, MPC_YAW_MODE 0. Differences are only the controller gains (PID 0.7/2.4 vs INDI log 0.95/1.8 outer) and the mode (OFFBOARD stock vs INDI). Velocity setpoint is used (finite) in both. No harness unfairness found.
## Most likely cause
The stock structure delivers the acceleration ff through attitude P (8 -> tau 125 ms, no setpoint-rate ff in mc_att_control; AttitudeControl has only P on the error) and the rate loop. trajectory_setpoint.jerk is ignored by PositionControl (grep: no jerk use). INDI adds a jerk-rate lead (G2ACCEL_PM.md: 39-43 ms with jerk ff vs 195 ms without, same figures as the 165-180 ms here). Delay 110-155 ms x speed 3.4 m/s = 0.4-0.5 m, which matches the 0.53 m mean along-track error.
## Classification: (3) inherent to the stock structure, with a partial (2)
(3) lag from attitude P tau and no jerk/rate ff path in the stock chain. (2) att P 8 is below the model-allowed range: SENS_MARGINS.md has att P 10-12 passing xy PM >= 45 (att PM 42 at P 12 so K must rise); that could cut the lag roughly 125 -> 83 ms, not to INDI's 30 ms. Not (1): no fairness defect found.
## Unverified
- Single seed; lag numbers have +-5-25 ms resolution (5 ms grid, 89 Hz PID command log). Delay at the 3-4 line in the PID command vs ff (cross-spectral 195-430 ms) and "truth leads command" phases are inconsistent; cause not isolated (command-log timing or feedback phase); do not use command-vs-truth lag for PID.
- Attitude lag is from setpoint tilt, not a model fit. Effect of att P 10-12 on this gap is predicted, not flown.
