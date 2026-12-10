# PID vs INDI trajectory feed-forward check (read-only, no flights)

## 1. What the driver sends
Driver: indi_flight/results/p82e4_heldout/drive.py (arg 4 `indi|pid`, drive.py:15; e3 uses the same
p6_g5_5 driver). The trajectory branch is identical for both modes:
- traj_lemniscate / o1_lemniscate / o2_circle_z (mode="trajectory", scenarios.py:97,104,105): segment "traj"
  calls `rs.traj_pva` and `sim.send_pva(hold_pos+p, v, acc, hold_yaw)` (drive.py:106-108).
  `send_pva` (bench/run_scenario.py:487-493): type_mask 0b100000000000 = only yaw-rate ignored, so
  position + velocity + acceleration + yaw are all sent. v and a are central differences of the path,
  h=1e-3 (run_scenario.py:598-603). Yaw is the constant hold_yaw.
- offb_vel_step (scenarios.py:243): `send_vel` (run_scenario.py:495-500), mask 0b100111000111 = velocity +
  yaw only; position and acceleration ignored (accel is NAN, not 0). Same for INDI and PID. Settle and
  hold use `send_pos` (mask 0b100111111000: position + yaw, drive.py:85,110).
- Rate: sp() is called when `t >= next_sp` with period SETPOINT_PERIOD=0.02 s (run_scenario.py:105,478-479),
  but only on pump() (ATTITUDE ticks); comment at :478 says that gives ~33 Hz. Same for both modes.
- Mode switch is the only difference: INDI = DO_SET_MODE AUTO/EXTERNAL1 with MC_INDI_EN=1 (drive.py:87-89);
  PID = DO_SET_MODE 6 OFFBOARD with MC_INDI_EN=0 (drive.py:91-93, param drive.py:53).
- Answer: yes, accel FF is sent in both, for the three trajectory scenarios. Not for the velocity step
  (neither mode has accel there).
- drive_pid.py (p6_g2_rate_pid_s333) is NOT a trajectory driver: rate multisine in POSCTL with
  manual_control only (drive_pid.py:20-22,60-62). It carries no setpoint stream; do not use it for FF.
- p6_refly2 g52_pid_* / G52_PID_REF.md PID flights: not opened (see Unverified).

## 2. Stock stack
- MAVLink SET_POSITION_TARGET_LOCAL_NED, MAV_FRAME_LOCAL_NED: unmasked fields go straight into
  trajectory_setpoint, ignored ones become NAN (mavlink_receiver.cpp:1252-1263); published only if
  accepts_offboard_setpoints (:1332-1342).
- PositionControl::setInputSetpoint copies pos/vel/acc (PositionControl.cpp:103-110). `_positionControl`
  adds P*(pos error) to the velocity FF (:134-136); `_velocityControl` computes acc_sp_velocity (PID on vel
  error, -D*vel_dot) and `addIfNotNanVector3f(_acc_sp, acc_sp_velocity)` (:187-190), i.e. the offboard
  acceleration is the FF and the PID output is added on top. `_accelerationControl` turns the sum into
  thrust/attitude (:215-231). So yes, FF is used with pos+vel also set.
- Gating: no dedicated parameter. Acceleration is dropped (a) when the mask ignores it (NAN) , (b) z only
  during takeoff rampup (MulticopterPositionControl.cpp:581-584), (c) whole setpoint replaced while
  not_taken_off / ground contact (:586-594), (d) MPC_ACC_DECOUPLE=1 removes the z accel from the tilt
  computation, horizontal FF unaffected (PositionControl.cpp:220-223; MulticopterPositionControl.cpp:575).
  Limits that clip it: MPC_TILTMAX_AIR, MPC_THR_MIN/MAX, MPC_XY_VEL_MAX (constrainXY prioritises P term,
  :140). MPC_ACC_HOR / MPC_JERK_* are trajectory-generator params and do not touch an offboard FF
  (not exhaustively verified, see below).

## 3. Harness changes so PID gets the same stream (no firmware change)
1. None for the setpoint stream itself: drive.py already sends identical send_pva/send_vel/send_pos to both.
2. Set the tuned stock gains for PID runs: drive.py:53 sets no MPC_*/MC_*_RATE_* gains (only BASE_PARAMS),
   so `pid` flights use stock defaults, not a tuned PID.
3. Set MPC_XY_VEL_MAX (and MPC_TILTMAX_AIR, MPC_Z_VEL_*) at least as high as INDI's limits, else lemniscate
   speed is clipped on PID only.
4. Pin MPC_ACC_DECOUPLE (log it) so z accel FF treatment is stated for the o2_circle_z comparison.
5. Do not use `MC_INDI_EN 1` params (MC_INDI_ROLL_P, XY_P ...) as the PID baseline: they are ignored by PID
   and GAINS=B/base does not tune PID.
6. Verify per run in the ulg: trajectory_setpoint.acceleration finite and equal to the sent ax/ay/az
   (log topic is already in LOG_TOPICS, run_scenario.py:81); assert in the checker.

## Unverified
- No PID trajectory flight log inspected; whether trajectory_setpoint.acceleration is finite in a PID ulg is
  from code reading only.
- The "~33 Hz" figure is from the code comment (run_scenario.py:478), not measured here.
- Whether a stock PID trajectory run exists under p82e4_heldout/p6_refly2 and with which MPC gains: not checked.
- MPC_ACC_HOR/JERK non-effect on offboard FF only partly grepped (MulticopterPositionControl.cpp:575-625).
