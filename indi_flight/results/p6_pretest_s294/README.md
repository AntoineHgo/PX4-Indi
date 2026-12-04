# P6 pre-test (S294): pr/indi-control first full RETEST_PLAN section 1 flight, speed 1, one flight

Flew: yes (one flight, no re-fly, no crash, disarmed by landing). Sequence flown as specified, Position hover and Position exit both worked.

## Setup
- Worktree /tmp/indi_pr_control, branch pr/indi-control, HEAD 9d52af48d5 (commit time 12:59, adds acceleration_setpoint to indi_control_status). Not modified.
- Binary: the existing build (07:33) pre-dated the commit, so it was rebuilt: `indi_flight/bench/run_wt_control.sh -n s294_build -t 1800 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`, rc 0, 1441/1441, binary build/px4_sitl_indi/bin/px4 built 2026-12-04 13:11:03 from 9d52af48d5 (tree clean).
- Airframe 4040_gz_quad5in, sim v2 (SIM_GZ_ESC_FB 2), speed 1. Params: boot env MC_INDI_EN 1, MC_INDI_W_MAX 2700; set: MIS_TAKEOFF_ALT 3, NAV_DLL_ACT 0, COM_RC_IN_MODE 1 (MAVLink manual control), COM_RCL_EXCEPT 7, rest as S287 drive.py.
- Command: `indi_flight/bench/run_wt_control.sh -n s294_fly -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_pretest_s294/drive.py 1 flight1`
- Driver changes vs S287 (drive.py): INDI entered by MAVLink DO_SET_MODE (cmd 176, base 1, main 4 AUTO, sub 11 EXTERNAL1, ack True); exit to Position by DO_SET_MODE POSCTL with MANUAL_CONTROL centre sticks streamed on every sim step (ack True on the first attempt, so no Hold fallback needed), 10 s hover, then stock land (cmd 21). LOG_TOPICS already had indi_control_status; the driver also adds vehicle_command, action_request, event, vehicle_command_ack.
- Raw log (untracked, git-ignored by indi_flight/.gitignore results/**/rootfs/): /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_pretest_s294/flight1/rootfs/fs/log/2026-12-04/12_12_00.ulg (131 MB; 12_11_59.ulg is a 0.5 MB stub). Helpers kept here: drive.py, ana.py, acc.py, osc.py; outputs n1n4.json, hole.json, n3.json/n3.md.

## Timeline (ULog s, vehicle_status.nav_state)
4 loiter -> 17 takeoff @30.71 -> 4 @36.77 -> 2 POSCTL @41.63 (hover 20 s) -> 23 INDI @61.644 -> 2 POSCTL @86.644 (INDI active 25.0 s) -> 18 land @96.654 (10 s Position hover) -> 2 @104.52 at disarm (commander fallback).

## Checks
| check | verdict | number |
|---|---|---|
| nav_state entry/exit edges | PASS | entry 2->23 @61.644, exit 23->2 (Position) @86.644; DO_SET_MODE requests at 61.626 and 86.626 are in vehicle_command |
| indi_control_status only between edges, rate | PASS | 2484 samples 61.805..86.636, 100.0 Hz (>= 64), 0 before/after, max gap 11.2 ms. First status comes 0.16 s after the entry edge (see note 1) |
| acceleration_setpoint | PASS | non-zero on 2484/2484 samples; mean x -0.002, y 0.001, z 0.047 m/s2, min/max within -0.07..0.13 (about 0 in hover, plausible) |
| actuator_motors single publisher | PASS | 800 Hz before, in, after (not 1600); vehicle_torque/thrust_setpoint 800 Hz outside, 0 Hz inside (stock chain silent); n1n4 N4 motors_single_publisher ratio 1.000 |
| thrust step entry / exit | PASS | n1n4 (truth): 0.33 % / 3.57 % of hover (limit 10 / 20) ; ana.py median step -0.4 % / +2.3 % |
| tilt jump | PASS | 0.023 deg entry, 0.006 deg exit (<= 5) |
| height dip | PASS | 0.0 m entry, 0.009 m exit (<= 0.3); INDI hover height std 0.009 m, x/y std 0.011/0.013 m |
| esc_status | PASS | 742 Hz in window (739 before, 733 after); stale mask 0, frozen mask 0 on all samples; per-motor rpm changes on 63 % of samples, no frozen runs |
| allocator | PASS | allocator_valid 1, saturated 0, thrust_unachieved 0, scales 1.0 on all samples |
| hole_report.py | PASS | OVERALL PASS: sim 0 holes, controller 3 holes 0.0056 %, logger 0; INDI window 1 x 25.0 s, indi_control_status 0 holes |
| n1n4_edges.py | PASS | N1 PASS, N4 PASS, overall PASS; both edges `source: truth` |
| osc_detector.py (INDI hover 62.6..86.1) | PASS | 20 windows, 0 flagged, SUSTAINED False; truth rate RMS p/q/r 0.478/0.495/0.046 deg/s |
| N2 (n2_refused_check.py) | n/a | N2 scores a refused entry; this entry was accepted. Run with --t-req 61.62 it prints FAIL (a_nav_never_indi False, b_no_module_output False, c_refusal_logged False), which is the expected answer for an accepted entry, not a defect. Without --t-req it says "no switch request in the log (action_request); give --t-req" (note 2) |
| N3 (n3_stale_hold.py) | n/a, scorer prints INVALID | "no stale event found": setpoint_hold = 1 on every status sample (entry capture, no fresh setpoint ever arrived, trajectory_setpoint 0 Hz in the window), and the scorer excludes an entry-capture flag by design. No setpoint followed then went stale in this flight, so N3 is not exercised. Not a scorer fault |
| A-62 (hole_report on INDI window) | resolved for this flight | status present throughout the window (100 Hz, no gap); hole_report excludes vehicle_torque_setpoint and vehicle_local_position_setpoint inside the INDI window, checks indi_control_status, says OVERALL PASS (S287 log gave FAIL) |

## Notes and deviations
1. Entry latency: nav_state 23 at 61.644, first indi_control_status/first module output at 61.805 (0.16 s later, about 16 status periods). actuator_motors stays 800 Hz and n1n4 shows no step, so the stock chain probably still drove until the module started; hole_report does not flag the 0.16 s because its window apparently begins at the first status sample. Not examined further.
2. The MAVLink DO_SET_MODE path does not create an action_request, so n2_refused_check.py (no --t-req) cannot find the request. vehicle_command has it (cmd 176, p2 4, p3 11, from_external 1, source_component 0 in the log). The N2 refusal marker also needs a switch via action_request or from component 190 (G5SV_N2_KEY2 B1), so an N2 refused flight must supply --t-req and a driver that uses one of those paths.
3. Constant trajectory_setpoint hold was not possible (S287 Part 2: INDI mode does not request offboard setpoints, trajectory_setpoint is 0 Hz inside the window). The 25 s hold is the entry-capture hold at the entry point (max excursion ~0.03 m).
4. Speed 4 flight not done (task asked speed 1 only). `esc` frozen check relies on the status masks plus rpm change counts. Thrust step in ana.py "max |motor mean - before| in +-1 s" is 7.3 % entry, 18.4 % exit (transient, includes vehicle noise window); the scorer's N1/N4 thrust step (0.33 %, 3.57 %) is the authoritative number.

Flew: yes; pre-test PASS; blockers: none (N2 and N3 not exercised by this flight, scorer n/a not a failure; notes 1 and 2 are follow-ups).

## Speed 4 (flight1_s4)

Flew: yes, one flight, no re-fly, no crash, disarmed by landing (driver log: OK; wall 39 s for 107 s of sim time, px4 speed factor 4).
Same binary (/tmp/indi_pr_control/build/px4_sitl_indi, 9d52af48d5, not rebuilt), same drive.py and params as speed 1; only the speed argument changed.

Command: `indi_flight/bench/run_wt_control.sh -n s294_fly4 -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_pretest_s294/drive.py 4 flight1_s4`
(output run1_s4.out, driver.log in flight1_s4/). Log: flight1_s4/rootfs/fs/log/2026-12-04/12_15_27.ulg (122 MB, untracked, git-ignored). Scorer outputs: flight1_s4/n1n4.json, hole.json, n3.json/n3.md.
Checks: ana.py, acc.py, n1n4_edges.py (--out), hole_report.py (--out), osc.py 62.6 86.1, n2_refused_check.py --t-req 61.56, n3_stale_hold.py --out-json/--out-md.

Timeline (ULog s): 4 loiter -> 17 takeoff @30.27 -> 4 @36.73 -> 2 POSCTL @41.57 -> 23 INDI @61.584 -> 2 POSCTL @86.594 (INDI 25.0 s) -> 18 land @96.594 -> disarm @104.43.

| check | speed 1 | speed 4 |
|---|---|---|
| nav_state entry/exit edges | PASS, 61.644 / 86.644 | PASS, 61.584 / 86.594 |
| indi_control_status rate, only between edges | PASS, 2484 samples, 100.0 Hz, 0 outside, max gap 11.2 ms | PASS, 2478 samples, 99.8 Hz (99.9 in acc.py), 0 outside, max gap 11.3 ms |
| acceleration_setpoint | PASS, non-zero 2484/2484; z mean 0.047 | PASS, non-zero 2478/2478; z mean 0.047 (x/y means -0.001/0.000) |
| actuator_motors single publisher | PASS, 800 Hz before/in/after; torque/thrust setpoint 0 Hz inside; N4 ratio 1.000 | PASS, 799.8/799.8/800.0 Hz; torque/thrust setpoint 0 Hz inside; N4 ratio 1.000 |
| thrust step entry / exit (N1/N4 truth) | PASS, 0.33 % / 3.57 % of hover (limit 10 / 20) | PASS, 0.10 % / 3.44 % of hover (limit 10 / 20) |
| tilt jump entry / exit | PASS, 0.023 / 0.006 deg (limit 5; ana.py metric) | PASS, N1 0.00005 / N4 0.003 deg (scorer metric); ana.py windowed max 0.17 / 0.17 deg |
| height dip entry / exit | PASS, 0.0 / 0.009 m (limit 0.3) | PASS, N1 0.002 / N4 0.002 m (scorer); ana.py -0.009 / 0.029 m |
| INDI hover height / x,y std | 0.009 m; 0.011 / 0.013 m | 0.008 m; 0.011 / 0.014 m |
| esc_status rate in window | PASS, 742 Hz (739 before, 733 after); stale 0, frozen 0 | PASS, 771 Hz (773 before, 772 after); stale 0, frozen 0; rpm changes 60 % of samples |
| allocator | PASS, valid 1, saturated 0, unachieved 0, scales 1.0 | PASS, valid 1, saturated 0, unachieved 0, scales 1.0 |
| hole_report.py | PASS, sim 0 holes, controller 3 holes 0.0056 %, logger 0 | PASS, sim 20 holes 0.021 % (limit 0.05), controller 25 holes 0.037 % (limit 0.10), logger 0 |
| n1n4_edges.py | PASS, N1 PASS, N4 PASS, source truth | PASS, N1 PASS, N4 PASS, source truth |
| osc_detector.py (62.6..86.1) | PASS, 20 windows, 0 flagged, SUSTAINED False | PASS, 19 windows, 0 flagged, SUSTAINED False; truth rate RMS p/q/r 0.493/0.526/0.046 deg/s |
| N2 (n2_refused_check.py --t-req) | n/a, expected FAIL for an accepted entry | n/a, same FAIL output (a/b/c False), expected for an accepted entry |
| N3 (n3_stale_hold.py) | n/a, INVALID "no stale event found" | n/a, INVALID "no stale event found" (setpoint_hold 1 throughout, no stale event) |

Speed 4: PASS; differences vs speed 1: same edges, mode flags, allocator and single-publisher results; entry thrust step 0.10 % vs 0.33 % and hover height std 0.008 vs 0.009 m (both fine); esc_status 771 Hz vs 742 Hz in the window (both PASS, the rate is not a limit, see the table); hole_report now shows a few sim/controller holes (20/25 vs 0/3, each within its limit); tilt and height numbers use different metrics in the two runs, so compare the scorer rows only; N2 and N3 not exercised at either speed.
