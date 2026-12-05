# S318 G2.ACCEL z re-fly on the hover-thrust-fixed binary

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
sha256 57625a30ac26d5b8afd7c777c31912c1948e337b46f10fd05ff7ff685fd0e5fa (not rebuilt; mtime 04:29, hashed at the start of this run and again before scoring, unchanged)

## Commands

Fly (seed N = 1, 2, 3, one at a time; seed 1 flown earlier with the same arguments as in run.json, seeds 2 and 3 flown in this run):

    indi_flight/bench/run_wt_control.sh -n s318_g2_sN -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g2_accel_z_s318/drive.py 4 seedN N z 10 1.0

Score:

    indi_flight/bench/run_wt_control.sh -n s318_g2_scN -t 600 -- python3 indi_flight/bench/g2_accel_cell.py indi_flight/results/p6_g2_accel_z_s318/seedN/z.ulg --axis z --Tp 10 --dist-csv indi_flight/results/p6_g2_accel_z_s318/seedN/disturbance.csv --mass 0.61 --out-json indi_flight/results/p6_g2_accel_z_s318/score_seedN.json --out-md indi_flight/results/p6_g2_accel_z_s318/score_seedN.md

All three flights completed (rc=0, disarmed OK). Seed 2 was wiped (partial run from a cut attempt) and re-flown. Scorer exit code was 1 on all three; the md output is a normal verdict (INVALID), no traceback in the logs.

## Per-seed results (z axis)

| seed | verdict | valid | PASS | GM dB (plateau) | PM deg | DM ms (min) | crossover Hz | c->a \|T\| peak | coherence min kept | validity flags (as printed) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | INVALID | False | no | 16.54 (16.17) | 60.49 | 244.5 (2.5) | 0.69 | 1.04 | 0.824 | coherence < 0.9 within one decade of crossover (re-fly, not a failure); cross-check -c/a vs F breached: 2.02 dB / 32.6 deg (tol 1.5 dB / 10 deg) |
| 2 | INVALID | False | no | 16.47 (16.15) | 60.08 | 248.7 (2.5) | 0.67 | 1.04 | 0.941 | coherence < 0.9 within one decade of crossover (re-fly, not a failure) |
| 3 | INVALID | False | no | 16.49 (16.15) | 58.98 | 243.5 (2.5) | 0.67 | 1.04 | 0.964 | coherence < 0.9 within one decade of crossover (re-fly, not a failure); cross-check -c/a vs F breached: 3.23 dB / 7.1 deg (tol 1.5 dB / 10 deg) |

Margins are the scorer's values from score_seedN.json. The per-check flags (gm, pm, dm) are all True in each JSON, but the cell is invalid, so no seed passes. The c->a \|T\| peak is read from the JSON field T_peak (the scorer's T_PEAK_MAX check of 1.25 is not flagged on any seed).

## Comparison with S317 (old binary 17c0d962, MC_INDI_THR_HOV 0.5 per the brief)

- S317: no gain crossover on any seed (GM/PM/DM NaN), c->a peak 4.49 / 4.77 / 4.66, all INVALID.
- S318: gain crossover at 0.67-0.69 Hz on all seeds, GM about 16.5 dB, PM 59-60 deg, DM about 245 ms, c->a peak 1.04 on all seeds (below the 1.25 limit).
- Still not a pass: coherence below 0.9 near crossover is flagged as a re-fly, and the -c/a vs F cross-check breaks on seeds 1 and 3.

## Notes

- Raw .ulg/.log files stay untracked (gitignored).
- The scorer's md output repeats the verdict table twice; the content is identical.
- Not verified: the MC_INDI_THR_HOV value of the S317 run, which is taken from the brief and not checked against the S317 parameter files. The S317 README does not record a c->a peak field; the S317 values are quoted from its README.
