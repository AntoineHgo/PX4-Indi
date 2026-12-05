# P6 G5.5 (S311): o1-o7 and offb_vel_step as trajectory_setpoint in INDI mode

Row: MODE_GATE_AMENDMENTS line 67. Limits unchanged: o-rows horizontal RMS <= H_lim = max(0.5, 0.125 v_rms) m (Q25 B), vertical <= 0.3 m, no LOC;
offb_vel_step per offb_vel_check.py (last-3 s vx RMS <= 0.2, final |vx| <= 0.1, max |dz| <= 0.3, no LOC). PID = stock OFFBOARD, reference only.
Binary /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control, e544a526e2), quad5in, real-time sim, Docker via bench/run_wt_control.sh, one flight at a time.

## Flown (`drive.py`)
Stock take-off 5 m, POSCTL hover, mode entry (INDI: DO_SET_MODE nav 23; PID: MC_INDI_EN 0, stock OFFBOARD nav 14), 2 s position pre-stream, 3 s settle, then the
bench/scenarios.py segments with the v1 runner's own setpoint functions (traj_pva / send_vel) over MAVLink SET_POSITION_TARGET_LOCAL_NED (33 Hz).
    indi_flight/bench/run_wt_control.sh -n NAME -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_5_s311/drive.py SCENARIO OUTNAME SEED indi|pid
Scored: `python3 score_g55.py RUN_DIR --nav 23` (INDI) / `--nav 14` (PID).

## Pre-test (seed 1), all 4 flights ended OK, all 4 VALID
Validity checks (all passed): nav_state equals expected at every vehicle_status sample of [entry+0.3 s, end] (53 / 30 / 53 / 29 samples, 0 off); indi_control_status present
(2881 / 1747 samples, ~100 Hz) for INDI; trajectory_setpoint 33.3-33.5 Hz; ground truth sim_ground_truth 800 Hz, *_groundtruth ~690 Hz; run.json exit_status ok. v_rms o1 = 3.71 m/s -> H_lim 0.5 m.

| run | key 1 | key 2 | limits | verdict |
|---|---|---|---|---|
| indi_o1_lemniscate_s1 | H 0.2404, V 0.0386 | H 0.2404, V 0.0386 (max H 0.584, max V 0.080), LOC none | H 0.5, V 0.3 | PASS / PASS |
| indi_offb_vel_step_s1 | rms3 0.034, end 0.014, dz 0.211, no LOC | rms 0.0339, end 0.0128, dz 0.2099, LOC none | 0.2 / 0.1 / 0.3 | PASS / PASS |
| pid_o1_lemniscate_s1 (ref) | H 0.7941, V 0.0438 | H 0.7948, V 0.0441 (max H 1.343), LOC none | H 0.5, V 0.3 | FAIL / FAIL (reference only) |
| pid_offb_vel_step_s1 (ref) | rms3 0.143, end 0.084, dz 0.067, no LOC | rms 0.1427, end 0.0762, dz 0.0637, LOC none | 0.2 / 0.1 / 0.3 | PASS / PASS |

Both keys ran on all four runs, agree on PASS/FAIL, and agree numerically to 3 digits. INDI vel-step rise time to 90%: 0.83 s (PID 2.05 s).
Conclusion: the pre-test is valid; the full batch was started. Note the INDI key 1 o1 text lines are empty because g55_check logic is computed inside score_g55.py (numbers are in the JSON line).

## Full batch
`batch_g55.sh`: o1..o7 + offb_vel_step, seeds 1-3, INDI and PID (48 runs, 4 pre-test runs count as seed 1; 44 to fly), serial, 420 s wall timeout per flight,
skips runs with run.json, then scores everything into `scores.jsonl` (one JSON line per run) and `SCORES.md`. Started 2026-12-05 00:20 CET, log `batch.log`.
Expected ~2-2.5 min per flight -> about 1 h 45 min to 2 h, end about 02:10-02:30 CET.
Resume (after a crash/kill; stop stray containers first: `docker ps -q --filter name=px4-indi- | xargs -r docker stop`):
    cd indi_flight/results/p6_g5_5_s311 && setsid nohup ./batch_g55.sh > batch.log 2>&1 &
INVALID / missing runs are investigated, not dropped (scores.jsonl keeps a line for each).

## Result (batch ended 01:49 CET, S315)
48/48 scored, 0 INVALID, both keys agree on every run (`SCORES.md`, `scores.jsonl`).
INDI 18 PASS / 6 FAIL: o1, o2, o3, o4, o7 and offb_vel_step PASS 3/3 (H 0.18-0.26 m, V <= 0.16 m);
o5 zsine_com_shift and o6 zsine_mass FAIL 3/3 on V RMS 0.585-0.642 m (limit 0.3 m), H <= 0.065 m.
PID reference: o5, o6, offb_vel_step PASS (V 0.03-0.07 m); o1-o4, o7 FAIL on H 0.78-1.13 m (as in the pre-test).
The o5/o6 failure is INDI-only (PID passes the same scenario and seeds): P6.G5.5 FAILED; cause search per the one-session bound.
