# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 60.75 | 16.55 | 16.17 | 16.17 | 238.5 (2.5) | 0.71 | 24/25 | 0.942 | 2.34 / 9.9 | cross-check -c/a vs F breached: worst 2.34 dB / 9.9 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold |
