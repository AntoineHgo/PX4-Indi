# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y | False | no | 49.68 | 8.92 | 8.73 | 8.73 | 361.3 (2.5) | 0.38 | 24/25 | 0.983 | 0.51 / 8.2 | 1 line(s) with coherence < 0.9 within one decade of a crossover dropped (0.20 Hz); margins on the kept lines; fewer than 2 coherent lines on each side of crossover 0.38 Hz within 0.12..1.21 Hz (1 below, 8 above): re-fly, not a failure |
