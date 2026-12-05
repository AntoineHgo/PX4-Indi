# S317 G2.ACCEL z re-fly after thrust floor fix

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
sha256 17c0d96214ca478329ded408ed5261c25f29adfb906bc659dd1612ce7022385e (prefix 17c0d962, matches)

## Commands

Fly (seed N = 1, 2, 3, one at a time):

    indi_flight/bench/run_wt_control.sh -n s317_g2_sN -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_z_s317/drive.py 4 seedN N z 10 1.0

Score:

    indi_flight/bench/run_wt_control.sh -n s317_g2_scN -t 600 -- python3 indi_flight/bench/g2_accel_cell.py indi_flight/results/p6_g2_accel_z_s317/seedN/z.ulg --axis z --Tp 10 --dist-csv indi_flight/results/p6_g2_accel_z_s317/seedN/disturbance.csv --mass 0.61 --out-json indi_flight/results/p6_g2_accel_z_s317/score_seedN.json --out-md indi_flight/results/p6_g2_accel_z_s317/score_seedN.md

All three flights completed (rc=0, disarmed OK). Scorer exit code was 1 on all three; the md output is a normal verdict (INVALID), no traceback in the logs.

## Per-seed results (z axis)

| seed | valid | PASS | PM deg | GM dB | DM ms | crossover Hz | coherence min | verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | False | no | NaN | NaN (plateau 9.26) | NaN | none | 0.863 | INVALID: no gain crossover; c->a peak 4.49 > 1.25; xcheck 1.20 dB / 15.5 deg breached |
| 2 | False | no | NaN | NaN (plateau 8.72) | NaN | none | 0.856 | INVALID: no gain crossover; c->a peak 4.77 > 1.25 |
| 3 | False | no | NaN | NaN (plateau 8.93) | NaN | none | 0.813 | INVALID: no gain crossover; c->a peak 4.66 > 1.25 |

## Comparison with s297 (old binary, same scorer)

| seed | s297 PM / GM / DM | s297 verdict | S317 PM / GM / DM |
|---|---|---|---|
| 1 | 60.09 deg / 18.34 dB / 494.8 ms | re-fly (coherence < 0.9), c->a peak 1.51 | NaN / NaN / NaN, no crossover, c->a peak 4.49 |
| 2 | 59.30 deg / 17.61 dB / 491.8 ms | c->a peak 1.48 | NaN / NaN / NaN, no crossover, c->a peak 4.77 |

The old s297 runs had a gain crossover near 0.33-0.34 Hz with positive margins. The thrust-floor-fixed binary gives no crossover in the excited band and a c->a response peak near 4.5-4.8, roughly three times the s297 value. The fix changed the z-axis loop substantially, so these margins cannot be used as a pass. Seed 3 has no s297 counterpart.

Raw run dirs (seed1..3/), .ulg files and fly logs stay untracked.
