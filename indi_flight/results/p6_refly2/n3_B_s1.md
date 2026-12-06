# N3 stale-setpoint hold: 12_27_24.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.748 | 17.5 | 1.00 | 0.102 | 0.042 | 0.392 | 0.25 | 14.2 (50.0) | 0.54 | PASS |

Event 0: window 11.76 s (end: nav_state 23->2), nav_state 23, last setpoint 69.530 s, engaged delay 0.017 s (<= 1), reference NED [6.385190725326538, -0.010293520521372557, -2.9092565774917603] m, yaw 91.0 deg, settled speed max 0.065 m/s, max 3-D dev 0.392 m at t+0.58 s, max vertical dev 0.016 m.
