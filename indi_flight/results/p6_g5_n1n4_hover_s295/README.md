# P6 G5 N1/N4 hover rows, 3 seeds (S295)

Flights: 3, no re-fly, all driver "OK", disarmed by landing. Binary /tmp/indi_pr_control/build/px4_sitl_indi, worktree HEAD 9d52af48d5 (not modified). Speed 4, airframe quad5in, sim v2.
Sequence (as p6_pretest_s294): take-off 3 m, POSCTL hover, INDI entry by DO_SET_MODE (nav_state 23), 25 s INDI hover, exit to POSCTL, land.

## Seed
`drive.py` here is a copy of p6_pretest_s294/drive.py with one change: third argument = seed, passed as `a.seed` (was fixed 1). run_scenario.Sim passes it to `gz sim --seed` (Gazebo sensor-noise/RNG seed). SIM_GZ_SEED (eRPM dropout / extra IMU noise streams) stays 0, px4 baro srand stays 1234. So the seeds vary Gazebo noise only. Stray containers: none running at start.

## Commands (seed N in 1,2,3)
    indi_flight/bench/run_wt_control.sh -n s295_n1n4_N -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_n1n4_hover_s295/drive.py 4 seedN N
    python3 indi_flight/bench/n1n4_edges.py --out seedN/n1n4.json <larger .ulg>
    python3 indi_flight/bench/hole_report.py --out seedN/hole.json <larger .ulg>
Raw logs: seedN/rootfs/fs/log/2026-12-04/*.ulg (git-ignored via results/**/rootfs/; verified with git check-ignore). The ~1.6 MB file in each is the startup stub; the ~123 MB file is the flight and was scored.

## Results (limits: thrust step 10 % entry / 20 % exit of hover, tilt 5 deg, dip 0.3 m)
| seed | N1 | N1 thrust % | N1 tilt deg | N1 dip m | N4 | N4 thrust % | N4 tilt deg | N4 dip m | source | not_computed | hole_report |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 0.08 | 0.021 | 0.0075 | PASS | 2.95 | 0.058 | 0.0002 | truth/truth | none | PASS (sim 0.027 %, ctrl 0.034 %, logger 0) |
| 2 | PASS | 0.15 | 0.006 | 0.0000 | PASS | 3.37 | 0.007 | 0.0073 | truth/truth | none | FAIL (see below) |
| 3 | PASS | 0.14 | 0.018 | 0.0035 | PASS | 2.93 | 0.100 | 0.0089 | truth/truth | none | PASS |
n1n4_edges overall PASS for all three; N1 loc false; N4 status silent after exit, actuator_motors single publisher (seed 1 ratio 1.000). Entry at ULog t about 61.8 s (seed 1), exit 86.8 s.

## hole_report seed 2 FAIL, investigated
Failing row: vehicle_local_position_setpoint (controller class, 88.9 Hz): 0 gaps, 0 missing, max hole 0 ms, but `count-disagree` (count-based missing -2 vs gap-based 0, tolerance 1), i.e. 2 more samples than span/median predicts (timestamp jitter at 88.9 Hz). Same signature as freeze9_s183 rows (count-disagree -1, flagged there as a reporter artefact). Real controller holes on seed 2: 14, 0.0206 % (limit 0.10 %), max 8.75 ms (excess 7.5 of 10 allowed); sim 9 holes 0.0044 %; logger 0. So no data hole exists; the FAIL is the reporter's count cross-check on one stock topic and is reported as FAIL as scored, not waived. Not examined further whether the reporter should tolerate negative cm.
