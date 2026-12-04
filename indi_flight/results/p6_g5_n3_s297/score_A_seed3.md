# N3 stale-setpoint hold: 15_50_18.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 78.110 | 6.2 | 0.02 | 0.052 | 0.059 | 0.064 | 0.06 | 0.5 (50.0) | 0.00 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 77.904 s, engaged delay 0.006 s (<= 1), reference NED [1.9552196264266968, 0.0028861546888947487, -2.9259276390075684] m, yaw 91.0 deg, settled speed max 0.053 m/s, max 3-D dev 0.078 m at t+7.30 s, max vertical dev 0.071 m.
