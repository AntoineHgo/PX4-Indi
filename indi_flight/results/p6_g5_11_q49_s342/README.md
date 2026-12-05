# P6.G5.11 xy pre-test with the small-reset driver (S342, D-OWNER-Q49 answer A)
Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 356c9d3af351... (checked). Seed 1, speed 4, one flight at a time, Docker via bench/run_wt_control.sh, 600 s wall timeout each.
Raw output: build/p6_g5_11_q49_s342/{indi1,pidhold1} (git-ignored).

## Driver change
Copies of p6_g5_11_s308/drive.py (INDI) and drive_pid_hold.py (stock Hold, nav 4) in this folder (originals untouched; nothing under bench/ edited).
Only change: 43003 param3 is read from env G511_RESET_ACC (default 0.5 = old behaviour); this pre-test used G511_RESET_ACC=0.05. Reset size, timing (+3 s yaw, +12 s xy), failsafe params unchanged.
(The old driver already sent 0.5 in the param3 slot of command_int_send; the 0.05 value reaching PX4 was not checked in px4.log.)

## Commands
    indi_flight/bench/run_wt_control.sh -n q49_indi1 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e G511_RESET_ACC=0.05 -- python3 indi_flight/results/p6_g5_11_q49_s342/drive.py 4 ../../../build/p6_g5_11_q49_s342/indi1 1
    same with -n q49_pidhold1 ... drive_pid_hold.py 4 ../../../build/p6_g5_11_q49_s342/pidhold1 1
Scoring: bench/g511_check.py RUN (key 1), g511_fix_s161/key2_g511.py RUN (key 2); outputs *.key1.txt, *.key2.txt; overturn_check.py -> overturn_check.txt.
Both flights OK (disarmed), nav 23 (INDI) / 4 (Hold) constant over the window.
Note: a parallel G2 accel xy batch (s342_run.sh) was running; my flights started after it ended (no overlap).

## Per cell (xy reset, 1 m)
| cell | nav | xy_reset_counter increments | tilt jump (deg) | horizontal excursion (m) | osc | key 1 | key 2 |
|---|---|---|---|---|---|---|---|
| indi1 | 23 | 1 (at 71.2425 s) | 1.14 (excess 0.45) | 0.771 | no | FAIL | FAIL (1.140 deg, 0.771 m) |
| pidhold1 | 4 | 1 (at 71.181 s) | 9.80 (excess 9.52) | 0.530 | no | FAIL | FAIL (9.795 deg, 0.531 m) |
Limit: horizontal excursion <= 0.5 m, no osc (key 1); key 2 adds raw tilt jump <= 1 deg. Yaw reset in the same flights: PASS both (indi 0.68 deg / 0.08 m, hold 0.25 deg / 0.035 m).
Validity: each counter increments exactly once (a single event), valid=True in both.
Old driver for reference (s308): INDI 1.05 m / 6.35 deg, Hold 0.15-0.23 m / 7.2-7.3 deg.

## Overturn test (estimate returns without a counted reset?)
Estimate steps > 0.15 m: only the reset itself (about 1 m, counted once) in both flights; no other counter increment.
But the estimate-minus-truth offset collapses without a counted reset (overturn_check.txt):
- Hold: offset after reset (0.6, 0.8) m; at +2 s est (-0.03, 0.17) vs truth (-0.40, -0.38); at +5 s est (-0.09, -0.02) vs truth (-0.16, -0.15); offset about (0.06, 0.13) m, i.e. the estimate is pulled back to GNSS within a few seconds.
- INDI: offset (0.6, 0.8) at +0.5 s; est (0.50, 0.67) vs truth (0.16, 0.11) at +2 s; at +5 s est (0.58, 0.78) vs truth (0.51, 0.63) (offset (0.07, 0.15)); at +11 s offset (0.02, 0.03). Truth ends at the reset offset (0.57, 0.77): INDI hold re-anchors to the estimate, then the estimate converges to truth.
Answer: YES, in both stacks the estimate returns toward truth (smooth, no counted reset) within about 2-5 s; param3 = 0.05 did not make the reset persistent. D-OWNER-Q49 overturn condition met -> fall back to B (row FAILED as written, test defect, both stacks reported). This is a decision for the owner/orchestrator; nothing recorded in DECISIONS.md here.

## Unverified
- That param3 0.05 was received by the EKF (px4.log / ulg not checked for the accuracy value); the pull-back is inferred from estimate-minus-truth in vehicle_local_position vs groundtruth, not from an EKF innovation/fusion log.
- Single seed per stack.

## param3 read-back (S342)
Checked: the value PX4 received for the 43003 xy reset, from the flight log (pyulog, `vehicle_command` and `vehicle_command_ack` topics; script kept outside the repo).

| flight | 43003 in vehicle_command | param3 (accuracy, m) | t (s) | vehicle_command_ack |
|---|---|---|---|---|
| indi1 | yes, 1 message | 0.05 | 71.24125 | result 0 (accepted) |
| pidhold1 | yes, 1 message | 0.05 | 71.1775 | result 0 (accepted) |

Source: `build/p6_g5_11_q49_s342/{indi1,pidhold1}/flight.ulg` (same file as the PX4 log copy under `rootfs/fs/log/2026-12-05/`). The reset itself is the only 43003 command in each flight; param1 = 0, param5/param6 = the target lat/lon.
Not used as evidence: `sends.csv` (logs only `param` and `rc_override` rows, no commands), `driver.log` and `px4.log` (no reset line, no accuracy), and `run.json` (its `driver` field still names `p6_g5_11_s308/drive*.py`, so it does not prove which driver copy ran; the env value 0.05 is confirmed by the ULG itself, not by the driver file).
