# N3 stale-setpoint hold: 15_29_50.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.829 | 2.5 | 0.03 | 0.051 | 0.057 | 0.073 | 0.07 | 0.9 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 78.626 s, engaged delay 0.002 s (<= 1), reference NED [2.023151397705078, -0.0015043701278045774, -2.909095525741577] m, yaw 90.8 deg, settled speed max 0.065 m/s, max 3-D dev 0.073 m at t+5.80 s, max vertical dev 0.036 m.
