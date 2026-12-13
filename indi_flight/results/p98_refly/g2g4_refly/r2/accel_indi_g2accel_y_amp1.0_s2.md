# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y | True | PASS | 45.52 | 8.46 | 7.72 | 7.72 | 332.7 (2.5) | 0.38 | 29/29 | 0.909 | 1.09 / 10.9 | per-bin breach: must be explained in ANOMALIES.md before the cell counts: 5 bin(s) beyond 1.5 dB / 10.0 deg (0.20 Hz, 0.25 Hz, 0.30 Hz, 0.35 Hz, 2.90 Hz), worst 1.09 dB / 10.9 deg |
