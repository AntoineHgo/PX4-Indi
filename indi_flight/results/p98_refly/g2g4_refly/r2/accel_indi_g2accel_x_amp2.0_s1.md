# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x | False | no | 48.20 | 8.78 | 8.20 | 8.20 | 369.2 (2.5) | 0.36 | 29/29 | 0.993 | 0.20 / 13.8 | run validity: setpoint_hold true on 1/9924 status samples in the window; per-bin breach: must be explained in ANOMALIES.md before the cell counts: 3 bin(s) beyond 1.5 dB / 10.0 deg (0.20 Hz, 0.25 Hz, 2.90 Hz), worst 0.20 dB / 13.8 deg |
