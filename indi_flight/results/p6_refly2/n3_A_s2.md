# N3 stale-setpoint hold: 12_26_04.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.565 | 6.2 | 0.02 | 0.039 | 0.043 | 0.051 | 0.02 | 0.7 (50.0) | 0.00 | PASS |

Event 0: window 11.77 s (end: nav_state 23->2), nav_state 23, last setpoint 78.359 s, engaged delay 0.006 s (<= 1), reference NED [2.021108627319336, 0.00465347059071064, -2.971529245376587] m, yaw 90.5 deg, settled speed max 0.047 m/s, max 3-D dev 0.060 m at t+8.28 s, max vertical dev 0.037 m.
