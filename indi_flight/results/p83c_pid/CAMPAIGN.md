# P8.3.c PID campaign: tuned PID vs INDI set B (2026-12-10)

Set: P = indi_flight/bench/params/quad5in_pid_tuned.params (att P 12, XY_P 0.8, XY_VP 3.0), MC_INDI_EN 0.
Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 c7a23bd98cd7c4eeab770a8a2913fe698ff3011af6f28eae1ec802829f374548 (checked, matches c7a23bd9).
Param readback (driver.log "PID param ... readback", checked on lem s2, hover s2, H3 and bp y s3; the pre-test logs show the same):
MC_ROLL_P = MC_PITCH_P 12, MPC_XY_P 0.8, MPC_XY_VEL_P_ACC 3.0, MPC_Z_P 1.2, MPC_Z_VEL_P_ACC 5.0, rate K 1 / P 0.025 / I 0.06 / D 0.0009. All readbacks equal the set values.
Data: campaign.csv (all PID rows), camp/ (scorer outputs), att12/ (pre-test, reused as s1 for bp x and lemniscate). Raw logs under build/ (not committed).
Seeds: every flight is a distinct output name; the pre-test flights bp_x_s1_att12 and pid_lem_s1 are reused (identical commands).

## Commands (R0 repo root, B=/tmp/indi_pr_control/build/px4_sitl_indi; scripts build/p83c_camp/qa.sh, qb.sh)
    run_wt_control.sh -n p83c_c_bp_<ax>_s<n>_att12 -t 1000 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -- python3 indi_flight/results/p83c_pid/drive_accel_pid.py 4 bp_<ax>_s<n>_att12 <n> <ax> 20 1.0
    run_wt_control.sh -t 600 -- python3 indi_flight/bench/g2_accel_cell.py build/p83c_pid/bp_<ax>_s<n>_att12/z.ulg --axis <ax> --Tp 20 --dist-csv .../disturbance.csv --mass 0.61 --c-source pid --out-json camp/... --out-md camp/...
    run_wt_control.sh -n p83c_c_pidc_<cell> -t 420 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -e WIND=<0|1> -- python3 indi_flight/results/p82e4_heldout/drive.py <scenario> pidc_<cell> <seed> pid
      scenarios: o1_lemniscate (lem s2, H3 s3 with WIND=1), offb_vel_step (s1,s2), hover (s1,s2), traj_lemniscate (H1 s3), o2_circle_z (H2 s3)
    scorers: training = results/p82e3_training/track_metrics.py; held-out = results/p82e4_heldout/track_metrics.py (same as INDI, each run via run_wt_control.sh)

## 1. xy break points, Tp 20 PID (att 12) vs INDI set B (Tp 10)
| | PID att 12, 6 cells x/y s1-s3 (campaign.csv) | INDI set B |
|---|---|---|
| valid cells | 6/6, all PASS, no flags | 3/6 (e2; 3 invalid: one line below crossover at Tp 10) |
| PM deg | 48.6-49.8 | 48.9-51.5 |
| GM dB (plateau) | 16.1-16.6 (15.8-16.1) | 8.9 |
| DM ms | 452-468 | 330-375 |
| crossover Hz | 0.29-0.30 | 0.38-0.41 |
INDI source: design/tuning/TUNING_RESULTS.md, e2 table row "B" (lines 8-12). Not like for like: INDI cells are Tp 10, PID cells Tp 20 (D-TUNE-E2 notes Tp 20 for the gate re-score), and the PID c source is the setpoint (--c-source pid). PID saturation share was 0.000 on the pre-test cell; not recomputed for the other five (build/sat_share.py not committed).
Crossover is near the low band edge (0.2 Hz line start): exactly 2-3 lines below it, margin thin; scorer flags none.

## 2. Training set (PID att 12 vs INDI set B)
| cell | PID | INDI B (source) |
|---|---|---|
| lemniscate s1 h_rms/h_max/z_rms/tilt | 0.513 / 0.839 / 0.042 / 38.9 | 0.213 / 0.385 / 0.035 / 43.1 (m_lem_s1_B.json) |
| lemniscate s2 | 0.512 / 0.864 / 0.039 / 39.0 | 0.214 / 0.378 / 0.022 / 43.0 (m_lem_s2_B.json) |
| vstep s1 rise / overshoot % / settle s / tilt | 1.09 s / -5.96 [old window: 2.98] / 4.80 / 30.8 | 0.43 / 1.20 [old window: 5.96] / 0.93 / 28.5 (m_vstep_s1_B.json) |
| vstep s2 | 1.22 s / -6.48 [old window: 2.51] / 4.80 / 30.8 | 0.45 / 0.93 [old window: 5.70] / 0.97 / 28.5 (m_vstep_s2_B.json) |
| hover s1 xy_rms / z_rms / tilt | 0.042 / 0.038 / 0.41 | 0.040 / 0.066 / 0.40 (m_hover_s1_B.json) |
| hover s2 | 0.057 / 0.036 / 0.36 | 0.043 / 0.027 / 0.64 (m_hover_s2_B.json) |
INDI source files under results/p82e3_training/ (TUNING_RESULTS.md e3 lines 24-33). Lengths in m. PID vstep settle 4.80 s equals the scorer's window cap (|e|>0.1 until tt<4.8): the PID never settles within +-0.1 m/s in the 5 s step, because its rise is slow (t90 1.1-1.2 s) and overshoot small; read as "not settled", not 4.8 exact.

## 3. Held-out, seed 3 (PID att 12 vs INDI set B)
| cell | PID h_rms / h_max / z_rms / z_max / tilt | INDI B (results/p82e4_heldout/README.md lines 10-18) |
|---|---|---|
| H1 traj_lemniscate | 0.411 / 0.668 / 0.043 / 0.086 / 34.9 | 0.184 / 0.310 / 0.020 / 0.054 / 38.7 |
| H2 o2_circle_z | 0.706 / 0.899 / 0.086 / 0.134 / 30.2 | 0.230 / 0.312 / 0.070 / 0.118 / 33.0 |
| H3 lemniscate, 3 m/s wind | 0.540 / 0.861 / 0.087 / 0.145 / 38.5 | 0.217 / 0.322 / 0.036 / 0.072 / 43.0 |
PID h_rms ratio to INDI B: H1 2.2x, H2 3.1x, H3 2.5x.

## Invalid / odd cells
- None invalid, no crash, no NOT-COMPUTED row; all flights rc 0, disarmed OK.
- Error: first scoring of H1/H2/H3 used the training track_metrics.py, which has no branch for traj_lemniscate/o2_circle_z (empty metrics) and gave H3 correctly; rescored with the held-out script (outputs overwritten before commit; the H3 values are identical from both scripts). Raw flights unaffected.
- Vstep settle 4.8 s = window cap, see section 2.

## Summary
1. Six xy break points (Tp 20) are all valid and pass: PM 48.6-49.8 deg, GM 16.1 dB, DM 452-468 ms, crossover 0.30 Hz; INDI B (Tp 10) has similar PM, lower GM (8.9), higher crossover (0.38-0.41), 3/6 valid.
2. Lemniscate tracking: PID h_rms 0.51 m vs INDI B 0.21 m (2.4x), h_max 2.2x; tilt 39 vs 43 deg.
3. Velocity step: PID is slow (rise 1.1-1.2 s vs 0.43-0.45) and no settle within 4.8 s; INDI settles in 0.93-0.97 s. Overshoot (new window): PID -5.96 / -6.48 % (never reaches the step) vs INDI 1.20 / 0.93 % [old window: PID 2.98 / 2.51 %, INDI 5.96 / 5.70 %].
4. Hover is comparable (xy rms 0.04-0.06 m both; PID z rms 0.036-0.038, INDI 0.027-0.066).
5. Held-out h_rms is 2.2x (H1), 3.1x (H2), 2.5x (H3, wind) INDI B; z rms 2.2x/1.2x/2.4x. Sensitivity flights (+-20 %) not flown, as instructed.
