# P8.3.c PID +-20 % sensitivity on the tuned PID set (2026-12-10)

Mirrors INDI e4 (design/tuning/TUNING_RESULTS.md, "e4"): H1 (traj_lemniscate, seed 3, no wind) flown with one outer gain at a time at +-20 %,
plus model margins at the same points. Nominal = indi_flight/bench/params/quad5in_pid_tuned.params (att P 12, MPC_XY_P 0.8, MPC_XY_VEL_P_ACC 3.0), H1 h_rms 0.411 (CAMPAIGN.md).
Binary /tmp/indi_pr_control/build/px4_sitl_indi (same as the campaign). Param readback in each driver.log checked: the changed gain reads back at its set value, the others at nominal.

| gain | value | H1 h_rms m | ratio to nominal | h_max m | z_rms m | model att PM/GM (roll, pitch) | model xy-accel PM/GM (roll, pitch) |
|---|---|---|---|---|---|---|---|
| nominal | 0.8 / 3.0 / 12 | 0.411 | 1.00 | 0.668 | 0.043 | 53.4/17.3, 52.3/16.7 | 69.8/12.1, 69.8/11.6 |
| MPC_XY_P | 0.64 | 0.420 | 1.02 | 0.692 | 0.042 | 53.4/17.3, 52.3/16.7 | 72.4/12.1, 72.5/11.7 |
| MPC_XY_P | 0.96 | 0.393 | 0.96 | 0.652 | 0.034 | 53.4/17.3, 52.3/16.7 | 67.3/12.0, 67.4/11.6 |
| MPC_XY_VEL_P_ACC | 2.4 | 0.488 | 1.19 | 0.834 | 0.032 | 53.4/17.3, 52.3/16.7 | 68.4/13.4, 68.4/13.0 |
| MPC_XY_VEL_P_ACC | 3.6 | 0.350 | 0.85 | 0.597 | 0.083 | 53.4/17.3, 52.3/16.7 | 69.6/10.8, 69.7/10.4 |
| MC_ROLL_P = MC_PITCH_P | 9.6 | 0.428 | 1.04 | 0.728 | 0.037 | 59.1/19.3, 58.1/18.7 | 66.3/13.1, 66.3/12.7 |
| MC_ROLL_P = MC_PITCH_P | 14.4 | 0.410 | 1.00 | 0.712 | 0.026 | 48.8/15.7, 47.6/15.2 | 72.2/11.1, 72.2/10.7 |

PM in deg, GM in dB. Rate loop is unchanged at every point (PM 54.7 roll / 57.4 pitch, GM 10.0 / 10.6 dB model). Single flight per point (one seed): the INDI H1 repeat spread
was 0.184-0.193 m horizontal (about 5 %) and z_rms 0.020-0.048 m; PID z_rms here is 0.026-0.083 (xyvp36 0.083 is the one point far outside the nominal 0.043, same pattern as INDI att P 8).

## Verdicts (same wording as INDI e4)
- Horizontal scores degrade smoothly: YES. h_rms ratio 0.85-1.19 (INDI 0.88-1.13), monotonic in all three gains (XY_P 1.02 / 1 / 0.96; XY_VEL_P_ACC 1.19 / 1 / 0.85, strongest lever, lower gain is worse;
  att P 1.04 / 1 / 1.00, flat). No cliff, no failed flight (all rc 0). Raising XY_VEL_P_ACC improves tracking (0.85) but z_rms rises to 0.083, outside the repeat spread.
- Holds margins at +-20 %: NO. Rule used = PID_GAIN_DESIGN.md (every PM >= 45 after the measured rate-loop bias, roll -3.1 / pitch -3.4 deg, every GM >= 6 dB). Failing point:
  MC_ROLL_P = MC_PITCH_P 14.4, attitude loop pitch PM 47.6 - 3.4 = 44.2 deg (roll 48.8 - 3.1 = 45.7 passes). All other five points pass (att loop worst 48.9 at nominal, 54.7 at att 9.6;
  xy-accel worst model PM 66.3, GM 10.4 dB; model xyvel/xypos separation 3.0-4.7 against the 3.3 design target is 3.02 at XY_VEL_P_ACC 2.4 and 3.15 at 3.6, 3.22 at XY_P 0.96, i.e. below 3.3 at four points, a separation not a PM/GM criterion).
  Same structure as INDI: high att P limits the attitude loop. Nominal has only 3.9 deg PM margin there, so +20 % cannot hold.

## Commands (repo root; params copies build/p83c_sens/<tag>.params, each = nominal with the one changed line)
    run_wt_control.sh -n p83c_s_sens_<tag> -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PID_PARAMS=build/p83c_sens/<tag>.params -e WIND=0 -- python3 indi_flight/results/p82e4_heldout/drive.py traj_lemniscate sens_<tag> 3 pid
    run_wt_control.sh -t 600 -- python3 indi_flight/results/p82e4_heldout/track_metrics.py build/p82e4_heldout/sens_<tag>/flight.ulg .../run.json camp/m_sens_<tag>.json
    python3 indi_flight/bench/pid_outer_model.py --params build/p83c_sens/<tag>.params     # tags: xyp064 xyp096 xyvp24 xyvp36 att96 att144
Outputs: camp/m_sens_<tag>.json; rows family sens_pm20 in campaign.csv.

## Unverified
- Margins are model only (pid_outer_model.py); the outer-loop bias was only measured at nominal xy PM (flown 48.6-49.8 vs model 69.8, about -20 deg, CAMPAIGN.md section 1). With that bias the xy-accel PM of the +-20 % points would be about 46-52 deg, near the 45 limit; not flown with the accel-cell scorer at the off-nominal points.
- Single seed per point; ratios within about +-5 % are inside the repeat spread.
