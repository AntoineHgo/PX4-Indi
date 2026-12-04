# N3 stale-setpoint hold: 15_46_54.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 79.154 | 12.5 | 0.03 | 0.037 | 0.043 | 0.053 | 0.06 | 0.6 (50.0) | 0.00 | PASS |

Event 0: window 11.75 s (end: nav_state 23->2), nav_state 23, last setpoint 78.941 s, engaged delay 0.013 s (<= 1), reference NED [1.9410206079483032, -0.008045588620007038, -2.9875221252441406] m, yaw 90.8 deg, settled speed max 0.047 m/s, max 3-D dev 0.057 m at t+7.81 s, max vertical dev 0.038 m.
