# N3 stale-setpoint hold: 12_28_02.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.888 | 18.7 | 0.99 | 0.104 | 0.047 | 0.385 | 0.48 | 13.4 (50.0) | 0.55 | PASS |

Event 0: window 11.75 s (end: nav_state 23->2), nav_state 23, last setpoint 69.669 s, engaged delay 0.019 s (<= 1), reference NED [6.663369655609131, 0.01054488867521286, -2.9017300605773926] m, yaw 91.1 deg, settled speed max 0.055 m/s, max 3-D dev 0.385 m at t+0.59 s, max vertical dev 0.033 m.
