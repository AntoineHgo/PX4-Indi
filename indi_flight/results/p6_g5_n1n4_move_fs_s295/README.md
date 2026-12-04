# P6 G5 N1 moving entry (3 m/s) and N4 failsafe exit, 3 seeds each (S295)

Binary /tmp/indi_pr_control/build/px4_sitl_indi, worktree HEAD 9d52af48d5 (not modified). Speed 4, airframe quad5in, sim v2, params as p6_g5_n1n4_hover_s295 (COM_RC_IN_MODE 1, COM_RCL_EXCEPT 7, NAV_DLL_ACT 0). 6 flights, no re-fly, all driver "OK", disarmed. Stray containers: none at start.
`drive.py` = hover drive.py + 4th argument `move|fs`; gz seed = 3rd argument. First attempt aborted at start-up (my patch read sim.mav before connect; no flight), fixed, then flown.

## Scenarios
- move (A): take-off 3 m, POSCTL hover 20 s, MANUAL_CONTROL pitch stick with P-feedback on estimated ground speed (target 3 m/s) 8 s accel + 8 s steady, then DO_SET_MODE INDI (nav_state 23) while moving, neutral sticks, 24 s in INDI, DO_SET_MODE POSCTL, 10 s, land. Entry speed in the table is truth (n1n4_edges, source truth); estimator (MAVLink) at entry 3.014 / 3.022 / 3.015 (entry_speed.txt).
- fs (B): take-off, POSCTL 20 s, INDI entry (hover), 10 s INDI hover, then the MANUAL_CONTROL stream is stopped (RC loss, MAVLink manual control; INDI/external is not in COM_RCL_EXCEPT=7 which only excepts mission/hold/offboard). Commander failsafe flag set at the edge; nav_state 23 -> 4 (AUTO_LOITER/Hold, about 5 s after the last stick, 77.26 s seed 1) -> 5 (RTL, +5 s) -> lands at home and disarms (about 90 s). No stock failsafe parameter changed beyond the pre-test params.

## Commands (name s295_{move,fs}N, N = seed)
    indi_flight/bench/run_wt_control.sh -n s295_${c}${N} -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_n1n4_move_fs_s295/drive.py 4 ${c}${N} ${N} ${c}
    python3 indi_flight/bench/n1n4_edges.py --out ${c}${N}/n1n4.json <larger .ulg>
    python3 indi_flight/bench/hole_report.py --out ${c}${N}/hole.json <larger .ulg>
Raw .ulg in ${c}${N}/rootfs/fs/log/2026-12-04/ is git-ignored (indi_flight/.gitignore results/**/rootfs/, verified with git check-ignore).

## Results (limits: thrust step 10 % entry / 20 % exit of hover, tilt 5 deg, dip 0.3 m); all N1/N4 sources truth, not_computed none
| flight | case | seed | entry speed (truth) / failsafe | N1 | N1 thr % | N1 tilt deg | N1 dip m | N4 | N4 thr % | N4 tilt deg | N4 dip m | hole_report |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| move1 | N1 moving, N4 user | 1 | 3.02 m/s | PASS | 7.85 | 0.641 | 0.0003 | PASS | 1.92 | 0.301 | 0.0333 | PASS (sim 0.009 %, ctrl 0.038 %) |
| move2 | N1 moving, N4 user | 2 | 3.03 m/s | PASS | 9.13 | 0.600 | 0.0003 | PASS | 1.20 | 0.122 | 0.0132 | PASS (sim 0.031 %, ctrl 0.066 %) |
| move3 | N1 moving, N4 user | 3 | 3.00 m/s | PASS | 8.28 | 0.637 | 0.0000 | PASS | 5.08 | 0.058 | 0.0357 | PASS (sim 0.006 %, ctrl 0.037 %) |
| fs1 | N4 failsafe (RC loss), N1 hover | 1 | RC loss, 23 -> 4 -> 5 | PASS (hover) | 0.31 | 0.007 | 0 | PASS | 4.60 | 0.034 | 0 | FAIL, artefact (below) |
| fs2 | same | 2 | RC loss, 23 -> 4 -> 5 | PASS (hover) | 0.19 | 0.020 | 0 | PASS | 4.93 | 0.006 | 0 | FAIL, artefact |
| fs3 | same | 3 | RC loss, 23 -> 4 -> 5 | PASS (hover) | 0.15 | 0.020 | 0 | PASS | 3.65 | 0.027 | 0.003 | FAIL, artefact |
n1n4_edges overall PASS for all six; N4 status silent after exit and motors single publisher (ratio 0.9987) in all. Moving entry: truth tilt max about 41.6 deg (seed 1) while INDI stops the vehicle, no LOC; speed 0.01 m/s 5 s after entry.
Moving-entry thrust step 7.9-9.1 % is close to the 10 % limit (seed 2: 9.13 %); the step is real (entry at 3 m/s with tilt), not hover-like.

## hole_report FAIL on fs1-3, investigated (not dropped)
Failing row indi_control_status, class controller: a single "hole" of 2165 / 2200 / 2561 ms. Cause: after the failsafe landing, vehicle_status.nav_state goes 5 -> 23 at the DISARM instant (arming_state 2 -> 1; seed 1 at 90.05 s; n1n4_edges skips that edge as disarm_fallback). hole_report counts this as a second INDI window (17.2 s total = 15 s real + about 2.2 s disarmed), where the module is idle and publishes no indi_control_status. Real INDI-active window: indi_control_status 62.46-77.25 s, 1478 samples, 0 gaps above 50 ms (seed 1). sim and logger classes PASS, controller holes in the real window 0 in the checked topic. So the FAIL is a hole_report window artefact after disarm (nav_state reverting to the requested external mode on a disarmed vehicle), not a controller hole. Not fixed here (scorer untouched); suggest hole_report ends the window at disarm / at the exit edge.
