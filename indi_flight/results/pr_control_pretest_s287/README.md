# pr/indi-control first SITL flight (S287 pre-test, RETEST_PLAN section 1, speed 1, one flight)

Flew: yes, one flight, no crash, disarmed by landing. INDI mode entered, held 35 s, exited. NOT the full plan: the two
Position-mode phases were Hold (AUTO_LOITER) instead, see Deviations.

## Setup
- Worktree /tmp/indi_pr_control, branch pr/indi-control, HEAD 746546e2fd (not modified). Binary build/px4_sitl_indi/bin/px4
  (built 2026-12-04 03:42; HEAD sha above is the identity).
- Airframe 4040_gz_quad5in (SYS_AUTOSTART 4040, model quad5in_0 from indi_flight/sim/models), sim v2 (SIM_GZ_ESC_FB=2), speed 1.
- Params: boot env MC_INDI_EN=1, MC_INDI_W_MAX=2700 (module yaml defaults for G1/G2/K otherwise; quad5in_indi_defaults.params
  was NOT used, its names are the old module's), MIS_TAKEOFF_ALT 3, NAV_DLL_ACT 0, COM_RC_IN_MODE 4.
- Command: `indi_flight/bench/run_wt_control.sh -n s287_fly -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/pr_control_pretest_s287/drive.py`
  (drive.py = small driver reusing run_scenario.Sim; ana.py, osc.py = analysis). Log: flight/rootfs/fs/log/2026-12-04/02_56_43.ulg (untracked, 131 MB; do not commit).
- Mode: module logs `INDI mode registered, mode_id: 23`; `px4-commander mode ext1` switched into nav_state 23 (printed nothing).
  Exit by MAVLink DO_SET_MODE POSCTL was rejected (ack False); exit actually happened by the land command (21).

## Timeline (ULog time, vehicle_status.nav_state)
4 (loiter) -> 17 takeoff @30.65 -> 4 @36.76 -> 23 (INDI) @62.148 -> 18 (land) @97.138 -> 23 @104.99 (at disarm, commander falls back to the user-intended mode; module outputs nothing then).
INDI active 34.99 s (25 s planned + 10 s because the POSCTL request failed, so the "back to Position, hover 10 s" leg did not happen).

## Checks
- nav_state edges: PASS, entry 4->23 @62.148, exit 23->18 @97.138. Exit was to land, not to a stock hover mode.
- indi_control_status only between edges: PASS, 3495 samples, 100 Hz, first 62.189, last 97.129, 0 before/after.
- actuator_motors module samples only between edges: PASS by proxy (log has no source field): in the window actuator_motors is 800 Hz
  (not 1600), vehicle_torque_setpoint and vehicle_thrust_setpoint are 0 Hz (stock chain silent), outside 800 Hz with stock chain.
  After the exit the stock chain resumed immediately (last torque_setpoint before exit 97.138). Whether the module published 0 samples after
  exit is not separable in the log; status stopped at 97.129.
- Thrust step: entry +0.3 % (0.1366 -> 0.1370 mean motor cmd; max deviation +-1 s 3.7 %) PASS (<=20 %).
  Exit (to land): -13.5 % median step, 19.0 % max in +-1 s: PASS but marginal and not a hover-to-hover exit (landing command).
- Tilt jump: entry 0.27 deg PASS (<=5), exit 0.11 deg PASS.
- Height dip: entry 0.011 m PASS (<=0.3 m). Exit: not checked (exit was into landing, 1.84 m "dip" is the descent).
- Allocator refusals: none (no "INDI control" warning in px4.log; allocator_valid 1 for all samples; saturated 0, thrust_unachieved 0,
  thrust/yaw/roll-pitch scale min 1.0).
- esc_status rate: 733 Hz in INDI window (735 before, 727 after); rpm stale mask 0 and frozen mask 0 on all samples.
- hole_report.py (flight/.. 02_56_43.ulg, hole.json): sim PASS 0 holes, logger PASS 0, actuator_motors 3 holes 0.004 % PASS,
  vehicle_angular_velocity 4 holes 0.005 % PASS. Overall FAIL only because vehicle_torque_setpoint and vehicle_local_position_setpoint
  are legitimately silent for 35 s while the stock chain is off (an artifact of the tool on this mode, not a loop hole).
- Hold quality (INDI, 3 s after entry to exit): height mean 2.958 m std 0.007; x std 0.012 m (range 0.049), y std 0.008 m (range 0.041);
  truth rate RMS p 0.54, q 0.52, r 0.04 deg/s. osc_detector.py: no window flagged in the first windows (output printed truncated; see osc.py; sustained verdict not printed, not checked beyond 'flagged False' on the first 5 windows).
- setpoint_hold = 1 on all status samples and trajectory_setpoint is 0 Hz in the window: the MAVLink position setpoints the driver sent did
  not reach the mode (stock publishes 50 Hz outside). So the 35 s hold was the stale-setpoint hold (N3), not a constant-setpoint track.

## Deviations / unverified
1. Position mode was never entered: MAV_CMD_DO_SET_MODE (custom main 3) was rejected (ack False) both times, stayed in AUTO_LOITER (nav 4). Likely no manual-control source (COM_RC_IN_MODE 4, no stick stream); cause not investigated. So "Position hover 20 s" and "switch back to Position, hover 10 s, exit dip" are NOT tested.
2. Constant trajectory_setpoint tracking not tested (setpoint_hold always 1); how an external source feeds trajectory_setpoint to an ext mode is the open piece (mavlink only publishes it when accepts_offboard_setpoints / OFFBOARD nav_state, mavlink_receiver.cpp:1340,1464).
3. Speed 4 flight not done (spec: speed 1 only). quad5in params file not used (old names).
4. No code bug found; nothing blocked the flight. 17 ERROR vehicle_imu "timestamp error" lines in px4.log during the flight (repeated sample stamps, sim side); not analysed.
