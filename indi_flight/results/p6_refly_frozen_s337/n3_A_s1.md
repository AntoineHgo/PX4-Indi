# N3 stale-setpoint hold: 15_11_44.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.312 | 13.8 | 0.02 | 0.052 | 0.059 | 0.067 | 0.02 | 0.5 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 78.099 s, engaged delay 0.014 s (<= 1), reference NED [2.0378518104553223, 0.016827382147312164, -2.8805758953094482] m, yaw 91.1 deg, settled speed max 0.066 m/s, max 3-D dev 0.068 m at t+5.56 s, max vertical dev 0.053 m.
