# N3 stale-setpoint hold: 15_29_08.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.449 | 6.2 | 0.03 | 0.052 | 0.064 | 0.063 | 0.06 | 0.8 (50.0) | 0.00 | PASS |

Event 0: window 11.78 s (end: nav_state 23->2), nav_state 23, last setpoint 78.242 s, engaged delay 0.006 s (<= 1), reference NED [1.9423322081565855, 0.008241661358624792, -2.9205288887023926] m, yaw 90.0 deg, settled speed max 0.060 m/s, max 3-D dev 0.077 m at t+6.97 s, max vertical dev 0.056 m.
