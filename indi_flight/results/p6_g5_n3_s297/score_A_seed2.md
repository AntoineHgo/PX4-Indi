# N3 stale-setpoint hold: 15_49_38.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.179 | 12.5 | 0.04 | 0.042 | 0.051 | 0.042 | 0.04 | 0.4 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 77.966 s, engaged delay 0.012 s (<= 1), reference NED [2.0216739177703857, -0.0010543193202465773, -2.9260623455047607] m, yaw 90.1 deg, settled speed max 0.027 m/s, max 3-D dev 0.062 m at t+5.17 s, max vertical dev 0.061 m.
