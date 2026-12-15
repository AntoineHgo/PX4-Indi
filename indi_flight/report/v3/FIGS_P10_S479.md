# Figures F08-F11 from the P10 figure flights (S479)

Script: `indi_flight/bench/report_figs_v3/p10_flight_figs.py` (self-test: `--selftest`, `tests/test_p10_flight_figs.py`). Output: `indi_flight/report/pdf_v3/figures/p10_*.pdf/.png`.
Signal: simulator ground truth vs interpolated trajectory_setpoint (as F01-F03). All figures: same final freeze (3d97667b = sha256 of the SITL binary built from commit ba446c3a; ver_sw = ba446c3a in all INDI/PID flights checked, S480); PID = MC_INDI_EN=0, PID_PARAMS=none, MPC limits pinned to INDI's as in drive.py (no tuned PID params). This is stated for the report caption.

- F08 `p10_rms_wind`: Per-axis and horizontal RMS position error on the lemniscate (truth vs setpoint), no wind and steady 6 m/s wind (peak 7.5), INDI vs PID, 5 seeds each (bar = mean, line = min-max, dots = seeds). Horizontal RMS INDI 0.224 m (0.220-0.228) no wind and 0.241 m (0.231-0.249) wind; PID 0.786 m (0.772-0.792) and 0.879 m (0.871-0.888): wind costs INDI +0.017 m (+8 %) and PID +0.093 m (+12 %), and INDI is about 3.5x better in both.
- F09 `p10_traj_mean`: Mean x, y, height of the ground-truth position vs time along the lemniscate, band min-max over 5 seeds, INDI and PID, no wind (left) vs wind 6 m/s (right), setpoint dashed. At this scale (+-5 m) the curves overlap the setpoint; PID visibly lags and under-reaches the y peaks, INDI follows, and wind changes neither much. Height panel spans only 0.15 m.
- F10 `p10_gust_hover`: Hover deviation from the pre-gust position (horizontal, y = gust axis, height) vs time from gust onset, gust_hover18 (steady 3, peak 18 m/s, 1-cos, 28 s), mean and min-max over 5 seeds. Peak horizontal deviation INDI 0.24-0.29 m, PID 0.47-0.53 m (about 2x), INDI is back at the pre-gust level within about 2 s after the peak while PID shows a second 0.13 m excursion.
- F11 `p10_vstep`: Ground-truth vx after a 0 -> 2 m/s velocity step, mean and min-max over 3 seeds (INDI from p98_g5 vstep_indi_s1-3, PID from p10). INDI 10-90 % rise 0.37 s, overshoot 8 %, within 5 % of 2 m/s after 3.9-4.9 s (slow creep down from the overshoot); PID rise 1.9 s, no overshoot, reaches about 1.9 m/s at 5 s (settling not reached in the 5 s window for 2 of 3 seeds).

Seeds: lem6 INDI s1-3 from `build/p98_g5` (earlier INDI run of the same frozen defaults, per README "p98_refly/g5_refly"; sha not checked in this task), s4-5 from p10; all other cells from p10.

## Gust check
The gust IS applied in both stacks: disturbance.csv shows a peak force fx 2.21-2.22 N in every one of the 10 flights, disturbance_trigger onset 75.278 s on the log clock, and the truth deviation spikes about 13 s after onset (the 1-cos peak). The deviation is small because the controller holds well: PID max horizontal deviation 0.47-0.53 m (matches the reported 0.6 m), INDI 0.24-0.29 m. The deflection is along y (east, NED), not x, in the ground-truth frame although the profile is called gust_x (the figure plots y); the wind axis mapping (dir_deg 0 -> y NED) is not verified here. Vehicle vx stays below 0.06 m/s. So the figure is not misleading, but the excursion is modest in absolute terms.

## Unverified / odd
- Height panel in F09 uses -(z - z_rest) as in g3_cache; the setpoint offset (about 0.03-0.07 m) between stacks/cells is the setpoint z differing per run, not an error.
- F11 vx is NED x; the step axis is not stated in run.json, but |vy| max is below 0.05 m/s so the step is along x.
- PID tracking error x RMS (0.67 m) is much larger than y (0.41 m), consistent with F01-F03 trends but not examined further.
