# N3 stale-setpoint hold: 06_38_02.ulg

Verdict: **PASS**  (marker: status)


| event | t_stale s | marker-expected ms | speed m/s | max horiz m (<=1) | settled RMS m (<=0.3) | yaw deg (<=5) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 82.707 | 2.5 | 0.02 | 0.030 | 0.047 | 0.03 | 0.4 (50.0) | 0.00 | PASS |

Event 0: window 9.86 s (end: nav_state 23->2), nav_state 23, last setpoint 82.505 s, engaged delay 0.002 s (<= 1), reference NED [5.001760005950928, -0.007536032237112522, -2.9792425632476807] m, yaw 90.1 deg, settled speed max 0.036 m/s, max 3-D dev 0.071 m at t+9.22 s, max vertical dev 0.066 m.
