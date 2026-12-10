# G2 accel cell: z.ulg

c source: {'c_source': 'pid', 'field': 'vehicle_local_position_setpoint.acceleration[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 42.76 | 17.07 | 15.22 | 15.22 | 248.0 (2.5) | 0.48 | 29/29 | 0.976 | 0.51 / 10.4 | cross-check -c/a vs F breached: worst 0.51 dB / 10.4 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold |
