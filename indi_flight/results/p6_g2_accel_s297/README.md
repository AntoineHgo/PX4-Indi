# P6.G2.ACCEL pre-test re-fly, axis z (S297, agent s297_g2)
Same setup as ../p6_g2_accel_pretest_s296/README.md: binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt), quad5in, speed 4, nominal plant (GPS_DLY 110 / GNSS0_DELAY 110), z multisine Tp 10, NP 5, amp 1.0 m/s^2, setpoint-streaming variant (sim_schedule `0 anchor nav_state=23` / `500000 sp_hold`). Time alignment: ../p6_g2_accel_pretest_s296/TIME_ORIGIN.md (< 1 ms, no shift). Not committed.

## Driver
drive.py = s296 drive.py plus, after sim.cleanup(): run.json ({"model_variant": null, axis, Tp, amp, seed}) and the larger ulg copied to <run>/z.ulg. disturbance.log/csv are already written by disturbance.py into the run dir, so the scorer runs with the ulg's own directory (no stub, no hard link).

## Reproduce
    indi_flight/bench/run_wt_control.sh -n s297_g2_s1 -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_s297/drive.py 4 seed1 1 z 10 1.0   # seed 2: name seed2, arg 2
    indi_flight/bench/run_wt_control.sh -n s297_g2_sc1 -t 600 -- python3 indi_flight/bench/g2_accel_cell.py indi_flight/results/p6_g2_accel_s297/seed1/z.ulg --axis z --Tp 10 --dist-csv indi_flight/results/p6_g2_accel_s297/seed1/disturbance.csv --mass 0.61 --out-json indi_flight/results/p6_g2_accel_s297/score_seed1.json --out-md indi_flight/results/p6_g2_accel_s297/score_seed1.md
Run dirs seed1/, seed2/ and z.ulg stay untracked.

## Task 2: update rate of c (s296 amp1p0s log, z_amp1p0_seed1_hold.ulg, window 76.89-126.89 s)
- vehicle_local_position: 88.9 Hz. indi_control_status: 99.8 Hz.
- indi_control_status.acceleration_setpoint[0..2] (c): 88.8 value changes/s, i.e. c changes only when a new vehicle_local_position arrives (position loop, ~89 Hz here), not at the 100 Hz status rate. 200 Hz (or 800 Hz) status logging would add only repeated samples of c; the scorer is limited by c update rate ~89 Hz.

## Scores (z, amp 1.0, Tp 10, NP 5, mass 0.61)
| run | valid | PM deg | GM dB (plateau) | DM ms (thr 2.5) | crossover Hz | kept/exc | coh min kept | xcheck mag dB / deg | |T| peak | flags |
|---|---|---|---|---|---|---|---|---|---|---|
| seed1 | False | 60.09 | 18.34 (18.30) | 494.8 | 0.34 | 23/25 | 0.853 | 0.35 / 7.8 | 1.51 | coh < 0.9 within a decade of crossover; |T| > 1.25 |
| seed2 | False | 59.30 | 17.61 (18.18) | 491.8 | 0.33 | 25/25 | 0.914 | 0.52 / 9.4 | 1.48 | |T| > 1.25 |
| s296 amp1p0s (seed 1) | False | 53.07 | 18.55 | 454.4 | 0.32 | 25/25 | 0.867 | 0.69 / 7.0 | 1.45 | coh < 0.9; |T| > 1.25 |
Mass check passes now (no workaround). Scores: score_seed1.{json,md}, score_seed2.{json,md}.
|T| peak frequency: the scorer reports only the value. From the JSON L(f), L/(1+L) is largest at the lowest bin 0.2 Hz in all three (|T| 1.48/1.49/1.53, a different estimator than T_peak 1.51/1.48/1.45), so the peak sits at the band edge, not near crossover. Not verified against the scorer's own estimator.

## Comparison
- Seed 1 vs s296 (same seed, same plant, repeat flight): PM 60.1 vs 53.1 (+7 deg), GM 18.3 vs 18.5, DM 495 vs 454 ms, crossover 0.34 vs 0.32, |T| 1.51 vs 1.45, coherence min 0.853 vs 0.867. Gains agree within ~10 %, PM differs by 7 deg between repeats (the sim is not bit-repeatable, SIM_GZ_SEED 0 but different clocks/timing; cause not checked). Seed 2 agrees with seed 1 within 1 deg PM.
- Still INVALID: |T| ~1.5 > 1.25 flag in both seeds (same as s296 amp1p0s, amplitude-dependent per s296 Finding 4; not resolved), and seed 1 also has coherence < 0.9 near crossover (seed 2 passes it, 0.914). So the driver fix removes the mass/run.json workaround only; the runs do not become valid.
