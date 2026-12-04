# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 61.23 | 14.48 | 14.46 | 14.46 | 258.4 (2.5) | 0.66 | 23/25 | 0.890 | 0.60 / 7.6 | coherence < 0.9 within one decade of crossover 0.66 Hz: re-fly, not a failure; estimated c->a response peaks at |T| = 3.51 > 1.25: d scale or mass wrong, or structure B does not hold |
