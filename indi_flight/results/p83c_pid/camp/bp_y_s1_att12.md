# G2 accel cell: z.ulg

c source: {'c_source': 'pid', 'field': 'vehicle_local_position_setpoint.acceleration[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y | True | PASS | 49.70 | 16.32 | 15.92 | 15.92 | 467.3 (2.5) | 0.30 | 29/29 | 0.992 | 0.46 / 4.2 | - |
