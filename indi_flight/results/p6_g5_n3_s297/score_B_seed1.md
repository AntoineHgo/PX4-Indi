# N3 stale-setpoint hold: 15_47_44.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.888 | 11.3 | 1.01 | 0.081 | 0.041 | 0.278 | 0.66 | 21.0 (50.0) | 0.30 | PASS |

Event 0: window 11.78 s (end: nav_state 23->2), nav_state 23, last setpoint 69.676 s, engaged delay 0.011 s (<= 1), reference NED [6.647689342498779, 0.06084512546658516, -2.9243106842041016] m, yaw 90.8 deg, settled speed max 0.063 m/s, max 3-D dev 0.279 m at t+0.65 s, max vertical dev 0.031 m.
