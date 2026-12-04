# force_multisine disturbance profile for the G2 acceleration-loop margin (S293)

Files: indi_flight/bench/disturbance.py (new profile), indi_flight/bench/tests/test_disturbance_multisine.py (new test).
g2_accel_cell.py and every other script: unchanged. Not committed. No flight, no gz run (the injector itself, which needs gz, was not run).

## What was added
`disturbance.py --profile force_multisine --out DIR [--axis x|y|z] [--Tp S] [--np N] [--accel-amp M_S2]`
- Convention = v1 outer-loop G2 (g2_key2_outer_s164.schroeder), pure-python copy (injector needs no numpy), test asserts equality:
  bins m/Tp, m = unique(round(geomspace(0.2 Tp, 8 Tp, 30))); Schroeder phases -pi k(k-1)/n, k = 1..n; per-sine amplitude
  amp/sqrt(n/2) so `--accel-amp` is the RMS of the acceleration (v1 `amp`). Tp = 10 s -> 25 bins (0.2..8 Hz), Tp = 20 s -> 29 bins.
- Defaults: axis z, Tp 10 s for z and 20 s for x/y (v1: ax3 10 s, ax1/2 20 s; the scorer has no fixed Tp default, it uses window/NP), np 5,
  amp 0.08 m/s^2 rms (v1 default). Duration = np x Tp (50 s z, 100 s x/y). The first period is the settling period (scorer scores 2..np).
- Force = mass x a(t), mass of the flown airframe (load_airframe, as the other profiles; already written to disturbance.log "mass X kg").
  Axis map NED -> gz ENU: x(N) -> +fy, y(E) -> +fx, z(D) -> -fz. Torque 0. csv logs the applied wrench at each clock tick on sim time (same code path).
- --axis/--Tp/--np/--accel-amp refused (rc 2) for other profiles; --duration refused for force_multisine; np < 2, Tp <= 0, amp <= 0 refused.
- Crest factor: 3.3 (z, Tp 10), 4.0 (x/y, Tp 20); peak acceleration at the default amp 0.08 rms: 0.26 m/s^2 (z), 0.32 m/s^2 (x/y).

## Tests (indi_flight/bench/tests/test_disturbance_multisine.py, plain python, 8 tests)
1. bins/phases/amplitude equal v1 for Tp 7, 10, 15, 20.
2. FFT over np x Tp per axis (two parameter sets each): energy only on bins m*np (off-bin max ~1e-15), amplitude amp*a1 per bin, rms = amp,
   force rms = amp x mass, force only on the intended gz component, no torque, equals the v1 function sample by sample.
3. literal ENU mapping (independent of g2_accel_cell): +N -> +fy, +E -> +fx, +D -> -fz.
4. csv text (5 decimals) is the applied force, spectrum still on the bins (off-bin max 9e-8 m/s^2).
5. defaults, duration, period, validation errors.
6. end to end: profile -> csv text -> g2_accel_cell.load_disturbance -> known loop (lagint of test_g2_accel_cell) with c noise -> score_cell,
   x, y, z, 3 noise seeds, median. Tolerance = the scorer's own test: PM 1 deg, GM 0.5 dB, DM 5 %. Got (est vs analytic):
   x PM 70.96/70.76, DM 211.3/208.3 ms; y PM 89.18/88.83; z PM 66.94/67.09, GM 15.99/16.07.
7. same with the scorer's default Tp (window/np, no --Tp): z PM 66.94/67.09, periodicity residual 0.004 (< 0.05 flag): works.
8. other profiles untouched (identity of functions, durations, one value).

Counts: test_disturbance_multisine 8/8, test_g2_accel_cell 7/7 (unchanged), test_disturbance_sizing OK, test_disturbance_k110 3/3.

## Break check
Flipped the z sign in MS_ENU (`"z": (2, -1.0)` -> `(2, 1.0)`): 2 of 8 FAILED (test_enu_literal_mapping, test_spectrum_amplitude_and_axis_mapping);
restored, 8/8. NOTE: the two end-to-end scorer tests do NOT catch a sign error (they pass on the broken file), because the synthetic loop uses the
d the scorer loads, so any consistent frame works. The sign/frame is guarded by tests 2-3 here and, in flight, by the scorer's frame_check against
sim_ground_truth.

## Unverified / decisions
- Not run through gz: the new code paths in main() (argument handling reaches the injector only up to the arg checks, tested by hand; rc 2 messages seen).
- Amplitude 0.08 m/s^2 rms is the v1 number, copied; in SITL it is small (0.8 % g, ~0.5 deg tilt). Raise with --accel-amp if coherence is low
  (peak = 4 x rms on x/y). DECISION for the owner: keep v1 amplitude or choose a SITL-specific one.
- Tp 20 s on x/y gives 100 s of injection (z: 50 s); Tp must be a multiple of 5 s for the edge bins to land exactly on 0.2 and 8 Hz
  (other Tp: v1 rounding puts edge bins up to half a bin outside; the scorer filters to 0.2..8 Hz).
- The vehicle must hold position while the force acts; the multisine is added on top of whatever the position loop does. No onset logic beyond the
  existing trigger file (onset_px4_s).
