# S304 stock PID reference for the G5.8 data-link-loss lag (seed 1, hover, link variant)
Question: is the ~1 s exit lag vs (last telemetry_status gcs heartbeat + COM_DL_LOSS_T 3 s) stock PX4 behaviour?
Run: `indi_flight/bench/run_wt_control.sh -n g58pid1 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_8_s303/drive_pid.py 4 pid_link1 1 link`
`drive_pid.py` = `drive.py` with enter_indi skipped (fault hits POSCTL, nav 2, same 10 s hold; MC_INDI_EN etc. unchanged, module never active).
Numbers: `python3 pid_ref_times.py RUN_DIR NAV_FROM` (same definitions as score_g58.py; reproduces g58.json of link1).
| (sim s) | INDI link1 (nav 23) | PID pid_link1 (nav 2) |
|---|---|---|
| fault applied / last hb sent | 69.143 / 68.633 | 68.833 / 68.503 |
| last telemetry_status hb_gcs=1 | 69.899 (+1.27 s after sent) | 69.769 (+1.27 s after sent) |
| gcs_connection_lost rise | 73.906 (5.27 s after sent) | 73.774 (5.27 s after sent) |
| nav_state change | 23 -> 4 at 73.916 | 2 -> 4 at 73.784 |
| exit - (last hb stamp + 3 s) | +1.0175 s | +1.015 s |
| exit - flag rise | +0.010 s | +0.010 s |
| max excursion fault..exit+3 s (3D / horizontal) | 0.068 / 0.040 m | 0.099 / 0.091 m |
| telemetry_status interval (ms, 4 instances, fault-3..exit+3 s) | min 260-287, median 1000-1280, max 1270-1289 | min 260-285, median 1005-1283, max 1279-1289 |
Interval note: each instance publishes about every 1.0-1.29 s (bursts of ~0.26-0.29 s), so the last-stamp reference can be early by up to ~1.3 s; this bounds the reference error and exceeds the 17.5 ms miss.
Conclusion: same lag in stock: yes (1.015 s vs 1.0175 s; it is the telemetry_status stamp reference, the commander exits 10 ms after its own flag in both).
Unverified: one seed; hover only; raw logs untracked (git-ignored); the 1.27 s stamp offset cause (firmware re-stamp) not investigated.
