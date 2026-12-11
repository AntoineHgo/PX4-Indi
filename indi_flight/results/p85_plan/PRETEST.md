# P8.5.a pre-test (2026-12-11)

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 sha256 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 (freeze, checked before the flights and by
the RUNS.txt header guard). No containers before each flight. Raw logs build/p85/ (untracked); scorer outputs in `pretest/`.

## Driver changes (D-P85-NOREUSE: PID_PARAMS in the gate drivers)
- results/p6_k_resp_s336/drive_shaped.py (G5.2, G5.3M), results/p6_g5_5_s311/drive.py (G5.5), results/p6_g4_pretest_s319/drive.py (G4): block
  `if not INDI: pid_cfg.apply(sim, note)` after the BASE_PARAMS loop, copied from p84b_campaign/drive.py. INDI path: no command changed (the block is skipped).
  G4 drive.py hard-codes MODE = "indi" (no PID G4 row), the block is dead code there; G5.5 PID rows stay on the p84b driver (RUNS.txt).
- results/p6_g5_3h_s299/ was deleted from the tree (60eda95871); its drive.py was restored from git to p85_plan/drive_g53h.py with an optional 4th arg
  indi|pid (default indi = P6 behaviour; pid = stock OFFBOARD hold with the drive_shaped.py PID entry sequence, MC_INDI_EN 0, pid_cfg.apply). validity.py restored
  to p85_plan/validity_g53h.py (scorer extras). The PID G5.3H flow is NOT flown yet (no G5.3H pre-test flight; the loop's first PID G5.3H run is its test).
- None of the edited files is pinned: p6_refly2/chain_freeze.sha256 pins only p6_g2_accel_z_s318/drive.py, the two step drivers, run_scenario.py, run_wt_control.sh,
  g7_defaults_diff.py (bench/chain_freeze.sha256 does not exist). No copy was needed.

## RUNS.txt changes
- 126 run lines (was 105 + 9 blocked): BLOCKED markers removed; G2 xy INDI x/y s1-3 Tp 20 amp 1.0 (drive_bp.py, set F), PID rate roll/pitch 800 s1-3, PID accel x/y/z s1-3
  Tp 20 (p83c_pid/drive_accel_pid.py, tuned PID_PARAMS) added (cells PLAN_P85 marked reused, now flown on the freeze / tuned file).
- f() calls p85_plan/stamp_runjson.py after every run: run.json["p85"] = binary path, binary sha256, stack, PID params file + sha256, runner rc (merged into the
  driver's run.json, created if the driver wrote none).
- G5.5 o1 + offb_vel_step: not added to RUNS.txt, score_g55.py runs on build/p84b logs (below).

## Flights
| run | what | check |
|---|---|---|
| indi_g2rate_roll_800hz_s1 | INDI G2.RATE roll 800 Hz s1 (150 s timeout, 43 s wall) | run.json p85 sha 7dd93a74..., stack indi. g7_defaults_diff --allow MC_INDI_EN: only MC_INDI_EN differs, "flown check ok". esc_status/actuator 800 Hz scored. Key 1 g2_rate_cell.py: PASS PM 45.51 deg, GM 10.86 dB, DM 23.80 ms, 18/18 bins, coherence min 0.991. Key 2 g2_rate_key2_cli.py: PM 45.51 (agrees), GM 10.86. |
| pid_g52_s1 | tuned PID G5.2 (stock OFFBOARD, nav 14) | driver.log shows the 23 PID params set and read back (att P 12, XY 0.8/3.0, Z 0.8/6, rate P .025 D .0009, MPC limits pinned); run.json p85 stack pid, quad5in_pid_tuned.params sha 977e8fea.... steps.json mode pid_offboard nav 14. Key 1 g52_check.py: FAIL (x settle 6.00 s vs band 0.06 m, z d 2.00 os 0.000, loc False); key 2 g51_g52_key2.py: FAIL, x overshoot 0.077 m, x settle 5.999 s (limit 4), nav only 14, LOC none. Both keys give numbers and agree; the FAIL is a result (see PLAN_P85 flag 4, band rule undecided), not a harness fault. |
| indi_g4_cruise_typical_s1 | INDI G4 cruise typical s1 (lemniscate, 128 s wall) | run.json p85 sha ok; px4.log SIM_GZ_IMU_NSC 4, VIB_ACC 10 (typical); checks.py: t_entry 48.07, indi_control_status 99.5 Hz, sensor_accel / esc_status / actuator_motors 800 Hz, 1 non-23 nav sample after entry. Window [51.37, 83.97]. Key 1 g4_metrics.py: R20 0.337 rad/s (0.032 %), R4 1.87 rad/s (0.177 %), C20 7.94e-4, C4 1.44e-3, clip 0. Key 2 g4_metrics_key2.py: identical values. Chatter key 1 (g4_chatter_skip_key1.py --indi-window 48.07,92.71 --entry-skip-s 3.0): CHATTER 33.3 Hz, x2739, 6.93e-04; key 2: 33.25 Hz, 6.96e-04 (same 33 Hz setpoint-stream line the owner accepted as harness artefact, 2026-12-06). |

Scoring of the G4 cell needs scipy: run through indi_project/docker/run.sh (host has none).

## score_g55.py on build/p84b (freeze binary, lem6 = o1_lemniscate, vstep = offb_vel_step), seed 1
| run | nav | result |
|---|---|---|
| lem6_indi_s1 | 23 | runs, k2 horizontal RMS 0.2232 m (<= 0.5), vertical 0.0242 m, LOC none, invalid [] |
| lem6_pid_s1 | 14 | runs, k2 horizontal RMS 0.5027 m vs 0.5 FAIL (flag 5: expected), vertical 0.0388 m |
| vstep_indi_s1 | 23 | k1 RESULT PASS, k2 rms 0.0099 m/s, end 0.0029, dz 0.088 |
| vstep_pid_s1 | 14 | k1 RESULT PASS, k2 rms 0.1425 m/s, end 0.0648, dz 0.036 |
Rates reported: trajectory_setpoint 33.4 Hz, groundtruth 690/800 Hz. Raw outputs pretest/sc_*.txt. o1 and vel-step s1-3 both stacks can be rescored; only s1 was run here.

## Not verified
- PID G5.3H (drive_g53h.py pid mode), PID G5.3M and drive_shaped INDI flows were not flown in the pre-test; the G5.5 driver PID block and G4 block are untested (G5.5 PID uses p84b).
- INDI G2.ACCEL xy/z, step, shaped and G5.3H drivers not flown here; they are the P6 drivers unchanged in INDI mode.
- score_g55 rescore of seeds 2-3 and the vstep/lem6 PID s2-3 not run.
