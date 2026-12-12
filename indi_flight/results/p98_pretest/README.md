# P9.8 pre-test: G3 re-fly on freeze ba446c3a, draws 0, 58, 13 (pre-test, not gate evidence)

Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (matches the required 3d97667b).
Samples: build/g3p6/b150_samples (master seed 20261207, not regenerated). Raw logs: build/g3p6/p98_pre/ (untracked).

Flight (serial, per draw I in 0 58 13, each under timeout 900 and nice -n 10):
`/tmp/run_wt_f5.sh -n p98pre_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control_f5/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index I --out-dir build/g3p6/p98_pre --speed 1`
Set-up note: bench/run_wt_control.sh mounts only /tmp/indi_pr_control, so the first attempt failed in 1 s (FileNotFoundError parameters.xml under /tmp/indi_pr_control_f5). /tmp/run_wt_f5.sh is a copy with the volume swapped to /tmp/indi_pr_control_f5 (bench untouched). The campaign must use the same mount fix.
Score (key 1 only): `PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 indi_flight/bench/g3_checks_early_exit.py LOG --run-json RJ [--wind] [--sag] --skip-nav-change --json checks/run_NNN_lhs.key1.json` (flags from run.json disturbance/thrust_sag as in g3p6_final_score.sh).

| draw | planned events (dry-run) | applied (run.json) | flight | nav 23 | key 1 (items 1/2/3/4/5) | old B150 key 1 |
|---|---|---|---|---|---|---|
| 0 | gust_x wind 3.1/10.2 m/s, thrust sag 0.984 ramp 10 s | all as planned, not_applied empty | full, 140 s, landed | one entry 42.5 s, exit 123.9 s (to 2, then land) | PASS: tilt 43.5 deg, all items PASS (G4 chatter flag true, accepted artefact) | PASS, identical numbers |
| 58 | erpm_loss motor 2 +4.89 s for 2 s, motor_fault motor 2 x0.865, gust_x wind 0.36/6.3 | all applied (erpm loss on 62.39-64.37 s) | early exit, 63.5 s: firmware left INDI on rpm telemetry fault; re-entered INDI | entry 40.7 s, exit 23->5 at 49.3 s, re-entry 5->23 at 51.1 s, 23->18 56.1 s, 18->23 63.9 s (ulog time) | item 1 PASS (tilt 11.7 deg, drop 0.002 m, excursion 0.45 m), items 2-5 NOT REACHED | FAIL item 1 (tilt 85.7 deg, exit 64.1 s) |
| 13 | erpm_frozen motor 3 +1.03 s for 1 s, thrust sag 0.907, gust_x wind 1.8/3.7 | all applied (tel_frozen motor 3; sag; wind; no weak_motor in this draw) | full, 139 s, landed | one entry 41.6 s, exit 122.6 s, no mid-flight exit | PASS: tilt 42.7 deg, all items PASS | PASS (tilt 42.8 deg) |

Topic rates (log): sim_ground_truth 799/799/799 Hz, indi_control_status 100/88/100 Hz (draw 58 shorter log, with a gap around the exit), vehicle_status 2.1-2.3 Hz (on change/low rate, nav_state transitions all visible) for draws 0/58/13. All three topics present in all logs.
Scorer: key-1 scorer ran on all three outputs (rc 0), jsons in indi_flight/results/p98_pretest/checks/.
Notes: draw 13 is a frozen-rpm-telemetry draw, not a weak-motor draw (draw 58 has the weak motor x0.865). Draws 0 and 13 show no sustained oscillation flags (p/q/r sustained false).
Set-up faults: only the mount issue above (fixed by the copied wrapper).

Verdict: campaign can start (use a run wrapper that mounts /tmp/indi_pr_control_f5).
