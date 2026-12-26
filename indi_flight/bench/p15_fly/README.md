# P15 flight set-up (gz_x500, INDI mode)

`run.sh [run_name]` flies the built tree `/tmp/indi_upstream_c` headless in `px4-indi-sim` and writes
`build/p15_fly/<run_name>.ulg`. Build commands: `indi_flight/design/pr4_check/build_and_driver.md`.

Flight: params by `PX4_PARAM_` env (docs "Simulation Example"), AUTO take-off 2.5 m, 8 s wait, INDI
(AUTO/EXTERNAL1, nav_state 23), 10 s hold, +3 m x step (12 s), AUTO land, disarm.
Setpoints: MAVLink SET_POSITION_TARGET_LOCAL_NED at 50 Hz (sim time), published by PX4 as `trajectory_setpoint`
(position + yaw, no feedforward). `fly.py --hover S --step M` changes hold time and step (add to run.sh).
Exit 0: stayed in INDI until the land command and ended within 0.3 m of the target. It prints tilt and hover std,
not a pass/fail on them.
