# P6.G5.9K kill in flight / P6.G5.9R re-arm, INDI mode (S301)
Rows: design/pr_review/MODE_GATE_AMENDMENTS.md lines 72-73; v1 text GATES.md G5.9 (line 381, S145 fixes line 393). Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt), speed 4, quad5in, seeds pre,1,2,3 (`pre` = pre-test flight, same driver, counted as a run).
## Flown (drive.py)
Stock take-off 3 m, POSCTL hover 15 s, INDI by DO_SET_MODE (nav_state 23), hold 10 s, KILL (v1 method: RC kill switch ch7 via rc_channels_override, RC_MAP_KILL_SW 7, GCS heartbeat 1 Hz, as bench/g5_events.py; sticks centred), wait disarm, unkill, re-arm, stock take-off, POSCTL 15 s, INDI re-entry, hold 10 s, POSCTL, land. v1 killed at hover in the same way (vehicle falls, commander disarms ~4.7 s later).
## Results (limits: motors 0 <= 1 command period = 1.25 ms from actuator_armed.kill rise; N1 thrust 10 % hover, tilt 5 deg, dip 0.3 m, no LOC)
| run | outputs 0 after kill rise (ms) | last module status (mode_active, outputs_published) after kill (ms) | nav 23 left after kill (ms) / disarm (ms) | N1 re-entry thrust % / tilt deg / dip m | stock take-off 1st s (report) |
|---|---|---|---|---|---|
| pre | 0.00 PASS | 1043.8 | 1050 / 4710 | 0.30 / 0.035 / 0.0056 PASS | 0.01 % |
| s1 | 0.00 PASS | 1102.5 | 1110 / 4780 | 0.33 / 0.049 / 0.0137 PASS | 0.01 % |
| s2 | 0.00 PASS | 1112.5 | 1120 / 4800 | 0.08 / 0.043 / 0.0061 PASS | 0.01 % |
| s3 | 0.00 PASS | 1092.5 | 1100 / 4770 | 0.40 / 0.006 / 0.0000 PASS | 0.01 % |
nav_state was 23 at the kill in all 4 runs; the first entry (before the kill) also passes N1 (0.2-0.4 %, <= 0.05 deg). Per-run `g59.json`, `n1n4.json`, `run.json`, `driver.log`.
## Verdicts
- G5.9K motors 0: PASS 4/4 (actuator_outputs all 0 at the first publication carrying the kill flag). Command-latency info: switch -> kill flag 8.75 ms (pre).
- G5.9K module must stop publishing: FAIL on the strict reading "no actuator_motors from mc_indi_control after the kill". The module has no kill/lockdown handling (grep in McIndiControl.cpp); it keeps running (status at 100 Hz, outputs_published true) until the commander leaves nav_state 23 (failsafe to RTL, nav 5) 1.05-1.12 s after the kill. The row gives no time limit; the owner reads 1.1 s. The module's actuator_motors cannot be told from the allocator's in the log (same topic), so the status time is the evidence; actuator_motors command is non-zero after the kill in all runs (stock path outputs are 0).
- G5.9R: N1 on re-entry PASS 4/4; 5 % first-second (stock take-off) 0.01 %, report only. States zeroed at exit/disarm: NOT VERIFIABLE (see below).
- Finding: with the INDI mode still selected after the kill, MAV_CMD_COMPONENT_ARM_DISARM is denied (4/4, the mode reports "Landed", can_arm_and_run false, user-intended mode stays 23 after disarm). Re-arm worked only after POSCTL was selected on the ground (driver does this, logged as `rearm_try_in_indi_mode` and `posctl_on_ground` in run.json).
## States-zeroed: what is missing
Checker g5_rows_check.g59b reads indi_pos_status and indi_rate_status (v1 topics); they do not exist in this build (NOT-COMPUTED in g59.json; g59d likewise, N1 replaces it; key2 g5_rows_key2.py stops with a KeyError on indi_rate_status, no state touched). indi_control_status is published only while the mode is active: 0 samples between disarm and re-arm, so exit/disarm state cannot be read. First status sample at each entry (g59.json) shows increments of 1e-6 to 2e-3 (torque_increment, thrust_increment), setpoint_hold 1, scales 1; acceleration_setpoint is NaN at the second entry in 1 of 4 runs (pre) and a small number in the others (loop already ran 0.1-0.2 s). This does not show zeroing; no new metric was invented.
## Reproduce
    indi_flight/bench/run_wt_control.sh -n g59_sN -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_9_s301/drive.py 4 sN N      (N = 1,2,3; pre = `drive.py 4 pre 1`)
    python3 indi_flight/results/p6_g5_9_s301/score.py indi_flight/results/p6_g5_9_s301/sN    (calls g5_rows_check g59a/g59b/g59c + n1n4_edges.py; N1 lines = the second "entry" row)
Raw logs flight.ulg (157 MB each), px4.log, gz.log are git-ignored; `git status --porcelain -uall` lists only small json/py files.
## Unverified
Second key for G5.9a (not applicable); module-silence only via status (100 Hz) not actuator_motors; N4 of the kill exit (23 -> 5) reads FAIL in n1n4_edges (failsafe RTL after kill, not scored here); wind/seed effects only Gazebo noise seed; failed attempts (re-arm denied in mode 23) not kept.
