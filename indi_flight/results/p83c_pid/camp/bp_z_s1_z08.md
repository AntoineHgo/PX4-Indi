# G2 accel cell: z.ulg

c source: {'c_source': 'pid', 'field': 'vehicle_local_position_setpoint.acceleration[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | True | PASS | 53.00 | 17.22 | 16.62 | 16.62 | 279.4 (2.5) | 0.53 | 29/29 | 0.993 | 0.85 / 9.0 | - |
