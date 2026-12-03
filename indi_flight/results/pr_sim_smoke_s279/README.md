# pr/indi-sim smoke (S279)

Branch /tmp/indi_pr_sim = pr/indi-sim + one fixup commit 516a88d515 (see Build). Overall: PASS, with the notes below.

## Commands
- `indi_flight/bench/run_wt.sh` = copy of indi_project/docker/run.sh that also mounts the worktree (run.sh does not mount worktrees). Each call run alone.
- Build: `run_wt.sh -n smoke_build -t 3000 "cd /tmp/indi_pr_sim && make px4_sitl_indi" > build.log`
- Flight: `run_wt.sh -n smoke_fly -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_sim/build/px4_sitl_indi -- python3 indi_flight/bench/run_scenario.py --scenario hover --controller pid_default --model quad5in --seed 1 --speed 4 --sim v2 --sched --out hover_pid`
  (sim v2 -> SIM_GZ_ESC_FB=2, same as the 4040 airframe default; sim_scenario_player drives arm + offboard; takeoff 5 m, 30 s hold, land; speed factor 4)
- x500: same with `--model x500` (default sim v1), out `hover_x500`.
- Check: `run_wt.sh -- python3 indi_flight/bench/pr_sim_smoke_check.py hover_pid/flight.ulg` -> check_pid.json (pyulog only exists in the container).

## Build: PASS after 1 fixup
- Errors found with -Werror: 1 (-Wfatal-errors stops at first, none followed): GZMixingInterfaceESC.cpp:269 -Wdouble-promotion
  (`actuators.velocity(i) * 60.f`, protobuf double). Fixed with `(float)` cast, fixup commit 516a88d515 on top of a5b94d4ba5 (not amended, nothing rebased).
- Full rebuild rc=0 (290/290).

## Flight hover_pid (quad5in, stock PID, SIM_GZ_ESC_FB=2): PASS
- Flies: armed, takeoff detected, landed and disarmed by landing, exit_status ok, no crash.
- Altitude: max 4.99 m, hover mean 4.94 m (std 0.07 m) over the climb-to-land window used by check (hover phase std looser at the edges).  PASS
- esc_status esc_rpm, 4 motors, hover: 9536 rpm each (std 7 rpm), max 10057 rpm; esc_count 4, online flags 15. PASS (units rpm).
  = 998.6 rad/s. NOTE: this is below the 1500-2200 rad/s guess in the task; it matches the model: MPC_THR_HOVER 0.137, THR_MDL_FAC 1,
  SIM_GZ_EC_MAX 2700 rad/s -> sqrt(0.137)*2700 = 999 rad/s, and the archive's SIM_GZ_VIB_RPM reference 9540 rpm. Treat 1500-2200 as a wrong estimate.
- Rates (sim time): esc_status 772 Hz, sim_ground_truth 800 Hz (physics step 1.25 ms), actuator_motors 800 Hz. PASS
- sim_ground_truth present: q, angular_velocity, x y z, vx vy vz (no rotor speed field), so the rpm cross-check is via the model arithmetic above, not via ground truth. UNVERIFIED against a logged rotor speed.
- Console log (px4.log, 91 lines): 2 ERROR lines, both at start-up: `vision_target_estimator cannot run with CONFIG_MODULES_LANDING_TARGET_ESTIMATOR enabled` and `Task start failed (-1)`. Also 3 preflight WARNs (no GCS, no heading reference) before arming. No flood. PASS with note: the vision_target_estimator error is a board-config conflict, likely not from this branch (UNVERIFIED on main).

## gz_x500: PASS (short)
- hover_x500: exit_status ok, takeoff, land, disarm; same 2 start-up ERROR lines. Altitude/rpm not analysed (UNVERIFIED beyond a clean flight).
  Runner still applies its own params (IMU rate etc.), so this is "stock x500 model and airframe flies", not a strict defaults-only boot.
