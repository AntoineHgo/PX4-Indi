# P15 flight set-up (gz_x500, INDI mode)

`run.sh [run_name [new|old [fly.py args...]]]` flies a built tree headless in `px4-indi-sim` and writes
`build/p15_fly/<run_name>.ulg`. `new` = `/tmp/indi_upstream_c` (default), `old` = `/tmp/indi_upstream_old`.
Build commands: `indi_flight/design/pr4_check/build_and_driver.md`.

fly.py options:
- `--scenario smoke` (default, the flight below) `| touchdown | yaw_step | fast_entry | rpm_loss | sp_stop`
  - `rpm_loss` needs `--param SYS_FAILURE_EN=1`; add `--param MIS_TAKEOFF_ALT=30` so Return does not land before re-entry is tried.
  - `--entry cli`: enter with `commander mode ext1`.
  - `touchdown`: hold 5 s, z setpoint ramp at 0.5 m/s (position + vz) to 1 m below ground, held 15 s, no Land.
    Exit 0: auto disarm. Otherwise a disarm is sent at the end (`-f` if refused).
  - `yaw_step`: hold 5 s, +120 deg yaw and +3 m y steps, 12 s, land. Smoke exit 0: stayed, error < 0.3 m and < 10 deg.
  - `fast_entry`: OFFBOARD +20 m x step, INDI requested once above 30 deg tilt, 10 s, hold 8 s, land.
    Exit 0: still armed after the 10 s; refused or accepted is in the JSON.
- `--param NAME=VALUE` (repeatable): extra PX4 parameter.
- `--hover S`, `--step M`: smoke hold time and step.

The JSON gives the `vehicle_local_position` rate and largest gap as logged.

Flight: params by `PX4_PARAM_` env (docs "Simulation Example"), AUTO take-off 2.5 m, 8 s wait, INDI
(AUTO/EXTERNAL1, nav_state 23), 10 s hold, +3 m x step (12 s), AUTO land, disarm.
Setpoints: MAVLink SET_POSITION_TARGET_LOCAL_NED at 50 Hz (sim time), published by PX4 as `trajectory_setpoint`
(position + yaw, no feedforward).
Smoke exit 0: stayed in INDI until the land command and ended within 0.3 m of the target. It prints tilt and hover std,
not a pass/fail on them.
