# P6 G5.N5 stock regression, INDI module loaded, never entered (S301)

Gate row: MODE_GATE_AMENDMENTS.md line 99. Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt), speed 4, quad5in, nominal plant, matched GNSS delay 110 ms (SIM_GZ_GPS_DLY / SENS_GNSS0_DELAY), SIM_GZ_SEED 0, no wind. 6 flights, no re-fly, all driver "OK".
Flight (`drive.py`, args speed name seed MC_INDI_EN): stock AUTO as run_scenario._run_auto: take-off command to 3 m (MIS_TAKEOFF_ALT 3), hold 10 s, mission to a waypoint 20 m north of home at 3 m, RTL (RTL_RETURN_ALT 10), land, auto-disarm. No DO_SET_MODE to the INDI mode. Seed = Gazebo sensor-noise seed. The EN=1 px4.log shows `mc_indi_control: INDI mode registered, mode_id: 23`.
Limits (G5.4): overshoot <= 0.5 m (bounce <= 0.3 m), touchdown vz <= 0.8 m/s, tilt <= 10 deg, RTL height error <= 1 m, re-lift <= 0.15 m.
Scorer: `bench/auto_smoke_check.py` (keyed G5.4: touchdown, tilt, RTL height error, re-lift, land speed), per run score.json / score.txt. It skips the take-off overshoot without INDI ramp topics, so `summarize.py` calls its `takeoff_overshoot()` with the stock takeoff_status rampup->flight edge (no new metric). Truth = vehicle_local_position_groundtruth.

| run | MC_INDI_EN | overshoot m | touchdown vz m/s | max tilt deg | RTL h err m | never entered | verdict |
|---|---|---|---|---|---|---|---|
| en1_s1 | 1 | -0.063 | 0.711 | 0.27 | 0.060 | yes | PASS |
| en1_s2 | 1 | -0.092 | 0.687 | 0.24 | 0.112 | yes | PASS |
| en1_s3 | 1 | -0.105 | 0.710 | 0.27 | 0.113 | yes | PASS |
| en0_s1 | 0 | -0.094 | 0.705 | 0.31 | 0.085 | yes | PASS |
| en0_s2 | 0 | -0.082 | 0.692 | 0.15 | 0.097 | yes | PASS |
| en0_s3 | 0 | -0.076 | 0.711 | 0.34 | 0.086 | yes | PASS |

6/6 PASS; EN=1 indistinguishable from EN=0. Per run extras (bounce, re-lift) in score.txt and n5_row.json.
Never entered (`check_never_entered.py`, never_entered.json): nav_state set seen = {3,4,5,17} in all runs (never 23); indi_control_status samples 0; actuator_motors rate ratio 0.9988-0.9996 (single-publisher proxy, as n1n4_edges.py).

Reproduce (N in 1..3, E in 1 or 0, run name enE_sN, RUN_DIR = indi_flight/results/p6_g5_n5_s301/enE_sN):
    indi_flight/bench/run_wt_control.sh -n n5_enE_sN -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_n5_s301/drive.py 4 enE_sN N E
    python3 indi_flight/bench/auto_smoke_check.py RUN_DIR --json RUN_DIR/score.json > RUN_DIR/score.txt
    python3 indi_flight/results/p6_g5_n5_s301/check_never_entered.py RUN_DIR; python3 indi_flight/results/p6_g5_n5_s301/summarize.py
(`fly_rest.sh` ran runs 2-6 sequentially; run 1 was the pre-test with the same driver.)

Unverified: "module published no actuator_motors" is a proxy (same topic as the allocator, no per-publisher id in the log): zero indi_control_status samples and an unchanged sample rate. "RTL from 20 m" read as 20 m horizontal from home at 3 m height (RTL climbs to 10 m), not a 20 m altitude start. Overshoot is negative: the vehicle stayed below 3.0 m in the window.
