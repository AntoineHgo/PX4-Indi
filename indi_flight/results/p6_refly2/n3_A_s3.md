# N3 stale-setpoint hold: 12_26_44.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.377 | 10.0 | 0.01 | 0.048 | 0.056 | 0.088 | 0.03 | 0.8 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 78.167 s, engaged delay 0.010 s (<= 1), reference NED [1.9932337999343872, -0.02081947587430477, -2.9554357528686523] m, yaw 90.6 deg, settled speed max 0.060 m/s, max 3-D dev 0.092 m at t+10.36 s, max vertical dev 0.040 m.
