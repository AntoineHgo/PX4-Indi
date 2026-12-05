# 33 Hz line with stock PID (S322): cruise harsh s1, PID vs INDI

Command (one flight, wall timeout 420 s, exit ok, landed):
  indi_flight/bench/run_wt_control.sh -n s322_pid_cruise -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g4_pretest_s319/drive_pid.py cruise harsh 1 cruise_harsh_s1_pid
  drive_pid.py = drive.py with MODE "pid" (MC_INDI_EN 0, stock OFFBOARD main 6, no INDI DO_SET_MODE). Same profile, seed, setpoint stream.
Line check (Docker, same ulg window 69.5-100.5 for both, which the S320 INDI analysis used):
  python3 indi_flight/bench/setpoint_line_check.py <flight.ulg> --t0 69.5 --t1 100.5

Log: indi_flight/results/p6_g4_pretest_s319/cruise_harsh_s1_pid/flight.ulg (raw, not committed)
INDI reference (rerun, same script): indi_flight/results/p6_g4_pretest_s319/cruise_harsh_s1/flight.ulg

| quantity | PID s322 | INDI s319 |
|---|---|---|
| trajectory_setpoint rate | 33.333 Hz, dt std 0.06 ms | 33.333 Hz, dt std 0.00 ms |
| successive-sample change (pos/vel/acc x,y) | 99 % | 100 % |
| peak in 25-45 Hz | 33.25 Hz, rms 2.82e-4 | 33.25 Hz, rms 4.25e-4 |
| 66.7 Hz (2*f_sp) rms | 6.5e-5 | 8.9e-5 |
| 100 Hz (3*f_sp) rms | 2.5e-5 | 7.8e-5 |

Conclusion: the 33.3 Hz line is present with stock PID too (about 2/3 of the INDI amplitude at 33 Hz), so it is not INDI-only. It tracks the 33.3 Hz setpoint stream in both modes, which supports the setpoint stream as the source. Harmonics at 66.7 Hz are present in both modes.
Caveat: PID traj starts about 1.1 s earlier in ulg time (entry 61.64 vs 62.78 driver-sim s), so the fixed window is not exactly the same lemniscate segment for both; the line is well above the floor in both, so the verdict does not depend on it.
