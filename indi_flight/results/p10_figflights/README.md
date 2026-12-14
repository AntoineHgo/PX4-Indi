# p10_figflights

Purpose: figure-only flights (directive 2026-12-14) so report v3 figures compare INDI and stock PID on the same final freeze binary. They change no gate verdict. Plan: `report/v3/FIG_PLAN_S478.md`, "Flights missing".

Binary: `/tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4`, sha256 3d97667b35df... (the loop refuses to run otherwise). Firmware and parameters unchanged.
INDI = frozen defaults as in `p98_refly/g5_refly`. PID = MC_INDI_EN=0, `PID_PARAMS=none` (MPC limits pinned to INDI's by `p83c_pid/pid_cfg.py`, no `quad5in_pid_tuned.params`).

Cells (30 flights, sequential, 420 s timeout each; driver `p84b_campaign/drive.py`):
- M1 lem6 (o1_lemniscate, no wind): INDI s4-5, PID s1-5
- M1b vstep (offb_vel_step): PID s1-3
- M2 wind6 (o1_lemniscate, WIND_STEADY=6 WIND_PEAK=7.5): INDI + PID s1-5
- M3 gust_hover18 (gust_x, WIND_STEADY=3 WIND_PEAK=18): INDI + PID s1-5

Raw logs: `build/p10_figflights/<cell>_<stack>_s<N>/flight.ulg` (+ run.json, `<run>.out`). Status: `status.txt` (cell stack seed rc ulg sha-prefix; DONE at the end).

Pre-test (lem6 PID s1, wind6 INDI s1, gust_hover18 PID s1; kept as batch flights): all rc 0, took off to 5 m, flew the scenario (median xy error to trajectory_setpoint ~3 cm, no crash),
MC_INDI_EN 0 in PID logs and 1 in the INDI log, vehicle_local_position_groundtruth logged at ~700 Hz, wind applied (disturbance_trigger in run.json meta). Note: the gust_hover18 PID hover only moved ~0.6 m.

Batch: `setsid nohup indi_flight/results/p10_figflights/fly_loop.sh > build/p10_figflights/loop.out 2>&1 &` (PID in the hand-off message).
Resume after a stop: run the same command; flights whose ulg exists are skipped.
