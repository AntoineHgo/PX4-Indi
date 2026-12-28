# Key 2 step scores at the model origin and at the centre of gravity

Scorer `indi_flight/bench/g2_step_rp_accel_key2.py`. CG = (0, 0, -0.065) m body FRD from the origin;
a_cg = a_truth + R(q)[alpha x r + w x (w x r)], w = sim_ground_truth body rates, alpha = central difference on the 1 kHz grid,
same 10 Hz zero-phase filter. Every cell is **origin / CG**. Gates (unchanged): filtered OS <= 5 %, settle <= 450 ms.
Gap, a_f and unfiltered (u) values are reported only. Jerk 8 is reported only.

| freeze | run | OS % (gate) | settle ms (gate) | gap % | a_f m/s2 | OS % u | settle ms u | pass/fail |
|---|---|---|---|---|---|---|---|---|
| p16 4d47c8d3 | roll_j4_s1 | 15.01 / 6.07 | 701 / 707 | -6.24 / -6.34 | 2.464 / 2.461 | 15.28 / 6.12 | 702 / 710 | FAIL / FAIL |
| p16 4d47c8d3 | roll_j4_s2 | 14.10 / 5.78 | 705 / 703 | -6.62 / -6.62 | 2.454 / 2.454 | 14.42 / 5.82 | 707 / 702 | FAIL / FAIL |
| p16 4d47c8d3 | roll_j4_s3 | 14.72 / 5.77 | 958 / 671 | -6.97 / -6.91 | 2.445 / 2.446 | 15.06 / 5.83 | 1420 / 672 | FAIL / FAIL |
| p16 4d47c8d3 | pitch_j4_s1 | 23.45 / 10.47 | 700 / 722 | -7.08 / -7.08 | 2.442 / 2.442 | 23.75 / 10.54 | 700 / 721 | FAIL / FAIL |
| p16 4d47c8d3 | pitch_j4_s2 | 23.68 / 10.93 | 984 / 720 | -6.62 / -6.54 | 2.454 / 2.456 | 24.09 / 10.97 | 984 / 720 | FAIL / FAIL |
| p16 4d47c8d3 | pitch_j4_s3 | 22.63 / 9.98 | 892 / 713 | -6.98 / -6.94 | 2.444 / 2.445 | 22.97 / 10.03 | 899 / 713 | FAIL / FAIL |
| p16 4d47c8d3 | roll_j8_s1 | 46.38 / 25.32 | never / 980 | -7.25 / -7.08 | 2.437 / 2.442 | 47.04 / 25.45 | never / 979 | FAIL / FAIL |
| p16 4d47c8d3 | pitch_j8_s1 | 43.72 / 23.56 | 996 / 944 | -7.05 / -6.85 | 2.442 / 2.448 | 44.49 / 23.65 | 994 / 944 | FAIL / FAIL |
| p17 ac424d5c | roll_j4_s1 | 7.68 / 1.05 | 604 / 608 | -6.48 / -6.49 | 2.457 / 2.457 | 7.59 / 1.08 | 602 / 607 | FAIL / FAIL |
| p17 ac424d5c | roll_j4_s2 | 7.28 / 0.90 | 583 / 569 | -6.82 / -6.76 | 2.448 / 2.450 | 7.21 / 0.94 | 581 / 570 | FAIL / FAIL |
| p17 ac424d5c | roll_j4_s3 | 7.14 / 0.45 | 621 / 617 | -6.93 / -6.86 | 2.446 / 2.447 | 7.08 / 0.47 | 623 / 619 | FAIL / FAIL |
| p17 ac424d5c | pitch_j4_s1 | 6.59 / 0.33 | 653 / 630 | -6.80 / -6.75 | 2.449 / 2.450 | 6.46 / 0.36 | 657 / 629 | FAIL / FAIL |
| p17 ac424d5c | pitch_j4_s2 | 7.10 / 0.55 | 610 / 612 | -6.83 / -6.77 | 2.448 / 2.450 | 7.03 / 0.55 | 610 / 611 | FAIL / FAIL |
| p17 ac424d5c | pitch_j4_s3 | 6.42 / 0.01 | 608 / 594 | -6.53 / -6.63 | 2.456 / 2.453 | 6.34 / 0.04 | 609 / 593 | FAIL / FAIL |
| p17 ac424d5c | roll_j8_s1 | 29.85 / 13.27 | 704 / 718 | -7.14 / -7.10 | 2.440 / 2.441 | 29.48 / 13.28 | 834 / 718 | FAIL / FAIL |
| p17 ac424d5c | pitch_j8_s1 | 28.61 / 12.60 | 690 / 711 | -6.26 / -6.29 | 2.463 / 2.462 | 28.46 / 12.63 | 691 / 711 | FAIL / FAIL |

Gated jerk-4 rows at CG: p16 OS 5.77-10.93 % (0 of 6 within limit), settle 0 of 6, pass 0 of 6.
p17 OS 0.01-1.05 % (6 of 6 within limit), settle 569-630 ms (0 of 6), pass 0 of 6.

Checks: `--selftest` PASS (CG overshoot 1.45 % recovered; origin 8.39 %, wrong sign 17.06 %). `--cg-offset 0 0 0` stdout is
byte-identical to the previous script on all 16 logs and matches key 2 in both SCORES_STEP_RP.md. Logged body rates agree with
the attitude derivative (rms <= 0.002 rad/s, step window). Not checked: time offset between truth acceleration and rates.

Command, from the repo root (add `--cg-offset 0 0 0` for the origin; logs are already uncompressed .ulg):

    for d in build/p16_refly/step build/p17_step/freeze; do PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 \
      indi_flight/bench/g2_step_rp_accel_key2.py --shaped $d/*/flight.ulg; done
