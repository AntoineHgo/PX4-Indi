# G2.STEP_RP shaped step R5: re-fly of the P9.1 cells on the 3d97667b freeze

Purpose: the 8 P9.1 shaped roll/pitch flights (SCORES.md in results/p91_step_rp_shaped/) re-flown on the newest INDI freeze, for report numbers.

- Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (checked before every flight; both ends match).
- Flight count: 8, not 9. P9.1 SCORES.md lists 8 cells, so those 8 were flown.
- Driver: results/p91_step_rp_shaped/step_drive.py (unedited), `--jerk J 4 ../p98_r5_step_rp/<name> <seed> <axis>`, with `PX4_INDI_BUILD` pointing at the 3d97667b build tree. Shipped 4040 defaults, no TUNE.
- Flight wrapper: results/p98_refly/run_wt_f5.sh (the R2-R4 runner, mounts /tmp/indi_pr_control_f5 and runs the px4-indi-sim image). Timeout 420 s plus 90 s kill guard per flight. Stray containers checked before starting (none) and after each flight.
- Batch wrapper, outside the repo: /tmp/p98_r5/fly_step.sh (one flight) and /tmp/p98_r5/loop.sh (sequence). Pre-test: roll j4 s1, then the other 7 in order roll j4 s2, roll j4 s3, pitch j4 s1-s3, roll j8 s1, pitch j8 s1. One flight at a time.
- Scoring (host, /usr/bin/python3, scorers unedited):
  - key 1: `/usr/bin/python3 indi_flight/bench/g2_step_rp_accel.py build/p98_r5_step_rp/<run>`
  - key 2: `/usr/bin/python3 indi_flight/bench/g2_step_rp_accel_key2.py --shaped build/p98_r5_step_rp/<run>/flight.ulg`
  - Output: k1_<run>.txt and k2_<run>.txt in this folder.
- Raw output: build/p98_r5_step_rp/<run>/ (flight.ulg, steps.json, driver.log, px4.log) and build/p98_r5_step_rp/run_<run>.out. Not tracked. Flight status: status.txt in this folder (`run rc ulg UTC`, last line DONE).

## Validity

All 8 flights valid: rc 0, nav_state 23 throughout (driver log shows main=4 sub=11), steps.json `edges_logged_as_applied` true, jerk as scheduled (4.0 or 8.0), a_sp 2.6277 m/s^2. Pre-test roll j4 s1 was scored and checked before the rest were flown.

Nothing invalid. Results: 0 of 8 PASS on either key (overshoot fails on all 8, settle fails on all 8). See SCORES.md.

## Unverified / notes

- The step driver does not write run.json, so the binary sha is recorded here and in SCORES.md, not stamped per run.
- Seed-level overshoot does not repeat from P9.1 (e.g. roll j4 s2 14.1 % here vs 24.3 % in P9.1). Single-run cells only; no repeat flights were made.
- Tilt and jerk-8 cells are reported only, as in P9.1.
