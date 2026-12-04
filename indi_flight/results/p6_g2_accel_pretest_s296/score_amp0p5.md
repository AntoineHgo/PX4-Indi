# G2 accel cell: z_amp0p5_seed1.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 66.84 | 14.60 | 14.61 | 14.60 | 313.7 (2.5) | 0.59 | 24/25 | 0.839 | 2.94 / 16.5 | run validity: setpoint_hold true on 4989/4989 status samples in the window; coherence < 0.9 within one decade of crossover 0.59 Hz: re-fly, not a failure; estimated c->a response peaks at |T| = 3.52 > 1.25: d scale or mass wrong, or structure B does not hold; cross-check -c/a vs F breached: worst 2.94 dB / 16.5 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold; flown mass undeterminable (run.json or disturbance.log mass missing/unreadable): INVALID |
