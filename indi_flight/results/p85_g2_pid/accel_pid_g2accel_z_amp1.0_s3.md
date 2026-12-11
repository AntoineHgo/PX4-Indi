# G2 accel cell: z.ulg

c source: {'c_source': 'pid', 'field': 'vehicle_local_position_setpoint.acceleration[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | 52.97 | 17.24 | 16.64 | 16.64 | 283.0 (2.5) | 0.52 | 29/29 | 0.986 | 0.43 / 12.3 | cross-check -c/a vs F breached: worst 0.43 dB / 12.3 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold |
