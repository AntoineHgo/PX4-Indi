# G2 accel cell: z.ulg

c source: {'c_source': 'status', 'field': 'indi_control_status.acceleration_setpoint[3]'}  |  a source: {'a_source': 'vehicle_acceleration rotated with vehicle_attitude', 'a_rate_hz': 266.6666666669092, 'filter': '2nd-order low-pass 30.0 Hz divided out (IMU_ACCEL_CUTOFF)'}  |  mass 0.61 kg (--mass)  |  DM threshold rate 800.0 Hz

| axis | valid | PASS | PM deg | GM dB | plateau GM dB | min(GM,pl) dB | DM ms (min) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / phase deg | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| z | False | no | NaN | NaN | 9.26 | 9.26 | NaN (2.5) | none | 17/25 | 0.863 | 1.20 / 15.5 | estimated c->a response peaks at |T| = 4.49 > 1.25: d scale or mass wrong, or structure B does not hold; cross-check -c/a vs F breached: worst 1.20 dB / 15.5 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold; no gain crossover inside the excited band: INVALID (wrong mass/force scale, loop gain out of range, or no rejection) |
