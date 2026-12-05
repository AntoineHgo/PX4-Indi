# CAUSE_S315: why INDI fails vertical RMS on o5/o6 (G5.5), PID passes

Verdict: the INDI collective-thrust floor `MC_INDI_THR_MIN` (default 0.12) is only 12 % below the quad5in hover thrust (0.137), so the
mode can accelerate downward by at most 1.2 m/s^2 while the z-sine needs 2.47. Downward half-cycles are clipped, the mean drifts up,
the sine loses gain and lags. It is a parameter/vehicle mismatch (test config + generic default), not a shaper, estimator, motor or
tracking-loop defect. One probe with `MC_INDI_THR_MIN` 0.05 (the airframe's `MPC_THR_MIN`) passes: V RMS 0.068 m.

## Scenario
`bench/scenarios.py:34` ZSINE_O6 = z sine, amplitude 1.0 m, w = pi/2 rad/s (period 4 s, 0.25 Hz), 4 laps, ramp 2 s (`traj` segment 18 s).
Peak reference: vz 1.57 m/s, az 2.47 m/s^2. o5 = same sine plus com_shift, o6 = same sine plus mass x1.15 (`scenarios.py:112-115`).
o2 circle_z: z_amp 0.75 m, w 1 rad/s -> az peak 0.75 m/s^2 (`scenarios.py:33`).

## Evidence (`bench/g55_z_trace.py RUN_DIR`, window = 3 whole periods of the cruise, truth = vehicle_local_position_groundtruth)
| run (s1 unless noted) | truth-ref RMS | gain / lag | mean offset | thrust at floor | floor-limited down accel |
|---|---|---|---|---|---|
| indi_o6_zsine_mass | 0.675 | 0.733 / 0.31 s | -0.57 m (up) | 45 % of cruise | 1.20 m/s^2 (need 2.47) |
| indi_o6 s2 / s3 | 0.624 / 0.648 | 0.740 / 0.731 | -0.52 / -0.54 | 46 / 45 % | same |
| indi_o5_zsine_com_shift s1 / s2 / s3 | 0.631 / 0.685 / 0.617 | 0.73 / 0.31 s | -0.52 / -0.59 / -0.51 | 45 % | same |
| indi_o2_circle_z s1 | 0.043 | 1.009 / 0.01 s | -0.04 | 0 % | 1.20 (need 0.75) |
| pid_o6_zsine_mass s1 | 0.024 | 1.019 / 0.01 s | -0.01 | n/a (thrust sp min 0.099, floor 0.05) | 6.2 |
| probe: indi_o6 with MC_INDI_THR_MIN 0.05 | 0.071 (scorer V 0.068, PASS, H 0.037) | 1.007 / 0.011 s | -0.06 | 0 % (min 0.071) | 6.2 |

Candidates:
- (a) shaper: absent in this build (see below). Raw trajectory_setpoint z vs analytic reference RMS 0.002 m, so the setpoint the module follows is the raw reference. Share 0.
- (b) z-loop phase/gain: the 0.73 gain and 0.31 s lag appear only where the floor is active (it is the clipped half-wave); with the floor moved the same loop gives gain 1.007, lag 0.011 s. A consequence, not an independent cause.
- (c) thrust saturation: not the motors (saturated flag 0, thrust_unachieved 0, motor_command 0.10-0.24 of 1) and not the upper limit; it is the lower thrust floor.
- (d) offset: mean-square error split (cruise): offset 0.33 (66 %), sine part at w 0.12 (24 %), rest 0.004 (<1 %); sums to ~0.46 vs 0.456 total. The offset is the rectification of the clipped downward half-waves (up phase is unclipped), not an uncompensated thrust gap.
- (e) estimator: truth-est RMS 0.02 m, est-ref 0.62-0.70 like truth. Share 0.
- Commanded vertical acceleration (indi_control_status.acceleration_setpoint[2]) reaches +7.3 m/s^2 (down) while thrust_measured sits at 0.1199 = floor 0.12 for 45 % of the time (ref az above the floor limit 34 % of the time).

## Mechanism (file:line, branch pr/indi-control e544a526e2)
- `src/lib/indi_accel_control/indi_accel_control.cpp:430` c_min = gain * mean_thrust_per_command * thr_min, and `:485-493` the collective is scaled up to c_min (`c < c_min` branch) and `constrain(..., _thr_min, _thr_max)`; the clamp also sets `_coll_clamped`, which freezes the blend (`:417`).
- `src/modules/mc_indi_control/McIndiControl.cpp:106` thrust_min = MC_INDI_THR_MIN; default 0.12 (`mc_indi_control_params.yaml:339-347`), and MC_INDI_THR_HOV default 0.5 (`:349`).
- Airframe `ROMFS/.../4040_gz_quad5in:55-56` sets only `MPC_THR_HOVER` 0.137 and `MPC_THR_MIN` 0.05 (used by PID); no `MC_INDI_*` override, and drive.py/batch_g55.sh set none. Available down accel = g (1 - 0.12/0.137) = 1.2 m/s^2 (PID: g (1 - 0.05/0.137) = 6.2).
- No shaper: `SetpointHold::select` (`SetpointHold.cpp:102-115`) passes trajectory_setpoint position/velocity/acceleration through unchanged; `IndiPositionLoop.cpp:100-120` hands them to the stock `PositionControl`. The only other z limits are MC_INDI_VMAX_DN 1.5 m/s (ref peak 1.57, minor) and the same limits the PID side has.
- o2 has the same floor but needs only 0.75 m/s^2 of the 1.2 available (thrust min 0.128 > 0.12, 0 % at floor), so it tracks.

## Classification
Test/config issue plus a design property: the floor default (0.12, from a generic hover 0.5 vehicle where it is 24 % of hover) is not scaled to the vehicle. Not a loop defect. It would also hit any real vehicle with a low hover thrust and a vertical manoeuvre asking > g (1 - thr_min/hover).

## Fix and gate rows
- Test-side (minimal): set `MC_INDI_THR_MIN` 0.05 (as `MPC_THR_MIN`) and, for consistency, `MC_INDI_THR_HOV` 0.137 in the quad5in INDI config (airframe defaults or driver params), reflown o5/o6 3 seeds (and PID not affected). Touches G5.5 rows o5, o6 (re-fly), and every earlier gate flown on quad5in with MC_INDI_THR_MIN 0.12 should be checked for floor activity (G3/G5 z-heavy rows; not checked here).
- Firmware-side option: derive the floor from the hover thrust estimate (e.g. thr_min = k * hover) or default it lower and document that it must be below hover; owner decision.

## Unverified
- Only one probe seed (o6 s1); o5 and seeds 2-3 not re-flown (their logs have identical floor statistics).
- MC_INDI_THR_HOV left at 0.5 in the probe (still passes); its effect on the z loop and on the G2 accel-input margin (results/p6_g2_accel_amp_s299) is not examined here.
- Whether other gates were affected by the floor was not checked.
Probe: `probe_s315/drive_probe.py` (drive.py with `MC_INDI_THR_MIN` 0.05 in FS), run `probe_s315/probe_o6_thrmin005_s1`.
