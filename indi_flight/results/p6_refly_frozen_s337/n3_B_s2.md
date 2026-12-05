# N3 stale-setpoint hold: 15_30_32.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 70.216 | 8.8 | 1.00 | 0.117 | 0.071 | 0.394 | 0.61 | 13.5 (50.0) | 0.55 | PASS |

Event 0: window 11.75 s (end: nav_state 23->2), nav_state 23, last setpoint 70.007 s, engaged delay 0.009 s (<= 1), reference NED [6.7920050621032715, -0.054516129195690155, -2.9865267276763916] m, yaw 90.9 deg, settled speed max 0.049 m/s, max 3-D dev 0.394 m at t+0.59 s, max vertical dev 0.068 m.
