# N3 stale-setpoint hold: 12_25_25.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.460 | 10.0 | 0.01 | 0.027 | 0.026 | 0.037 | 0.05 | 0.6 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 78.250 s, engaged delay 0.010 s (<= 1), reference NED [2.0305769443511963, 0.04001760855317116, -2.974487066268921] m, yaw 90.5 deg, settled speed max 0.040 m/s, max 3-D dev 0.044 m at t+4.05 s, max vertical dev 0.026 m.
