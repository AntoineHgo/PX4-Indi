# S341 G2.ATT pre-test: one horizontal accel cell (x, amp 1.0, seed 1, Tp 10)

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2 (frozen).
Raw: build/p6_g2_accel_xy_s341/x_amp1.0_s1/ (z.ulg is the driver's fixed name, the log of the x run).

Fly (drive.py of s318 unedited; its name argument is relative to its own dir, so ../../../build puts raw output in build/):
    indi_flight/bench/run_wt_control.sh -n s341_g2x_1 -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_z_s318/drive.py 4 ../../../build/p6_g2_accel_xy_s341/x_amp1.0_s1 1 x 10 1.0
Score:
    indi_flight/bench/run_wt_control.sh -n s341_g2x_sc -t 600 -- python3 indi_flight/bench/g2_accel_cell.py build/p6_g2_accel_xy_s341/x_amp1.0_s1/z.ulg --axis x --Tp 10 --dist-csv build/p6_g2_accel_xy_s341/x_amp1.0_s1/disturbance.csv --mass 0.61 --out-json score_x_amp1.0_s1.json --out-md score_x_amp1.0_s1.md
(scorer rc=1 because PASS=no; no traceback.)

## Scenario check
drive.py already takes AXIS as argument 4 and passes it to disturbance.py --axis; no edit needed. Flight rc=0, disarmed OK.
disturbance.csv: ~1 kHz (40002 rows), force only on gz-ENU fy (= NED x, North), peak 2.0 N = 1.0 m/s2 rms * 0.61 kg * multisine peak; fx = fz = 0.
Tp 10 was used as asked (disturbance.py default on x/y is 20 s; the z cells and this cell use 10).

## Result (valid, FAIL on PM)
valid True, PASS no. PM 33.89 deg (limit 45: FAIL), GM 7.74 dB (plateau 7.38, limit 6: ok), DM 230.3 ms (min 2.5 ms: ok).
Gain crossover 0.41 Hz. Lines kept/excited 25/25, coherence min kept 0.965, no flags.
Cross-check -c/a vs F: 1.07 dB / 9.8 deg (tol 1.5 / 10: inside, phase margin of the check is thin).
Compare z (s318): PM 59-60, GM 16.5, crossover 0.67 Hz.

## flat-2
Not a g2_accel_cell.py term by name: it is the strict reading in g2_rate_key2_cli.py (a crossover needs 2 kept lines per side,
vs the band-edge rule min(2, excited lines on that side); see p6_g2_rate_yaw_s336/COHERENCE_KEY2.md). g2_accel_cell.py applies the
strict flat MIN_SIDE_LINES per side within COUNT_HALF_DECADE, with no band-edge relaxation, i.e. the flat-2 reading itself.
Harmless here: 25/25 kept, crossover 0.41 Hz with lines both sides. It could only bite if a crossover sits within ~0.2 Hz of fmin.

## If this pre-test is accepted (valid): remaining commands (same fly/score pattern, N = seed)
    for s in 1 2 3: drive.py 4 ../../../build/p6_g2_accel_xy_s341/x_amp1.0_s$s $s x 10 1.0   (seed 1 is flown)
    drive.py 4 ../../../build/p6_g2_accel_xy_s341/x_amp2.0_s1 1 x 10 2.0
    y cells: same with axis y. Score each with --axis x|y and the matching disturbance.csv.

## Set S342

Binary sha256 356c9d3af3513d9594c855f37811313f9f7551f9a00f77d412a764c9f87373d2 (checked before the first flight).
Fly and score used the README commands unchanged except axis/seed/amp; all 6 flights rc=0, all scores rc=1 (PASS=no on every cell, expected: PM < 45).
Raw: build/p6_g2_accel_xy_s341/<cell>/ (z.ulg, score_<cell>.json/.md). Amp check: x amp 2.0 peak fy 4.0 N (amp 1.0: 2.0 N); y cells peak fx 2.0 N.
PID reference cell (x amp 1.0 seed 1, stock mode) NOT flown: the README does not say how to select stock mode with drive.py (its only arguments are speed, out, seed, axis, Tp, amp).

| cell | valid/invalid | GM dB | PM deg | DM ms | crossover Hz | invalid reason |
|---|---|---|---|---|---|---|
| INDI x amp1.0 seed2 | valid | 7.75 | 31.78 | 217.7 | 0.41 | - |
| INDI x amp1.0 seed3 | invalid | 7.76 | 32.15 | 224.5 | 0.40 | fewer than 2 coherent lines per side of crossover (1 below, 8 above); scorer says re-fly, not a failure |
| INDI y amp1.0 seed1 | invalid | 7.76 | 33.97 | 237.5 | 0.40 | same as above (1 below, 8 above) |
| INDI y amp1.0 seed2 | invalid | 7.73 | 33.35 | 234.3 | 0.40 | same as above (1 below, 8 above) |
| INDI y amp1.0 seed3 | valid | 7.81 | 33.57 | 230.0 | 0.41 | - |
| INDI x amp2.0 seed1 | valid | 8.15 | 30.49 | 215.5 | 0.39 | - |
| PID x amp1.0 seed1 (stock) | not flown | - | - | - | - | README has no stock-mode driver call |
