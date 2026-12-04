# N3 stale-setpoint hold: 15_48_22.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.829 | 12.5 | 1.02 | 0.088 | 0.049 | 0.286 | 0.10 | 21.1 (50.0) | 0.30 | PASS |

Event 0: window 11.77 s (end: nav_state 23->2), nav_state 23, last setpoint 69.616 s, engaged delay 0.013 s (<= 1), reference NED [6.379609107971191, 0.00907623115926981, -2.9215457439422607] m, yaw 90.7 deg, settled speed max 0.023 m/s, max 3-D dev 0.287 m at t+0.65 s, max vertical dev 0.055 m.
