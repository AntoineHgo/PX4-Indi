# Key 2: `--c-source pid` in g2_accel_cell.py (commit af1d777f46)

Reviewer: independent second key, 2026-12-10. No flights, repo unchanged (mutations ran on a copy in /tmp/k2b, `git status` clean).
Disclosure: I opened PRETEST.md section "Scorer PID c-source" while looking for the log path, before this note was written; the code findings below were derived from the C++ and the scorer, not from its reasoning.

## Verdict: DISAGREES (one MAJOR: PID validity path is looser than INDI's). Signal, frame, sign, alignment and numbers AGREE.

## What was checked and holds
- Signal: `vehicle_local_position_setpoint.acceleration[3]` = `PositionControl::_acc_sp` (PositionControl.cpp:106 ff from trajectory_setpoint, :155-158 adds P/I/D velocity terms, :273 `getLocalPositionSetpoint`). It is set before `_accelerationControl()` (:160, thrust/tilt limiting acts on `_thr_sp` only; saturation only feeds the ARW into `vel_error`, :196-205). NED, m/s^2, same frame as the scorer's `a_ned`. Published at MulticopterPositionControl.cpp:737-738 after the INDI stage block, which is guarded by `_indi_enabled` (MC_INDI_EN 0 in the PID log), so it does not touch `local_pos_sp`. g2_accel_cell.py:139-146.
- Sign: c = -F a with F > 0 for the P-PI-D law (vel_error = -(kp p + v); D = -kd * vel_dot). Same sign convention as INDI; flipping c in the pid branch fails the self-test.
- Time alignment: c uses the publish timestamp (`sp["timestamp"]`), as INDI uses `indi_control_status.timestamp`; a on `timestamp_sample`; slower stream linearly interpolated onto the faster (a 266.7 Hz; c logged 88.9 Hz, rate gate 64 Hz passes). The interpolation choice is unchanged INDI code (score_cell).
- Cross-check law (g2_accel_cell.py:208-216): `(kv + ki/s)(kp+s)/s^2 + kd/(1+s/(2 pi fd))` matches PositionControl.cpp:155 and :211 for a constant setpoint (I integrates vel_error, which carries the (kp+s)/s^2 factor; D acts on the AlphaFilter-ed derivative of velocity, MulticopterPositionControl.cpp:346). Gain mapping MPC_XY_P / MPC_XY_VEL_P_ACC / _I_ACC / _D_ACC / MPC_VELD_LP for x,y and the Z set for z is right (:507-520). On the real log the cross-check gives 0.21 dB / 3.8 deg (tolerance 1.5 / 10).
- INDI paths unchanged: branches `status`/`recon` and `run_validity(pid=False)` take the old code (self-test asserts it, test line 460; 18/18 pass).
- Re-score (`--axis x --Tp 20 --dist-csv build/p83c_pid/bp_x_s1/disturbance.csv --mass 0.61 --c-source pid`, build/p83c_pid/bp_x_s1/z.ulg): PM 44.10 deg, GM 19.13 dB (plateau 18.92), DM 499.1 ms, crossover 0.25 Hz, 29/29 kept, coh min 0.991. Identical to key 1 (PM 44.10, GM 19.13, 0.25 Hz). Cell valid=False only for "fewer than 2 coherent lines on each side of crossover 0.25 Hz (1 below, 9 above)", the unchanged INDI rule.
- Self-test mutations (copy of bench/, one at a time): flip pid c sign -> test_pid_c_source_log_paths FAILS; flip D sign in the law -> test_pid_c_source_known_margins FAILS (3.86 dB / 105.6 deg); drop the D filter -> FAILS (1.19 dB / 24 deg); nav_state target 14 -> 4 -> FAILS. Detected.

## Findings

### MAJOR 1: no saturation validity check on the PID path (looser than INDI)
g2_accel_cell.py:225-232 sets `st = None` for pid, which skips the whole `indi_control_status` block (:233-256), including the `saturated` / `thrust_unachieved` share <= SAT_SHARE_MAX (0.01) check. That check can hold for PID and is not "by construction" impossible: the stock stack saturates (tilt limit, thrust max, xy margin), and a saturated stretch breaks the linear loop gain just as it does for INDI. Observable in the log: `vehicle_local_position_setpoint.thrust` vs `acceleration` (the ARW condition `|acc_sp_xy| > |thrust_xy * g / hover|`, PositionControl.cpp:199), `actuator_motors` near 0/1, tilt vs MPC_TILTMAX_AIR. Checked by hand on this pre-test window (79-182 s): max |acc| 1.96 m/s^2, motors 0.132-0.142, ARW excess max 0.012 m/s^2, so this log is clean, but the scorer would not have flagged it otherwise. Required: add a saturation share check (and the analogue of `setpoint_hold`, e.g. no failsafe/setpoint-timeout, if the owner wants parity) before the campaign is used as evidence.

### MINOR 2: MPC_VELD_LP <= 0 makes the cross-check pass silently
`outer_law` divides by `fd` (g2_accel_cell.py:214); MPC_VELD_LP = 0 means unfiltered D in the stock code (MulticopterPositionControl.cpp:117-121) and gives `outer_law = nan` (verified). `nan > tolerance` is False, so no breach is raised and xcheck "passes". Latent only (log has 5.0). Fix: treat fd <= 0 as unfiltered D, or mark the cell INVALID.

### MINOR 3: stock velocity LP / notch not modelled and not checked
States velocity passes MPC_VEL_LP and the notch (MulticopterPositionControl.cpp:337-339, :104-110) before P and D. Law ignores them (log has MPC_VEL_LP 0, so exact here). The scorer neither models nor requires MPC_VEL_LP == 0 / notch disabled; with them on, the 3 Hz cross-check may mask or flag wrongly.

### MINOR 4: self-test gaps
- Dropping the I term (`kv + 0*ki/s`) leaves 18/18 passing: at 0.25 Hz the I term is ~0.9 dB / 6 deg, below the 1.5 dB / 10 deg tolerance, so neither the unit test nor the real cross-check can see a wrong I (also true in flight). The I term is then untested; either add a ki-dominant case or accept it explicitly.
- The z-axis PID gain mapping (`gi[1], gi[3]`, `gk[1], gk[3]`, g2_accel_cell.py:507-520) is untested: replacing the z group by the xy group leaves 18/18 passing (z cells are not in the xy campaign, but the path exists).
- The synthetic PID sim (test lines 378-410) shares its law with `outer_law`, so it validates internal consistency, not agreement with the C++ (done above by reading).

## Not looked at
Anti-windup interaction beyond "inactive in this log"; the DM threshold; MPC_XY_VEL_MAX / constrainXY clamps (not modelled, not checked against the log); the 0.61 kg mass (forced, not checked against the PID run).
