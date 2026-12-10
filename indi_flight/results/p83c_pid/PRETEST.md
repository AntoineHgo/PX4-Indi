# P8.3.c PID pre-test (2026-12-10, 2 flights, nothing committed, logs under build/)

Gains: bench/params/quad5in_pid_tuned.params (rate + outer). Binary /tmp/indi_pr_control/build/px4_sitl_indi. No docker strays before start.

## 1. Lemniscate seed 1 (PID_HARNESS.md command, rc 0, sim OK)
Log build/p82e4_heldout/pid_lem_s1/flight.ulg. Checks: initial params MPC_XY_P 0.7, MC_ROLLRATE_P 0.025, MC_PITCHRATE_D 0.0009, MC_INDI_EN 0;
MPC_XY_VEL_MAX 12, TILTMAX_AIR 45, ACC_HOR 3 / HOR_MAX 5, DECOUPLE 1 (all readbacks in driver.log). OFFBOARD entered (main 6) and held through
settle, traj, hold; nav_state set {2,4,14,17,18}, failsafe 0, no LOC. trajectory_setpoint.acceleration in the traj window: 594/594 finite,
591 nonzero, max |a| 3.6 / 7.2 / 0 (x/y/z; y 7.2 exceeds ACC_HOR_MAX 5, PID limits it, INDI same stream).
Score: p82e3_training/track_metrics.py (same as INDI B).
| | h_rms | h_max | z_rms | z_max | tilt max |
| PID tuned s1 | 0.644 | 1.068 | 0.045 | 0.085 | 38.7 |
| INDI set B s1 | 0.213 | 0.385 | 0.035 | 0.072 | 43.1 |
| INDI frozen base s1 | 0.226 | 0.415 | 0.059 | 0.112 | 43.9 |
No stock-PID (default gains) lemniscate value exists in TUNING_RESULTS.md / p82e3 README; not available as a reference.

## 2. xy break point, x, Tp 20, seed 1 (drive_accel_pid.py, rc 0)
Log build/p83c_pid/bp_x_s1/z.ulg. OFFBOARD DO_SET_MODE ack, main 6 entered at 64 s; nav_state 14 (OFFBOARD) held over the whole injection 79-182 s
(105 s), exit to POSCTL at 182 s, disarmed. Params as above (MPC_XY_P 0.7, MC_INDI_XY_P absent).
Scorer as is: `--c-source status` fails (no indi_control_status.acceleration_setpoint); `--c-source recon` fails (reads MC_INDI_XY_P/Z_P/XY_VP/Z_VP, absent in PID log).
Smallest valid way, no scorer edit: throwaway wrapper build/pid_score_wrap.py imports g2_accel_cell, wraps read_ulog to set
MC_INDI_XY_P=MPC_XY_P, Z_P=MPC_Z_P, XY_VP=MPC_XY_VEL_P_ACC, Z_VP=MPC_Z_VEL_P_ACC (0.7/1.2/2.4/5.0), then runs main with --c-source recon
(`--axis x --Tp 20 --dist-csv ... --mass 0.61`). Result (build/pid_bp_x_s1.md): PM 44.4 deg, GM 17.0 dB, plateau GM 15.5, DM 492 ms, crossover 0.25 Hz,
coh min 0.991, 29/29 kept. Cell flagged valid=False ONLY because "indi_control_status missing: mode_active, setpoint_hold, allocator state not checkable".
Caveats: recon is the P-only stock law (MPC_XY_VEL_I_ACC 0.4 / D_ACC 0.2 not modelled, velocity clamps not modelled); mass 0.61 forced, not checked against the PID run.
Needed for a proper scorer (not done): a PID c-source option that reads MPC_* gains (or logs the commanded acceleration), and a run-validity path
for logs without indi_control_status (use vehicle_status nav_state 14 and trajectory_setpoint constancy instead).

## Verdict
Campaign CAN start mechanically (both cells fly, params and OFFBOARD verified, ff present), with two conditions: (a) scoring xy cells needs the wrapper
or a scorer change plus a validity-gate decision (valid=False flag is structural); (b) lemniscate PID h_rms 0.64 m is 3x INDI B: a result, not a harness fault
as far as checked (ff present, limits matched), but cause not diagnosed (PID acc clamp 5 vs 7.2 requested is a candidate).
