# P8.4.b/c INDI vs tuned PID comparison campaign

Finished 2026-12-11 (build/p84b/loop.log: DONE). All numbers below are copied from SUMMARY.md (mean over seeds; full min-max and extra metrics there, per-run values in SUMMARY.csv and m_<cell>_<stack>_s<seed>.json).

## What was flown
- Nominal (P8.4.b): lemniscate at 3 / 5 / 6 m/s peak (lem_slow, lem5, lem6), velocity step 0 -> 2 m/s (vstep), 10 m square with 90 deg corners (corner_sq).
- Disturbance (P8.4.c): steady wind 3 / 6 / 9 m/s with gusts to 4.5 / 7.5 / 10.5 on the 6 m/s lemniscate (wind3/6/9_o1lem), hover step gust to 18 m/s (gust_hover18), total mass x1.2 on the 5 m/s lemniscate (payload12_lem).
- 10 cells x 2 stacks (indi, tuned PID: bench/params/quad5in_pid_tuned.params) x seeds 1, 2, 3 = 60 runs. CAMPAIGN.txt lists 53 (seed 1 of 7 cells and lem_slow was flown earlier, same fly.sh); m_*.json holds all 60 plus one excluded old file (m_gust_hover_indi_s1.json, 9 m/s gust cell, not in CELLS.tsv).
- INDI gains from airframe 4040 defaults, no MC_INDI_* override. Frozen binary sha256 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 (D-FREEZE-8bd32ce9, results/p82f3_freeze/README.md).

## Reproduce
- One run: `indi_flight/results/p84b_campaign/fly.sh CELL SCENARIO SEED indi|pid [ENV=VAL ...]` (e.g. `fly.sh wind6_o1lem o1_lemniscate 1 indi WIND_STEADY=6 WIND_PEAK=7.5`); env per cell in CELLS.tsv.
- Campaign: each line of CAMPAIGN.txt is one fly.sh call (build/p84b/loop.sh runner, binary at /tmp/indi_pr_control/build/px4_sitl_indi).
- Tables: `/usr/bin/python3 summarize.py .` writes SUMMARY.md, SUMMARY.csv, summary.png.

## Nominal (mean of 3 seeds; INDI / PID; lengths in m)
| cell | h_rms | h_max | z_rms | tilt_max deg |
|---|---|---|---|---|
| lem_slow | 0.107 / 0.326 | 0.193 / 0.518 | 0.0387 / 0.0408 | 17.1 / 15.8 |
| lem5 | 0.187 / 0.411 | 0.324 / 0.675 | 0.0459 / 0.0351 | 38.6 / 35.0 |
| lem6 | 0.223 / 0.506 | 0.373 / 0.850 | 0.0329 / 0.0397 | 43.1 / 39.0 |
| corner_sq | 0.269 / 0.592 | 0.453 / 0.887 | 0.0489 / 0.0535 | 35.9 / 32.0 |

vstep (INDI / PID): vx_err_rms 0.553 / 0.534 m/s; rise 10-90 0.417 / 1.15 s; overshoot 5.37 / 2.70 %; settle 0.963 / 4.80 s; z_absmax 12.0 / 4.45 cm; tilt_max 27.6 / 30.9 deg.

## Disturbance (mean of 3 seeds; INDI / PID)
| cell | h_rms | h_max | z_rms | tilt_max deg |
|---|---|---|---|---|
| wind3_o1lem | 0.226 / 0.550 | 0.385 / 0.900 | 0.0341 / 0.0365 | 43.2 / 38.4 |
| wind6_o1lem | 0.240 / 0.581 | 0.414 / 0.873 | 0.0510 / 0.0454 | 42.8 / 37.9 |
| wind9_o1lem | 0.254 / 0.643 | 0.444 / 0.965 | 0.0630 / 0.0604 | 44.0 / 39.6 |
| payload12_lem | 0.239 / 0.396 | 0.410 / 0.678 | 0.0406 / 0.0483 | 39.4 / 35.1 |

gust_hover18 (INDI / PID): dh_max 0.269 / 0.360 m; dh_before_gust_max 0.0716 / 0.0618 m; time of dh_max after gust 0.796 / 1.00 s; last time above 0.3 m after gust 0 / 1.40 s; tilt_max 29.9 / 17.6 deg.

## Where tuned PID matches or beats INDI (means)
- Horizontal h_rms and h_max: INDI lower in every lemniscate, corner and wind cell (about 0.4-0.6 of PID); no cell where PID is lower.
- z_rms: PID lower in lem5 (0.0351 vs 0.0459) and wind6_o1lem (0.0454 vs 0.0510); wind9_o1lem within seed range (0.0604 vs 0.0630); lem_slow, wind3 and others differ by less than the seed spread.
- z_max: PID lower in lem5 (0.0657 vs 0.0832) and wind6 (0.0865 vs 0.0946).
- vstep: PID lower vx_err_rms (0.534 vs 0.553, ranges nearly touch), lower overshoot (2.70 vs 5.37 %), lower z_absmax (4.45 vs 12.0 cm). INDI faster rise and settle.
- gust_hover18: PID lower dh_before_gust_max (0.0618 vs 0.0716, seed ranges overlap) and lower tilt_max (17.6 vs 29.9 deg).
- tilt_max: PID lower in all lemniscate/corner/wind/payload cells (3-5 deg).

## Unverified / anomalies
- run.json and m_*.json do not record a binary sha; the binary at /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 hashes to the frozen 7dd93a74...0f06 today, so per-run sha is not checked.
- No failed run: all 60 run.json have exit_status ok; loop.log has no non-ok line; no NaN in metrics.
- CAMPAIGN.txt (53 lines) is not the full 60 runs, see above.
- Z metrics have wide seed spread (e.g. lem6 INDI z_rms 0.0158-0.0586), so z differences between stacks are mostly inside it.
- Winds in these cells are SITL harness values (steady 3/6/9, gust peak 4.5/7.5/10.5); wind9 saturation was unknown when the cell was defined.
