# P6.G2.STEP_RP, roll/pitch acceleration step on the frozen binary (S343)

Spec: GATES.md "Owner amendment Q55" (truth horizontal acceleration vs the setpoint, overshoot <= 5 %, 2 % settle <= 450 ms, 10 Hz zero-phase filter).

Binary `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4`, sha256 `356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2` (checked by step_fly.sh before every flight and again at the end). Firmware worktree HEAD 56a25bc633.

## Commands
```
python3 indi_flight/bench/g2_step_rp_accel.py --selftest                       # PASS (5 synthetic cases)
indi_flight/results/p6_g2_step_rp_s343/step_fly.sh AXIS SEED                   # roll|pitch, 1..3; wraps run_wt_control.sh -t 420, ~40 s wall
python3 indi_flight/bench/g2_step_rp_accel.py --json-dir indi_flight/results/p6_g2_step_rp_s343 build/p6_g2_step_rp_s343/step_{roll,pitch}_s{1,2,3}
python3 indi_flight/bench/g7_defaults_diff.py --flown-ulg build/p6_g2_step_rp_s343/<run>/flight.ulg --allow MC_INDI_EN   # host python, pyulog present
```
Raw logs: `build/p6_g2_step_rp_s343/<run>/flight.ulg` (+ steps.json, driver.log, rootfs, ...; not in git). Per-run JSON here: `step_<axis>_s<seed>.json`; `score_table.txt` = scorer output.

## Params flown
No TUNE overrides. step_drive.py sets only: MC_INDI_EN 1; SIM_GZ_ESC_FB 2, SIM_GZ_ERPM_DRP 0, SIM_GZ_SEED 0, SIM_GZ_GPS_DLY 110, SENS_GNSS0_DELAY 110, IMU_GYRO_RATEMAX 800,
IMU_GYRO_CUTOFF / IMU_DGYRO_CUTOFF (run_scenario constants) (harness/sim as in S336); and, after boot, rs.BASE_PARAMS + COM_RC_IN_MODE 1, COM_RCL_EXCEPT 7, MIS_TAKEOFF_ALT 10, NAV_DLL_ACT 0.
Dropped from the S336 driver: the TUNE hook (K 7/8.5/10 overrides) and the MC_INDI_W_MAX 2700 override (airframe 4040 sets W_MAX 2700, K 8.5, ACT_TC 0.033 itself).

## Flight check (roll s1, same shape in all six)
trajectory_setpoint acceleration (-2.6277, 0) for roll and (0, +2.6277) for pitch at heading ~90 deg, x/y position and velocity NaN, 1.5 s hold, nav_state 23, mode_active 1, setpoint_hold 0,
indi_control_status.acceleration_setpoint equal to it, logged setpoint edge = scheduled row time (0 ms), edges_logged_as_applied true in all six.

## Scorer notes
`bench/g2_step_rp_accel.py`. Signal = vehicle_local_position_groundtruth ax, ay (populated, ~800 Hz with dropouts, NED; equals d(vx,vy)/dt with correlation 0.99997, so it is used directly),
projected on the setpoint direction, uniform 1 kHz resample, filtfilt of a 2nd-order Butterworth 10 Hz (numpy implementation, scipy is not on the host; odd-extension padding, 1 s margins).
Hold = logged setpoint edge to release edge (1.5 s, not shortened by a margin). Settle null (= never) if the signal is outside the +-2 % band at the last sample of the hold.
Self-test: pass case (OS 1.52 %, settle 171 ms exact), 8 % overshoot (8.00 %, FAIL), settle 520 ms (521 ms, FAIL), 6 % gap (gap 6.00 %, never settles, FAIL), noise 0.08 m/s2 (filtered PASS, unfiltered 8.9 % / 1499 ms). PASS.

## Results (frozen binary, shipped defaults; a_sp 2.628 m/s2; gap = (a_sp - mean last 0.5 s)/a_sp, positive = shortfall)
| cell | OS filt % | settle filt ms | gap % | mean last 0.5 s | OS unfilt % | settle unfilt ms | tilt peak / mean deg (hold) | verdict |
|---|---|---|---|---|---|---|---|---|
| roll s1 | 5.49 | never | 9.4 | 2.380 | 5.61 | never | 22.0 / 15.6 | FAIL |
| roll s2 | 5.02 | never | 9.3 | 2.384 | 5.00 | never | 22.0 / 15.5 | FAIL |
| roll s3 | 5.18 | never | 9.3 | 2.383 | 5.46 | never | 22.0 / 15.5 | FAIL |
| pitch s1 | 3.96 | never | 9.0 | 2.391 | 4.02 | never | 22.1 / 15.7 | FAIL |
| pitch s2 | 5.66 | never | 10.2 | 2.359 | 5.63 | never | 22.1 / 15.7 | FAIL |
| pitch s3 | 3.57 | never | 9.3 | 2.384 | 3.60 | never | 22.0 / 15.6 | FAIL |
Verdict rule: PASS needs filtered overshoot <= 5 % and filtered settle <= 450 ms. All six cells FAIL on settle (never inside +-2 % of a_sp at the end of the hold: the steady acceleration
is 9-10 % below the setpoint, not the ~6 % of STEP_CREEP_CAUSE.md). Overshoot alone: roll s1 and s3 and pitch s2 exceed 5 % (filtered), roll s2 is 5.02 % (just over), pitch s1 and s3 are under.
The truth acceleration peaks early (peak filtered 2.72-2.78 m/s2) and then sags to ~2.38 (cause not analysed here; STEP_CREEP_CAUSE.md attributes the shortfall to drag). Per the owner amendment this is a real INDI finding.

## Flown vs shipped (G7)
`g7_defaults_diff.py --flown-ulg ... --allow MC_INDI_EN` on all six new logs: "flown check ok", 34 MC_INDI_* params, only MC_INDI_EN 0 -> 1 (allowed). (Its static v1 part still prints "12 class (i) mismatches", stale, ignored as in G7_ALL_S340.md.)

## Unverified
- Seeds 1-3 only change the run seed passed to the harness (SIM_GZ_SEED stays 0); results differ slightly across seeds, but what the seed randomises was not inspected.
- Tilt is reported only (peak/mean over the 1.5 s hold, acos(1-2(qx^2+qy^2)) of the truth attitude).
- t_on is the first logged setpoint sample (no more than one setpoint period after the scheduled row; measured 0 ms in roll s1).
- Filter is the in-script numpy Butterworth, not scipy.signal; checked only by the synthetic cases.
