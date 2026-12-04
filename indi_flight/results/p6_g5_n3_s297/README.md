# P6.G5 N3 stale-setpoint hold, 3 seeds x 2 cases (S297)
Row N3 (MODE_GATE_AMENDMENTS.md line 97, Q39). 6 flights, all driver OK, disarmed. Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt, worktree untouched), airframe quad5in, speed 4, nominal plant (SIM_GZ_GPS_DLY 110, SENS_GNSS0_DELAY 110), seed = Gazebo seed (as S295). No stray containers at any start (docker ps = 0). The case A seed 1 pre-test is identical to the final flight and counts as seed 1.

## Setup
`drive.py` (from p6_g2_accel_pretest_s296/drive.py; injector removed): take-off 3 m, POSCTL 20 s, DO_SET_MODE INDI (nav_state 23), `sim_schedule.txt` written to the rootfs, run until entry + T_STOP, then stop the stream, 12 s of hold, POSCTL, land.
The player has no "stop stream" row (`_sp_held` is only ever set true), so the stream is stopped with the existing module command `px4-sim_scenario_player stop` (ModuleBase, no code change) issued by the driver at a sim-time instant (sim.t >= t_entry + T_STOP). The reference is taken by the scorer from the status edge, not from the driver instant.
- Case A (hover with offset): `0 anchor nav_state=23`, `500000 sp_hold 2 0 0` (setpoint = entry point + 2 m north, held 50 Hz). Stop at entry + 16 s; vehicle at 1.99-2.04 m, speed 0.03 m/s.
- Case B (1 m/s): `0 anchor nav_state=23`, `500000 sp_hold`, then pva rows every 0.1 s from entry + 1.0 s (1 m/s^2 for 1 s, then 1 m/s, x north, 81 rows). Stop at entry + 7.5 s (6.5 s into the ramp); vehicle speed 1.00 m/s at the stop.
Scored with bench/n3_stale_hold.py (status marker, truth at full rate: no INVALID). Tilt limit 50 deg = MPC_TILTMAX_AIR 45 + 5.

## Results (limits: engaged <= 1.0 s after last setpoint + 200 ms; hold RMS <= 0.3 m over the full window; tilt <= 50 deg)
| run | engaged s | hold RMS m | max tilt deg | speed at stale m/s | max horiz m (rep.) | marker-expected ms | verdict |
|---|---|---|---|---|---|---|---|
| A seed 1 | 0.013 | 0.037 | 0.6 | 0.03 | 0.053 | 12.5 | PASS |
| A seed 2 | 0.012 | 0.042 | 0.4 | 0.04 | 0.042 | 12.5 | PASS |
| A seed 3 | 0.006 | 0.052 | 0.5 | 0.02 | 0.064 | 6.2 | PASS |
| B seed 1 | 0.011 | 0.081 | 21.0 | 1.01 | 0.278 | 11.3 | PASS |
| B seed 2 | 0.013 | 0.088 | 21.1 | 1.02 | 0.286 | 12.5 | PASS |
| B seed 3 | 0.009 | 0.096 | 19.9 | 1.02 | 0.287 | 8.8 | PASS |
INVALID / NOT-COMPUTED: none. Every log has exactly one stale event (status edge, nav_state 23, window about 11.8 s, ended by the driver's exit to POSCTL).
Score files: score_<case>_seed<n>.{json,md}. Driver output: run_<case>_s<n>.out. Raw runs <case>_s<n>/ (rootfs and *.ulg git-ignored).

## Findings
- Hold engages 6-13 ms after the 200 ms staleness limit in all six runs (limit 1 s).
- Case B: the vehicle brakes from 1 m/s to rest at the captured point; max overshoot about 0.28-0.29 m at t_stale + 0.65 s, speed under 10 % after 0.30 s, settled within 0.07 m. Tilt peak about 20-21 deg during the braking (limit 50).
- Max horizontal excursion in B (0.28-0.29 m) is below the advisory 1 m but close to 0.3 m in magnitude; the pass check is the 3-D RMS (0.08-0.10 m), not the peak.
- Not verified: the stop instant comes from the CLI stop of the player, not from a setpoint-stream outage inside the firmware (the effect on the mode is the same: no fresh trajectory_setpoint). Stream continuity before the stop was not checked beyond the scorer finding a fresh setpoint 200 ms before the edge. Yaw reference was held (yaw drift 0.04-0.67 deg, reported).

## Reproduce
    indi_flight/bench/run_wt_control.sh -n s297_<C><N> -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_n3_s297/drive.py 4 <C>_s<N> <N> <C>      # C in A,B; N in 1,2,3
    python3 indi_flight/bench/n3_stale_hold.py $(ls -S <C>_s<N>/rootfs/fs/log/*/*.ulg | head -1) --out-json score_<C>_seed<N>.json --out-md score_<C>_seed<N>.md
