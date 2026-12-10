# PID harness for P8.3.c (tuned PID flies INDI's cells), prepared 2026-12-10, nothing flown

## What changed (no firmware, no flights)
- `results/p83c_pid/pid_cfg.py` (new): before arming sets the matched MPC limits, then applies `PID_PARAMS=<file>` (name value per
  line; `none` = limits only, for the stock-default second reference), reads every value back into driver.log, refuses a file that
  changes a matched limit. `PID_PARAMS` unset aborts the run.
- `results/p82e4_heldout/drive.py`: `if not INDI:` block calls pid_cfg.apply (also stored in run.json `pid_params`). INDI path is
  byte-identical. Used for lemniscate, velocity step, hover, H1 (same setpoint stream and ff as INDI, mode = stock OFFBOARD).
- `results/p83c_pid/drive_accel_pid.py` (new, thin copy of `p82e2_accel_xy/drive.py`; a copy because the INDI cell enters mode 25 and
  runs the scenario player, the PID cell needs MC_INDI_EN 0 and OFFBOARD): holds the entry position with a send_pos stream in
  OFFBOARD, same force_multisine injector, Tp 20, np 5. Output `build/p83c_pid/<name>/z.ulg`.

## Matched limits (INDI value = initial parameters of INDI ulgs, e.g. p6_g5_shaped_ff_s309/work_g52_indi_s1; PID ulg identical before)
| parameter | INDI | PID run |
|---|---|---|
| MPC_XY_VEL_MAX | 12.0 | 12.0 |
| MPC_TILTMAX_AIR | 45.0 | 45.0 |
| MPC_Z_VEL_MAX_UP / _DN | 3.0 / 1.5 | 3.0 / 1.5 |
| MPC_ACC_UP_MAX / DOWN_MAX | 4.0 / 3.0 | 4.0 / 3.0 |
| MPC_ACC_HOR / HOR_MAX | 3.0 / 5.0 | 3.0 / 5.0 |
| MPC_ACC_DECOUPLE | 1 | 1 (pinned) |
All are stock defaults (4040_gz_quad5in sets none); pinned so a later default change cannot split the two. DECOUPLE 1 because INDI
flew with 1 (z acceleration ff kept out of the tilt computation); horizontal ff is unaffected either way (PID_FF_CHECK.md s2).
INDI also reads these same MPC_* params (McIndiPosControl.hpp:232-268). Tuned outer gains (XY_P, XY_VEL_P_ACC, Z_*) go in the params file.

## ff check on an existing PID log (read-only)
`build/p6_g5_shaped_ff_s309/work_g52_pid_s1/flight.ulg` (MC_INDI_EN 0, shaped step): trajectory_setpoint.acceleration finite in
4317/4342 samples, nonzero (>0.05) in 1242, max |a| 2.8 / 0.18 / 2.0 (x/y/z), identical to the INDI twin. `build/p6_g4_chatter50_s346/pid_sp33.ulg`:
finite 4486/4873, nonzero 2513, max 3.6 / 7.2 / 1.66. NaN samples are pre-offboard. No stock-PID o1/traj_lemniscate PID log was
found, so ff during the lemniscate itself is not yet seen; the first cell below checks it (acceleration non-NaN, nonzero).

## Commands (repo root; set P=indi_flight/bench/params/quad5in_pid_tuned.params, or the file with outer gains added)
Trajectory/step/hover cells (output `build/p82e4_heldout/<name>`; add `-e WIND=1` only for a wind cell):
```
R="indi_flight/bench/run_wt_control.sh -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PID_PARAMS=$P"
$R -n p83c_lem_s1 -- python3 indi_flight/results/p82e4_heldout/drive.py o1_lemniscate pid_lem_s1 1 pid > build/pid_lem_s1.out 2>&1   # seed 2: same, s2
$R -n p83c_vstep_s1 -- python3 indi_flight/results/p82e4_heldout/drive.py offb_vel_step pid_vstep_s1 1 pid > build/pid_vstep_s1.out 2>&1   # seed 2
$R -n p83c_hover_s1 -- python3 indi_flight/results/p82e4_heldout/drive.py hover pid_hover_s1 1 pid > build/pid_hover_s1.out 2>&1   # seed 2
$R -n p83c_h1 -- python3 indi_flight/results/p82e4_heldout/drive.py traj_lemniscate pid_h1 3 pid > build/pid_h1.out 2>&1   # H1, seed 3
```
Break points (xy, Tp 20, seeds 1-3, axis x and y, ~140 s sim, speed 4):
```
indi_flight/bench/run_wt_control.sh -n p83c_bp_x1 -t 1000 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PID_PARAMS=$P -- \
  python3 indi_flight/results/p83c_pid/drive_accel_pid.py 4 bp_x_s1 1 x 20 1.0      # also y; seeds 2, 3
```
Metrics for the first group: `indi_flight/results/p82e3_training/track_metrics.py` (same as INDI).

## Unverified
- Nothing here was run; syntax only (ast.parse). OFFBOARD entry in drive_accel_pid.py (assert main_mode 6) is untested.
- `g2_accel_cell.py` scores c = indi_control_status.acceleration_setpoint; a PID ulg has none. Use `--c-source recon` (stock-law
  replay, option exists) or add a PID c source before scoring; not checked that recon handles OFFBOARD/PID gains.
- PID ulgs still carry MC_INDI_* values (inert with MC_INDI_EN 0). Hover scenario with `pid` untested.
