# G2 accel cell: z_amp1p0_seed1.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 58.74 | 18.05 | 18.23 | 18.05 | 482.9 (2.5) | 0.34 | 24/25 | 0.809 | 0.43 / 7.5 | run validity: setpoint_hold true on 4990/4990 status samples in the window; coherence < 0.9 within one decade of crossover 0.34 Hz: re-fly, not a failure; estimated c->a response peaks at |T| = 1.46 > 1.25: d scale or mass wrong, or structure B does not hold; flown mass undeterminable (run.json or disturbance.log mass missing/unreadable): INVALID |
