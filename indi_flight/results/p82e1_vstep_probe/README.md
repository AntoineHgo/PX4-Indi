# P8.2.e1 velocity-step probe, gain set A (S406)
Flew: yes (seed 1, nominal plant, GNSS delay 110, binary sha c7a23bd9..., see run.json). First attempt hit a host wall-clock jump, identical rerun OK. No LOC, vx hold final 0.012 m/s.
Mapping: att P 8 -> MC_INDI_ROLL_P = MC_INDI_PITCH_P = 8; Kp 0.6 -> MC_INDI_XY_P; Kv 2.0 -> MC_INDI_XY_VP. Rate K 8.5, Z_P 1, Z_VP 4 unchanged.
Metrics (vs_metrics.py on truth vx, from first vx>0.1; s402 s1 = p6_refly2 log, same scenario/seed; analysis = diag_outer_tracking.py, json here):
| | s402 s1 (6.5/1.2/2.4) | set A |
|---|---|---|
| t90 / rise 10-90 | 0.46 / 0.43 s | 0.75 / 0.72 s |
| overshoot | 4.1 % (2.083) | 4.8 % (2.096) |
| settle (last abs err >0.1) | 0.52 s | 1.09 s |
| tilt max | 26.5 deg | 23.2 deg |
| z up excursion at tilt | 6.4 cm, vz up 0.20 | 1.0 cm, vz up 0.046 |
| z after peak | +3.4 cm | -3.9 cm (dip), vz -0.089 |
Oscillation: none; vx error p-p 1-4 s 0.15 m/s (slow tail, 1 zero crossing) vs 0.07 (3 crossings) old.
Altitude: old "4 cm dip / vz -0.18" not reproduced as stated; here the up-bump shrank 6.4 -> 1.0 cm and a 3.9 cm dip with vz -0.09 follows (z_chain png).
Unverified: g55_check says INVALID only because indi_pos_status is not logged (its rms/end/dz tests pass: 0.013, 0.012, dz 0.072 m); single seed; settle/rise are my own definitions, not scorer ones.
