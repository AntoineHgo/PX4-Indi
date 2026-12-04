# N3 stale-setpoint hold: 06_38_02.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 82.707 | 2.5 | 0.02 | 0.040 | 0.047 | 0.030 | 0.03 | 0.4 (50.0) | 0.00 | PASS |

Event 0: window 9.86 s (end: nav_state 23->2), nav_state 23, last setpoint 82.505 s, engaged delay 0.002 s (<= 1), reference NED [5.001760005950928, -0.007536032237112522, -2.9792425632476807] m, yaw 90.1 deg, settled speed max 0.036 m/s, max 3-D dev 0.071 m at t+9.22 s, max vertical dev 0.066 m.
