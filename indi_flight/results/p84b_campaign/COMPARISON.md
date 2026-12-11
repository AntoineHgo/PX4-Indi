# P8.4.d INDI vs tuned PID comparison

## Setup
- 10 cells x 2 stacks x seeds 1-3 = 60 runs (SITL, 5 in quad). Cells: lem_slow/lem5/lem6 (3/5/6 m/s peak), vstep, corner_sq, wind3/6/9_o1lem, gust_hover18, payload12_lem (CELLS.tsv).
- Same fly.sh, drive.py and setpoint stream for both stacks; only the controller differs.
- INDI: frozen set D-FREEZE-8bd32ce9, airframe 4040 defaults, binary sha256 7dd93a74...0f06 (checked on the binary today, not recorded per run).
- PID: tuned PID of P8.3 (bench/params/quad5in_pid_tuned.params, design/tuning/PID_TUNING_RESULTS.md): rate P 0.025, D 0.0009, att P 12, xy 0.8/3.0.
- Numbers are mean over 3 seeds [min-max] from SUMMARY.md; lengths in m. Source of every value: SUMMARY.csv, m_*.json.

![summary](summary.png)

Left: lemniscate peak tilt (no wind). Right: steady wind on the 6 m/s lemniscate. Dots are single seeds.

## Nominal (INDI / PID)
| cell | h_rms | h_max | z_rms | tilt_max deg |
|---|---|---|---|---|
| lem_slow | 0.107 [.103-.110] / 0.326 [.323-.328] | 0.193 / 0.518 | 0.0387 [.025-.062] / 0.0408 [.028-.066] | 17.1 / 15.8 |
| lem5 | 0.187 [.186-.189] / 0.411 [.409-.417] | 0.324 / 0.675 | 0.0459 [.025-.060] / 0.0351 [.033-.040] | 38.6 / 35.0 |
| lem6 | 0.223 [.222-.224] / 0.506 [.502-.514] | 0.373 / 0.850 | 0.0329 [.016-.059] / 0.0397 [.033-.047] | 43.1 / 39.0 |
| corner_sq | 0.269 [.264-.274] / 0.592 [.581-.606] | 0.453 / 0.887 | 0.0489 / 0.0535 | 35.9 / 32.0 |

vstep 0 -> 2 m/s (INDI / PID): rise 10-90 0.417 / 1.15 s; settle 0.963 / 4.80 s; overshoot 5.37 / 2.70 %; vx_err_rms 0.553 / 0.534 m/s; z_absmax 12.0 [8.7-15.2] / 4.45 [3.5-5.3] cm; tilt_max 27.6 / 30.9 deg.

## Disturbance (INDI / PID)
| cell | h_rms | h_max | z_rms | tilt_max deg |
|---|---|---|---|---|
| wind3_o1lem | 0.226 / 0.550 | 0.385 / 0.900 | 0.0341 / 0.0365 | 43.2 / 38.4 |
| wind6_o1lem | 0.240 / 0.581 | 0.414 / 0.873 | 0.0510 [.033-.080] / 0.0454 [.026-.062] | 42.8 / 37.9 |
| wind9_o1lem | 0.254 / 0.643 | 0.444 / 0.965 | 0.0630 / 0.0604 | 44.0 / 39.6 |
| payload12_lem | 0.239 / 0.396 | 0.410 / 0.678 | 0.0406 / 0.0483 | 39.4 / 35.1 |

gust_hover18 (INDI / PID): dh_max 0.269 / 0.360 m; time above 0.3 m after gust: none / until 1.40 s; dh before gust 0.0716 / 0.0618 m (ranges overlap); tilt_max 29.9 / 17.6 deg.

## What INDI brings
- Horizontal tracking: h_rms 0.33-0.60 of PID and h_max about 0.37-0.60 in every lemniscate, corner, wind and payload cell, 3-seed ranges never overlap. Ratio is 0.33 (lem_slow) to 0.45 (lem6); 0.60 with payload x1.2.
- The advantage holds with wind: INDI h_rms grows 0.223 -> 0.254 (0 -> 9 m/s), PID 0.506 -> 0.643. Absolute gap widens; the ratio stays near 0.4.
- Step response: rise and settle 2.7x and 5x faster. Gust hover: smaller peak excursion (0.269 vs 0.360) and back within 0.3 m immediately.
- Physical reading (not checked on a log): PID lag is the cause of the gap, per LEMNISCATE_GAP.md (110 ms delivered-acceleration lag vs 30 ms INDI, att 8 flight). Not re-measured on these runs.

## Where tuned PID matches or beats INDI
- z_rms and z_max: PID lower in lem5 (0.0351 vs 0.0459) and wind6 (0.0454 vs 0.0510), but INDI seed ranges contain the PID means; wind9, lem_slow, lem6, wind3, payload are inside the seed spread. Not a reliable difference with 3 seeds.
- vstep: PID overshoot 2.70 vs 5.37 %, z excursion 4.45 vs 12.0 cm (ranges do not overlap), vx_err_rms 0.534 vs 0.553 (nearly equal). INDI trades a faster step for more overshoot and more altitude coupling. Cause not checked on a log.
- tilt_max: PID 3-5 deg lower in all lemniscate, corner, wind and payload cells (ranges tight, difference real). Plausibly PID tracks less aggressively so it tilts less; not checked.
- gust_hover18 tilt_max 17.6 vs 29.9 deg: INDI tilts harder for the same gust. Consistent with its smaller excursion, but the tilt-vs-excursion trade is not checked on a log. Pre-gust hover error is equal within seed range (0.0716 vs 0.0618).
- lem_slow tilt is nearly equal (17.1 vs 15.8).

## Limits
- Simulation only (SITL, harness wind and gusts, seeds differ by sensor/wind noise), one airframe, 3 seeds; z metrics have wide seed spread.
- PID gains were designed from a linear model, but PID_TUNING_RESULTS.md uses lemniscate s1/s2 as its training set and the attitude P 8 -> 12 raise was motivated by the lemniscate lag; PID is therefore tuned on the same track family as lem5/lem6 (not held-out). Held-out seed 3 cells there (H1-H3) are lemniscate variants too. The PID z loop and outer I/D gains were not tuned.
- INDI cells follow its own freeze; wind9 saturation was unknown when defined. No per-run binary sha.
- Stock-gain PID was not part of this comparison.
