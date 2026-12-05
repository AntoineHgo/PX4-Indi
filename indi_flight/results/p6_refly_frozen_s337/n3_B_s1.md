# N3 stale-setpoint hold: 15_12_24.ulg

Verdict: **PASS**  (marker: status)

- Truth topics must be logged at full rate (>= 50 Hz, P6 harness requirement), else the event is INVALID.
- Pass conditions: engaged, hold RMS (full window), tilt.  Max horizontal, yaw and RMS from t+5 s are reported only.

| event | t_stale s | marker-expected ms | speed m/s | hold RMS m (<=0.3) | RMS from t+5s m | max horiz m (rep.) | yaw deg (rep.) | tilt deg (limit) | t speed<thr s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.705 | 11.3 | 0.99 | 0.107 | 0.045 | 0.398 | 0.15 | 13.7 (50.0) | 0.55 | PASS |

Event 0: window 11.77 s (end: nav_state 23->2), nav_state 23, last setpoint 69.494 s, engaged delay 0.011 s (<= 1), reference NED [6.328453063964844, 0.054957251995801926, -2.9500927925109863] m, yaw 90.6 deg, settled speed max 0.045 m/s, max 3-D dev 0.398 m at t+0.59 s, max vertical dev 0.032 m.
