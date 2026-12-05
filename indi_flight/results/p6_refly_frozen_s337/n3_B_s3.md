# N3 stale-setpoint hold: 15_31_11.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.984 | 11.3 | 0.97 | 0.097 | 0.042 | 0.371 | 0.58 | 13.7 (50.0) | 0.53 | PASS |

Event 0: window 11.75 s (end: nav_state 23->2), nav_state 23, last setpoint 69.772 s, engaged delay 0.011 s (<= 1), reference NED [6.86049747467041, -0.042706217616796494, -2.9471960067749023] m, yaw 90.8 deg, settled speed max 0.063 m/s, max 3-D dev 0.371 m at t+0.57 s, max vertical dev 0.041 m.
