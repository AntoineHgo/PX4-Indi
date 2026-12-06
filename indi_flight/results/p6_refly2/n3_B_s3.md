# N3 stale-setpoint hold: 12_28_40.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.897 | 11.2 | 1.01 | 0.106 | 0.040 | 0.406 | 0.72 | 14.0 (50.0) | 0.55 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 69.686 s, engaged delay 0.011 s (<= 1), reference NED [6.989480972290039, 0.04062779247760773, -2.9042153358459473] m, yaw 90.8 deg, settled speed max 0.045 m/s, max 3-D dev 0.406 m at t+0.59 s, max vertical dev 0.018 m.
