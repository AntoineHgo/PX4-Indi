# N4 hole check FAIL, n1n4_fs1 (R3F R6, binary 688d81b6)

Log: build/r3f_688d/r6/work/n1n4_fs1/rootfs/fs/log/2026-12-17/06_33_17.ulg (build/r3f_688d/r6/n1n4_fs1.ulg is the copy). Tool: indi_flight/bench/hole_report.py, output build/r3f_688d/score/r6/n1n4_fs1.hole.txt. Re-run read-only with the tool's own loader.

## 1. Window, rule, origin of 285 ms
- Window: vehicle_status.nav_state == 23 and armed: one window, 62.30625 .. 77.32625 s (15.0 s).
- Rule: indi_control_status must be gap-free INSIDE the window. Gaps between samples are judged against GAP_FACTOR x the median period; the window edges are also judged (silence from window start to the first sample, and from the last sample to window end). Start-up allowance INDI_START_US = 250 ms at the window start only, none at the end.
- Origin: the first indi_control_status sample is at 62.59125 s, i.e. 285 ms after window start (62.30625 s). The 285 ms hole is this start-edge silence (mode entry to first logged status sample), 35 ms above the 250 ms allowance. It is counted as 27 missing samples (285 ms / 10 ms), 1.80 % of 1500, vs the 0.10 % limit.
- Inside the window the topic is continuous: 1473 samples, largest inter-sample gap 12.5 ms (63.871 -> 63.884 s). The end edge is 10 ms. This matches the spot check (12.5 ms max): the spot check looked only at sample-to-sample gaps, which never include the entry edge.

## 2. Dropouts and gate topics
- ulog dropout records: none in this log (list empty).
- Gate/controller topics in the same report are clean over the whole log: vehicle_angular_velocity max hole 3.75 ms, actuator_motors 3.75 ms, vehicle_torque_setpoint 2.5 ms, sensor_gyro 2.5 ms; logger class 0 holes. So no gate topic loses 62.3-62.6 s.

## 3. Classification and recommendation
- Not a logging dropout and not a topic stall mid-flight: a mode-entry latency of the status topic (nav_state 23 reached at 62.306 s, first indi_control_status sample 285 ms later). Same family as A-84 ("window-edge gap, INDI window bound vs first status sample"); here the edge gap exceeds the 250 ms start allowance (previous observations: 41 ms and 171 ms in S287/S289, A-84 up to 704 ms).
- Not verified: why the first status sample is late (module-side publish on first update vs logger subscription start); the logged topics cannot tell. Whether the controller was already active in those 285 ms is not shown by indi_control_status, but vehicle_angular_velocity, actuator_motors and vehicle_torque_setpoint are continuous, and the N1 entry (thrust 0.07 %, tilt 0.00 deg, dip 0.000 m) and N4 exit verdicts for fs1 PASS.
- Recommendation: do not re-fly. Count fs1 as 9/9 on N4 content, report the hole check as a FAIL by 35 ms at the window-start edge (artefact, A-84 family), and list it with A-84 (reopen trigger: hole read by a G5 scorer is met only formally, since the N4 hole row is this check). Closing test, if wanted: print the first indi_control_status sample after nav_state 23 across the 9 R6 cells to see the entry-latency distribution.
