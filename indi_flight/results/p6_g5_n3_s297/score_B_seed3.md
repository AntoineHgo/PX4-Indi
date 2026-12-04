# N3 stale-setpoint hold: 15_49_00.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.845 | 8.8 | 1.02 | 0.096 | 0.066 | 0.287 | 0.67 | 19.9 (50.0) | 0.31 | PASS |

Event 0: window 11.78 s (end: nav_state 23->2), nav_state 23, last setpoint 69.636 s, engaged delay 0.009 s (<= 1), reference NED [6.586642265319824, -0.028475815430283546, -2.9350132942199707] m, yaw 90.4 deg, settled speed max 0.046 m/s, max 3-D dev 0.288 m at t+0.65 s, max vertical dev 0.067 m.
