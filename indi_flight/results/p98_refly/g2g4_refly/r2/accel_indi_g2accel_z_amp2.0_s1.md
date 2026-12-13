# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | True | PASS | 61.73 | 16.50 | 16.18 | 16.18 | 251.9 (2.5) | 0.68 | 24/25 | 0.911 | 0.98 / 10.3 | per-bin breach: must be explained in ANOMALIES.md before the cell counts: 1 bin(s) beyond 1.5 dB / 10.0 deg (0.30 Hz), worst 0.98 dB / 10.3 deg |
