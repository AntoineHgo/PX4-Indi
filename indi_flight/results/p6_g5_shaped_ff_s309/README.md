# P6 G5.2 and G5.3M re-flown with acceleration feed-forward in the shaped setpoint (S309, D-OWNER-Q46 B)

Purpose: same jerk/acceleration-limited shaped setpoints as results/p6_g5_shaped_s302, now with the acceleration column (ax ay az) sent as
trajectory_setpoint.acceleration. INDI (nav_state 23) and PID reference (stock OFFBOARD nav_state 14), 3 seeds each. Limits unchanged:
G5.2 z os <= 0.3 m, xy os <= 0.5 m, settle <= 4 s; G5.3M waypoint <= 1.0 m, vmax <= 5.5 m/s.

How flown: `drive_shaped.py` (one driver, rows from `setpoints_g52_shaped.txt` / `setpoints_g53m_shaped.txt`); raw runs in
build/p6_g5_shaped_ff_s309/work_<task>_<mode>_s<seed>/ (untracked). Scored by `score_all.sh` -> `scores.txt` (both keys, 12 runs, regenerated after the key-2 fix).
Key 1 = g52_check.py / g53_mission_check.py; key 2 = g51_g52_key2.py / g53_mission_key2.py.

## Key-2 fix (found while scoring)
Key 2 used a plain 2 % settle band for the G5.2 z step; GATES.md (Q10 B) says max(2 % of d, 0.10 m), which key 1 already used. `step_metrics()` in
bench/g51_g52_key2.py now takes `band_min`, passed as 0.10 for the z step only (x step and G5.1 unchanged; the printed line shows the band).
Test: `test_z_settle_band_floor_q10b` in bench/tests/test_g51_g52_key2.py (z 7 cm short settled, 12 cm short not, x 7 cm short not).
Break-check: with `band_min=0.0` restored the test failed (`z settle (6.0, False)`); fix restored, all tests in the file pass.
Before the fix key 2 failed INDI s1 (z settle 5.89 s) and PID s3 (6.00 s); both now agree with key 1.

## G5.2 (os in m, settle in s; key 1 and key 2 identical to the printed digits unless shown)
| run | z os | x os | z settle k1 / k2 | x settle k1 / k2 | LOC | key 1 | key 2 |
|---|---|---|---|---|---|---|---|
| INDI s1 | 0.084 | 0.040 | 0.00 / 0.00 | 0.00 / 0.00 | no | PASS | PASS |
| INDI s2 | 0.147 | 0.000 | 0.70 / 0.70 | 2.77 / 2.77 | no | PASS | PASS |
| INDI s3 | 0.111 | 0.095 | 0.37 / 0.37 | 1.64 / 1.64 | no | PASS | PASS |
| PID s1 | 0.020 | 0.055 | 0.00 / 0.00 | 0.64 / 0.64 | no | PASS | PASS |
| PID s2 | 0.016 | 0.048 | 0.00 / 0.00 | 0.00 / 0.00 | no | PASS | PASS |
| PID s3 | 0.000 | 0.078 | 0.00 / 0.00 | 3.03 / 3.03 | no | PASS | PASS |

## G5.3M
| run | worst waypoint k1 / k2 [m] | vmax [m/s] (k1 = k2) | key 1 | key 2 |
|---|---|---|---|---|
| INDI s1 | 0.092 / 0.025 | 5.120 | PASS | PASS |
| INDI s2 | 0.021 / 0.021 | 5.154 | PASS | PASS |
| INDI s3 | 0.057 / 0.048 | 5.125 | PASS | PASS |
| PID s1 | 0.155 / 0.155 | 5.168 | PASS | PASS |
| PID s2 | 0.183 / 0.183 | 5.148 | PASS | PASS |
| PID s3 | 0.146 / 0.146 | 5.162 | PASS | PASS |
(Waypoint numbers differ between keys by definition: per-leg window vs whole window. nav_state ok on all runs.)

## Verdicts (PASS only if all 3 seeds pass under both keys)
- G5.2 INDI: PASS (3/3, both keys)
- G5.2 PID: PASS (3/3, both keys)
- G5.3M INDI: PASS (3/3, both keys)
- G5.3M PID: PASS (3/3, both keys)

Versus results/p6_g5_shaped_s302 (no feed-forward): there xy os 0.52-0.65 m failed G5.2 and vmax 5.93-6.03 m/s failed G5.3M on all six runs; with feed-forward xy os <= 0.095 m and vmax <= 5.168 m/s, all pass.
