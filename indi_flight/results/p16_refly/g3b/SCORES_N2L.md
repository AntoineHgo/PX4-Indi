# N2 L re-fly (rotor-speed loss, motor 0): INDI entry refused, 3/3 PASS

Binary be1ef261 (`build/p16_refly/r6b/`); first flights cdb0d9c4 (`build/p16_refly/r6/`). Scorer `indi_flight/bench/n2_refused_check.py`,
unedited, `--t-req` = driver T_REQ to 2 decimals (58.46, 58.06, 58.25 s). Limits: thrust <= 20 %, tilt <= 5 deg.
Each cell: new (first flight).

| | n2_L_s1 | n2_L_s2 | n2_L_s3 |
|---|---|---|---|
| Verdict (checks a-e) | PASS (PASS) | PASS (PASS) | PASS (PASS) |
| Entry refused after request | yes (yes) | yes (yes) | yes (yes) |
| Thrust change % | 0.014 (0.083) | 0.016 (0.016) | 0.041 (0.047) |
| Tilt change deg | 0.33 (0.49) | 0.17 (0.23) | 0.16 (0.40) |
| esc_connectiontype | 5 (0) | 5 (0) | 5 (0) |
| Error count increase, motor 0 (others 0) | 9936 (9928) | 9936 (9936) | 9936 (9936) |
| nav_state 23 after request | never (never) | never (never) | never (never) |
| Not-ready event before request, s / reason | 52.30 / 3 (51.84 / 3) | 52.00 / 3 (52.15 / 3) | 52.19 / 3 (52.75 / 3) |

- Refusal: event `commander_modeswitch_not_avail` and log "Switching to External 1 is currently not available", about 10 ms after the request.
- Reason: readable from the `mc_indi_control_not_ready` event (argument byte 5): 3 = `rotor_speed_missing`, "rotor speed missing, stale or frozen".
  It is the last report before the request (about 6 s earlier), not attached to the refusal itself. `arming_check_reply` is not in the logs.
- Limit: reason 3 covers both stale and frozen, so it does not show which detector refused entry.
