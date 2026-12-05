# P6 thrust-floor scan (S316)

Scope: every INDI log under `indi_flight/results/p6_*` (excluding `p6_g5_5_s315`, `rootfs/` copies). INDI = log publishes `indi_control_status` samples; PID logs have none and are skipped (cannot be INDI).
Floor: `MC_INDI_THR_MIN` = 0.12 from each log's initial parameters. Window: `trajectory` segment when run.json has one, else the whole INDI-active log. Only samples with thrust_measured > 0 count (zeros = mode inactive).
Min thrust = minimum thrust_measured in the window. % = share of window samples with thrust_measured <= 0.121. Touched = min <= 0.121.
Script column: `g55_z_trace.py` run unchanged on the log (needs run.json `trajectory` and flight.ulg), its own cruise-window `frac` at 0.122 for comparison.

| results folder | run | min thrust | % time <= 0.121 | window | touched | script g55_z_trace.py |
|---|---|---|---|---|---|---|
| p6_g2_accel_amp_s299 | amp0p25/z.ulg | 0.1218 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g2_accel_amp_s299 | amp0p5/z.ulg | 0.1201 | 1.2 | whole INDI log | yes | no trajectory key |
| p6_g2_accel_amp_s299 | amp1p0/z.ulg | 0.1195 | 6.9 | whole INDI log | yes | no trajectory key |
| p6_g2_accel_inv_s304 | ms_a0p05/z.ulg | 0.1250 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g2_accel_inv_s304 | pre4/z.ulg | 0.1255 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g2_accel_inv_s304 | step_a0p03/z.ulg | 0.1257 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g2_accel_inv_s304 | step_a0p1/z.ulg | 0.1249 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g2_accel_pretest_s296 | z_amp0p5_seed1.ulg | 0.1201 | 1.4 | whole INDI log | yes | no run.json |
| p6_g2_accel_pretest_s296 | z_amp0p5_seed1_hold.ulg | 0.1201 | 1.3 | whole INDI log | yes | no run.json |
| p6_g2_accel_pretest_s296 | z_amp1p0_seed1.ulg | 0.1196 | 7.3 | whole INDI log | yes | no run.json |
| p6_g2_accel_pretest_s296 | z_amp1p0_seed1_hold.ulg | 0.1197 | 6.7 | whole INDI log | yes | no run.json |
| p6_g2_accel_s297 | seed1/z.ulg | 0.1196 | 7.2 | whole INDI log | yes | no trajectory key |
| p6_g2_accel_s297 | seed2/z.ulg | 0.1195 | 6.3 | whole INDI log | yes | no trajectory key |
| p6_g5_10_s311 | indi1/flight.ulg | 0.0677 | 2.8 | whole INDI log | yes (flag: entry/tail transient at 4.4 s and 15.3 s, not a sustained floor) | no trajectory key |
| p6_g5_11_s308 | indi1/flight.ulg | 0.1250 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_11_s308 | indi2/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_11_s308 | indi3/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_2_s299 | s1/flight.ulg | 0.1198 | 3.6 | whole INDI log | yes | no run.json |
| p6_g5_2_s299 | s2/flight.ulg | 0.1199 | 3.8 | whole INDI log | yes | no run.json |
| p6_g5_2_s299 | s3/flight.ulg | 0.1199 | 3.7 | whole INDI log | yes | no run.json |
| p6_g5_3m_s300 | s1/flight.ulg | 0.1232 | 0.0 | whole INDI log | no | no run.json |
| p6_g5_3m_s300 | s2/flight.ulg | 0.1235 | 0.0 | whole INDI log | no | no run.json |
| p6_g5_3m_s300 | s3/flight.ulg | 0.1235 | 0.0 | whole INDI log | no | no run.json |
| p6_g5_5_s311 | indi_o1_lemniscate_s1/flight.ulg | 0.1213 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o1_lemniscate_s2/flight.ulg | 0.1211 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o1_lemniscate_s3/flight.ulg | 0.1216 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o2_circle_z_s1/flight.ulg | 0.1260 | 0.0 | traj | no | ok: min 0.1278, frac<=0.122 0.0% |
| p6_g5_5_s311 | indi_o2_circle_z_s2/flight.ulg | 0.1259 | 0.0 | traj | no | ok: min 0.1268, frac<=0.122 0.0% |
| p6_g5_5_s311 | indi_o2_circle_z_s3/flight.ulg | 0.1251 | 0.0 | traj | no | ok: min 0.1265, frac<=0.122 0.0% |
| p6_g5_5_s311 | indi_o3_lemniscate_gust_s1/flight.ulg | 0.1212 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o3_lemniscate_gust_s2/flight.ulg | 0.1212 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o3_lemniscate_gust_s3/flight.ulg | 0.1219 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o4_lemniscate_payload_s1/flight.ulg | 0.1211 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o4_lemniscate_payload_s2/flight.ulg | 0.1213 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o4_lemniscate_payload_s3/flight.ulg | 0.1211 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o5_zsine_com_shift_s1/flight.ulg | 0.1199 | 37.8 | traj | yes | ok: min 0.1199, frac<=0.122 45.4% |
| p6_g5_5_s311 | indi_o5_zsine_com_shift_s2/flight.ulg | 0.1199 | 38.6 | traj | yes | ok: min 0.1199, frac<=0.122 45.5% |
| p6_g5_5_s311 | indi_o5_zsine_com_shift_s3/flight.ulg | 0.1198 | 36.7 | traj | yes | ok: min 0.1198, frac<=0.122 45.4% |
| p6_g5_5_s311 | indi_o6_zsine_mass_s1/flight.ulg | 0.1199 | 37.9 | traj | yes | ok: min 0.1199, frac<=0.122 45.4% |
| p6_g5_5_s311 | indi_o6_zsine_mass_s2/flight.ulg | 0.1199 | 38.4 | traj | yes | ok: min 0.1199, frac<=0.122 45.6% |
| p6_g5_5_s311 | indi_o6_zsine_mass_s3/flight.ulg | 0.1198 | 36.7 | traj | yes | ok: min 0.1199, frac<=0.122 45.1% |
| p6_g5_5_s311 | indi_o7_lemniscate_tau2_s1/flight.ulg | 0.1211 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o7_lemniscate_tau2_s2/flight.ulg | 0.1212 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_o7_lemniscate_tau2_s3/flight.ulg | 0.1215 | 0.0 | traj | no | script error ZeroDivisionError: float division by zero |
| p6_g5_5_s311 | indi_offb_vel_step_s1/flight.ulg | 0.1252 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_5_s311 | indi_offb_vel_step_s2/flight.ulg | 0.1250 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_5_s311 | indi_offb_vel_step_s3/flight.ulg | 0.1242 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_5_s311 | probe_s315/probe_o6_thrmin005_s1/flight.ulg | 0.0710 | 43.9 | traj | no (probe, floor 0.05) | ok: min 0.0710, frac<=0.122 0.0% |
| p6_g5_8_s303 | link1/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | linkq1/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | linkq2/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | linkq3/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | rc1/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | rc2/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_8_s303 | rc3/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_9_s301 | pre/flight.ulg | 0.0000 | 1.7 | whole INDI log | yes (flag: kill-test: samples <=0.121 are the post-kill fall (not the floor)) | no trajectory key |
| p6_g5_9_s301 | s1/flight.ulg | 0.0000 | 1.7 | whole INDI log | yes (flag: kill-test: samples <=0.121 are the post-kill fall (not the floor)) | no trajectory key |
| p6_g5_9_s301 | s2/flight.ulg | 0.0000 | 1.8 | whole INDI log | yes (flag: kill-test: samples <=0.121 are the post-kill fall (not the floor)) | no trajectory key |
| p6_g5_9_s301 | s3/flight.ulg | 0.0000 | 1.7 | whole INDI log | yes (flag: kill-test: samples <=0.121 are the post-kill fall (not the floor)) | no trajectory key |
| p6_g5_9k_s303 | s1/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_9k_s303 | s2/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |
| p6_g5_9k_s303 | s3/flight.ulg | 0.1261 | 0.0 | whole INDI log | no | no trajectory key |

## Touched P6 rows

Clear floor hits (sustained or cruise): `p6_g2_accel_amp_s299`, `p6_g2_accel_pretest_s296`, `p6_g2_accel_s297`, `p6_g5_2_s299`, `p6_g5_5_s311`

Flagged, not counted as floor hits: `p6_g5_9_s301` (kill test, low samples at the kill), `p6_g5_10_s311` (transient at mode entry/tail, min 0.068).

Not touched (min > 0.121): p6_g2_accel_inv_s304, p6_g5_3m_s300, p6_g5_8_s303, p6_g5_9k_s303, p6_g5_11_s308, p6_g5_5_s311 lemniscate o1/o3/o4/o7, o2 circle_z, offb_vel_step, probe (floor 0.05), and p6_g2_accel_amp_s299 amp0p25.
