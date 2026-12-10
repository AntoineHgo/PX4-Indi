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

## Scorer PID c-source (S415)
Edit: indi_flight/bench/g2_accel_cell.py `--c-source pid` (not pinned: `grep -rl g2_accel_cell indi_flight --include='*.sha256'` empty), test in bench/tests/test_g2_accel_cell.py. Uncommitted.
Signal chosen: vehicle_local_position_setpoint.acceleration[3] (NED), published by mc_pos_control every cycle (PositionControl::_acc_sp = trajectory feed-forward + P/I/D velocity
terms, MulticopterPositionControl.cpp getLocalPositionSetpoint). It is the PID output c of the same break point: drive_accel_pid.py injects nothing into the controller, the
break-point d is a plant force (disturbance.csv, as for INDI), so c is measured after the disturbance acts and before it is added anywhere. It is taken before _accelerationControl()
tilt / thrust limiting (limits change thrust_sp / attitude_sp only; _acc_sp is unchanged, saturation only feeds the integrator anti-windup), so L is the unsaturated loop gain.
Logged rate in the cell window: 88.9 Hz (8889 samples in 100 s, max gap 15 ms, no NaN) >= 8 x fmax = 64 Hz, so the scorer's rate check passes unchanged.
Validity path: run_validity(pid=True) replaces the indi_control_status checks (mode_active, setpoint_hold, allocator_valid, saturated, thrust_unachieved, motor masks) by
vehicle_status.nav_state == 14 over the whole window (state in force at the window start included); the landed check and every other check are unchanged.
Cross-check -c/a vs F: F_pid = (Kv + Ki/s)(Kp + s)/s^2 + Kd/(1 + s/(2 pi f_d)) from MPC_XY_P, MPC_XY_VEL_{P,I,D}_ACC, MPC_VELD_LP (D term = 1st-order AlphaFilter of the velocity
derivative); with an unfiltered D the worst phase was 26 deg (breach), with the filter 3.8 deg, so the model of the stock law is confirmed by the log. Tolerances unchanged.
Re-score of the pre-test cell (`--axis x --Tp 20 --dist-csv build/p83c_pid/bp_x_s1/disturbance.csv --mass 0.61 --c-source pid`): PM 44.10 deg, GM 19.13 dB (plateau GM 18.92),
DM 499 ms, crossover 0.25 Hz, coherence min kept 0.991, 29/29 kept, xcheck 0.21 dB / 3.8 deg, valid=False (PASS no). The only flag: "fewer than 2 coherent lines on each side of
crossover 0.25 Hz within 0.08..0.78 Hz (1 below, 9 above)". That is the cell design, not the scorer: the crossover sits at the lower edge of the injected band (first line 0.20 Hz),
so the stock PID needs lower-frequency excitation (lines below 0.2 Hz, longer Tp) for a valid cell; margins above are a candidate value, not a valid measurement. (Wrapper result
44.4 deg was the P-only recon; the full PID law moves PM by 0.3 deg here.)
INDI byte-identical: build/p6_g2_accel_xy_s341/x_amp1.0_s1 scored before/after the edit with the README command (--c-source status): `cmp` of out-json and out-md identical (md5 json d9c2e9b7..., md 2bff41c0...).
Self-test: `python3 indi_flight/bench/tests/test_g2_accel_cell.py` 18/18 passed (16 existing + test_pid_c_source_known_margins: synthetic PID loop with known L = F_pid T, inner lag 2 and 10 Hz,
PM 56.2/65.6 true vs 56.1/65.5 scored, GM 24.65 vs 24.61, valid, xcheck < 0.11 dB / 1.3 deg, same log vs P-PI law breaches the cross-check; test_pid_c_source_log_paths: signal read, refusal, nav_state cases).
