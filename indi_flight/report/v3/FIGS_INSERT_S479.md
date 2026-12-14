# Figure insertion into report v3 (S479)
Pages: 87 (was 82). Build: build.sh, 0 undefined references, 0 "??", no LaTeX errors.
Each caption says PID = PID_PARAMS=none with MPC limits pinned to INDI's. The batch note (illustration on freeze ba446c3a, no gate verdict changes) is stated once in the intro paragraph before F08 (ch 07) and once at F11 (ch 08, separate chapter).

| Figure | Section | Take-away |
|---|---|---|
| p10_rms_wind (F08) | 07 sec:val_g3_pid, after g3_fault | horizontal RMS INDI 0.224/0.241 m vs PID 0.786/0.879 m (no wind/wind) |
| p10_traj_mean (F09) | 07 sec:val_g3_pid | PID lags and under-reaches y peaks; INDI follows |
| p10_gust_hover (F10) | 07 sec:val_g3_pid | peak deviation 0.24-0.29 vs 0.47-0.53 m; gust along y (NED) |
| p10_vstep (F11) | 08 sec:lim_step, after step_rp_overlay | INDI rise 0.37 s, 8% overshoot; PID ~1.9 m/s at 5 s, no settling time claimed |
