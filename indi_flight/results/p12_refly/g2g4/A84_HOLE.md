# A-84 indi_control_status hole location (yaw_267hz_s1, G2 rate)

- Script: build/p12_g2g4/score/a84_hole.py (pyulog, run with /usr/bin/python3; log = indi_g2rate_yaw_267hz_s1/z.ulg, identical to rootfs 02_23_39.ulg)
- indi_control_status: 4207 samples, mode window 39.385 to 86.702 s (log time); largest pyulog gap 12.5 ms at 45.021 to 45.034 s; max timestamp_sample gap 11.25 ms.
- Injection window (disturbance_trigger.json onset_px4_s 76.471, duration 30 s): 76.471 to 106.471 s. No nav_state/arming change within +-2 s of the largest gap (nav 23, arm 2 throughout). vehicle_angular_velocity and actuator_motors: 2 samples each inside the gap (no hole). logged messages within +-2 s: none. logger_status: 4 samples nearby.
- Reading: the 704 ms hole in SCORES_R4_G2RATE.md / rate_holes_*yaw_267hz_s1.json does NOT appear in the raw z.ulg via pyulog; the largest indi_control_status gap is 12.5 ms, so the hole location is unresolved. The scorer's 704 ms (62 missing) must come from a different sampling or expected-period convention and needs checking in the scorer before attributing it to the injection window or a mode entry.
