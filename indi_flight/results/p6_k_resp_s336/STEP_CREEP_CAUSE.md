# Why the tilt keeps rising during the INDI acceleration step (S336 pre-test)

Script: `step_creep.py` (read-only; `python3 step_creep.py FLIGHT_DIR`, `TABLE=1` prints a time table). Flights: build/p6_k_resp_s336/work/step_roll_K{7,8.5,10}_s1.

## Method
All signals are simulator truth (`vehicle_local_position_groundtruth`, `vehicle_attitude_groundtruth`), window t_on .. t_on + 1.5 s, t_on from step_score.
- v: truth horizontal velocity along the step axis (sign so that the step is positive).
- a: truth acceleration = slope of a local linear fit of v over +-0.15 s. a_up likewise from -vz.
- tilt: truth roll (pitch) about the step axis, relative to the 1 s before t_on (step_score convention).
- f = (g + a_up) * tan(tilt), horizontal specific force. d = f - a, the drag estimate. Fit d = c*v over 0.4 .. 1.5 s.
- Thrust-based f not used (thrust_measured is a normalised value). Not checked: gz model drag (quad5in model file not found quickly), and whether the sim wind has a mean component.

## Numbers (0.4 .. 1.5 s)
| K | tilt 0.4 s | tilt 1.4 s | v end [m/s] | a truth mean | a at 0.4 / 1.5 s | d mean | c through 0 [1/s] | R2 (through 0) | c, c0 affine (R2) |
|---|---|---|---|---|---|---|---|---|---|
| 7 | 15.1 | 21.5 | 3.10 | 2.50 | 2.52 / 2.92 | 0.87 | 0.49 | 0.955 | 0.50, -0.01 (0.955) |
| 8.5 | 15.3 | 21.1 | 3.16 | 2.47 | 2.59 / 2.97 | 0.82 | 0.45 | 0.942 | 0.48, -0.07 (0.947) |
| 10 | 15.7 | 21.5 | 3.10 | 2.47 | 2.58 / 2.98 | 0.88 | 0.50 | 0.929 | 0.47, +0.05 (0.932) |

K 8.5 time table (v, a, tilt, f, d): 0.4 s 0.46, 2.59, 15.3, 2.64, 0.05; 0.8 s 1.50, 2.42, 17.5, 3.11, 0.69; 1.2 s 2.44, 2.35, 19.6, 3.50, 1.15; 1.4 s 2.91, 2.44, 21.1, 3.79, 1.35.

## INDI module view
`indi_control_status.acceleration_setpoint` is constant at 2.628 m/s2 during the hold (all K), so the command is not drifting. The module's own measured acceleration is not logged as such (only torque/thrust measured; `vehicle_acceleration` is body-frame filtered, ~0.83 m/s2 mean on the roll axis, not comparable). The 2.4 vs 2.63 gap is real in truth acceleration: truth a is 2.3 .. 2.45 m/s2 for most of the hold (mean 2.47 over 0.4 .. 1.5 s, and lower still around 1.0 s), not only in the estimate.

## Conclusion: confirmed as the dominant cause (with a caveat)
d grows linearly with v: c ~ 0.45 .. 0.50 1/s, intercept ~0, R2 0.93 .. 0.96, same at all three K, so the creep does not depend on the rate gain. d reaches 1.35 m/s2 at 2.9 m/s; f has to rise from 2.64 to 3.8 m/s2 (tilt 15 -> 21 deg) for a to stay near 2.4. At 0.4 s, d ~ 0.05 and a ~ 2.6, so the first 15 deg is the right tilt for 2.63 m/s2. Caveat: d = f - a is a residual and also absorbs any wind relative drag, estimation lag of the outer acceleration loop and a/tilt smoothing error, so "drag" here means unmodelled horizontal force proportional to ground speed (c ~ 0.47 1/s, equivalent to ~0.27 kg/s linear drag at 0.566 kg). Whether it is gz body drag or wind-relative force needs the gz model/wind settings, which were not checked. The remaining ~10 % shortfall in a is the controller recovering that force slowly (a rises to ~2.9 by 1.5 s).
