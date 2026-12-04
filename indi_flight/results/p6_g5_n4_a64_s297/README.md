# A-64: hole_report counted disarmed mode-23 time as an INDI window (S297)

Fix in `bench/hole_report.py`: an INDI window is vehicle_status nav_state == 23 AND arming_state == 2 (armed). Nothing committed. Source runs: `results/p6_g5_n1n4_move_fs_s295/` (raw .ulg untracked, no per-run folders here).

## 1. Disarmed publish counts (fs1, `12_43_42.ulg`)
vehicle_status: nav 5 (RTL) -> 23 at 90.050 s, same sample arming_state 2 -> 1 (disarmed); log ends 92.215 s. Disarmed nav-23 window = 2.165 s, 5 status samples.
| topic | samples in disarmed window | in armed INDI window 62.46-77.25 s |
|---|---|---|
| indi_control_status | 0 (last sample 77.25 s) | 1478 |
| actuator_motors | 1733 (control[0] 0.0009-0.0011, idle) | 11830 |
| vehicle_torque_setpoint / vehicle_thrust_setpoint | 1733 / 1733 | 0 / 0 |
The INDI module publishes nothing while disarmed (indi_control_status 0; torque/thrust setpoints are the stock chain's, which INDI never publishes, so the 1733 actuator_motors are stock idle output, not INDI). Only the stock chain runs there, so the status silence is correct behaviour.
chain_freeze.sha256: none in bench/; the per-campaign files under results/g3_* do not list hole_report.py (grep), so it is not pinned.

## 2. Diff
`indi_windows(..., arming_state=None)`: nav_state is masked to -1 where arming_state != 2 before the window scan; `load_ulog_ex` passes vehicle_status.arming_state. `None` keeps the old behaviour (existing S289g calls unchanged). Tests: 4 cases A64a-d added to `bench/tests/test_hole_report.py` (window = armed part only; old behaviour with no arming input; disarmed mode-23 tail without samples PASS; same tail as a window FAIL; 100 ms gap in the armed window still FAIL).

## 3. Tests
`python3 -I indi_flight/bench/tests/test_hole_report.py`: ALL PASS (66 ok lines). Break-check: gate disabled (`if False and arming_state is not None`) -> A64a and A64b FAIL (2 FAILED); fix restored -> ALL PASS.

## 4. Re-score (same command as s295 README, `hole_report.py --out X <larger .ulg>`; full output `rescore.txt`)
| run | before | after | INDI window after |
|---|---|---|---|
| fs1 | FAIL (2 windows, 17.19 s, 2165 ms gap) | PASS | 1 window, 15.0 s, 0 indi_control_status holes |
| fs2 | FAIL (17.22 s, 2200 ms) | PASS | 1 window, 15.0 s, 0 holes |
| fs3 | FAIL (17.58 s, 2561 ms) | PASS | 1 window, 15.0 s, 0 holes |
| move1-3 (user exit) | PASS | PASS | 1 window, 25.0 s each, unchanged |
sim/controller/logger class values unchanged; the s295 README table rows for fs1-3 should read PASS (not edited here).

## Reproduce
    python3 -I indi_flight/bench/tests/test_hole_report.py
    R=indi_flight/results/p6_g5_n1n4_move_fs_s295; for r in fs1 fs2 fs3 move1 move2 move3; do python3 indi_flight/bench/hole_report.py --out /tmp/$r.json $(ls -S $R/$r/rootfs/fs/log/*/*.ulg | head -1); done
