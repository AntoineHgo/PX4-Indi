# P6.G5.9K kill in flight / P6.G5.9R re-arm after the INDI kill fix (S303)
Re-fly of p6_g5_9_s301 (same rows, same method, drive.py and score.py reused unchanged from `../p6_g5_9_s301/`). Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, rebuilt in Docker (`ninja -C build/px4_sitl_indi` in px4-indi-sim via bench/run_wt_control.sh) from worktree pr/indi-control at e544a526e2 (kill fix `stopAndReset`), sha256 b4c90f94f5b9... (full b4c90f94f5b991f3054b0887056cfaa0524a2ecc59af89490eb5fb6624403ceb), mtime 2026-12-04 19:06:44 (commit 18:55:52). Speed 4, quad5in, seeds 1,2,3 (no separate `pre` run: s1 was the pre-flight and reached nav_state 23).
## Flown
Same as s301: stock take-off 3 m, POSCTL 15 s, INDI (nav 23), hold 10 s, RC kill switch ch7, wait disarm, unkill, POSCTL on the ground, re-arm, stock take-off, POSCTL 15 s, INDI re-entry, hold 10 s, POSCTL, land.
## Results
| run | (a) outputs 0 after kill rise (ms) | (b) module motors after kill | (c) status after kill | nav 23 left / disarm (ms) | (d) N1 re-entry thrust % / tilt deg / dip m | G5.9c first s |
|---|---|---|---|---|---|---|
| s1 | 0.00 PASS | 1 sample at 0.0 ms, all 4 NaN; then silent | 1 sample at 0.0 ms: mode_active 0, outputs_published 0, thrust/torque_increment 0, motor_command 0, allocator_valid 0, acceleration_setpoint NaN, setpoint_hold 1 | 520 / 4890 | 0.11 / 0.013 / 0.0016 PASS | 0.01 % |
| s2 | 0.00 PASS | same | same | 460 / 4650 | 0.16 / 0.026 / 0.0013 PASS | 0.01 % |
| s3 | 0.00 PASS | same | same | 170 / 5010 | 0.71 / 0.025 / 0.0000 PASS | 0.01 % |
First entry (before the kill) also passes N1 in all 3 (0.17-0.65 %, <= 0.037 deg). Files: `sN/g59.json`, `n1n4.json`, `check_k.json`, `run.json`, `driver.log`, `run_sN.out`; `check_k.py` is the new extra check (reads flight.ulg, no new metric beyond counting).
## Verdicts
- G5.9K motors 0: PASS 3/3 (actuator_outputs all 0 at the first publication carrying the kill flag).
- G5.9K module output zero after kill: PASS 3/3 in the sense that the module publishes nothing but the single stop sample and the status shows mode_active 0 from the kill (s301: module ran 1.05-1.12 s after kill, FAIL; now fixed). Caveat on the wording "no NaN": the stop sample IS NaN on all 4 controls by design (McIndiControl::stopAndReset, "NAN gives the disarmed output"); there is exactly 1 such sample per run, at the kill instant, none after disarm. No finite non-zero module sample was found right after kill.
- G5.9R: N1 on re-entry PASS 3/3; first-second 0.01 %; loop states reset at kill: PASS 3/3 from the stop status sample (mode_active 0, increments 0, motor_command 0, allocator_valid 0, acceleration_setpoint NaN, setpoint_hold 1), which equals the reset state `enter()` gives. First status at re-entry shows small increments (<= 1e-4 torque) and NaN acceleration_setpoint in the first sample, as in the cycle's fresh state.
## Unverified / caveats
- actuator_motors after the NaN sample (from 170-520 ms, until disarm) is non-zero (0.14 then 0.41 normalised): it comes from the stock path after the commander failsafe (RTL, nav 5), not from mc_indi_control. The topic carries no publisher id; attribution rests on the module status being mode_active 0 (no second status sample until re-entry) and on `outputs_published` 0. Not independently proven in the log.
- Loop-state reset is read from the single status sample only, the internal states (not logged beyond increments, setpoint, motor command) cannot be inspected; the unit test ResetClearsTheCommandAndTheAccelerationSetpoint covers the cycle.
- g59b/g59d NOT-COMPUTED as in s301 (v1 topics absent); N4 of the kill exit not scored; seed = Gazebo noise seed only. Re-arm in INDI mode after kill still needs POSCTL selected on the ground (driver does it; s301 finding not re-tested).
## Reproduce
    indi_flight/bench/run_wt_control.sh -n g59k_sN -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_9_s301/drive.py 4 ../p6_g5_9k_s303/sN N   (N = 1,2,3)
    python3 indi_flight/results/p6_g5_9_s301/score.py indi_flight/results/p6_g5_9k_s303/sN ; python3 indi_flight/results/p6_g5_9k_s303/check_k.py indi_flight/results/p6_g5_9k_s303/sN
Raw logs (flight.ulg, px4.log, gz.log) are git-ignored.
