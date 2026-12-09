# P8.2.e3 training set, gain set B vs frozen baseline (S409, 2026-12-10)

Set B: MC_INDI_ROLL_P/PITCH_P 10, XY_P 0.6, XY_VP 2.4 (baseline 6.5/1.2/2.4). Binary: /tmp/indi_pr_control/build/px4_sitl_indi
(pr/indi-control 46dc60edf1, px4 sha c7a23bd98cd7). Flights build/p82e3_training/{lem,vstep,hover}_s{1,2}/flight.ulg.
Baseline: build/p6_refly_frozen_s337/indi_{o1_lemniscate,offb_vel_step}_s{1,2}.ulg. Scorer: track_metrics.py (m_*.json);
g55_check.py (g55_*.json, all INVALID only because indi_pos_status is not logged; RMS agree with track_metrics).

| cell | seed | set | h_rms | h_max | z_rms | z_max | tilt_max deg |
|---|---|---|---|---|---|---|---|
| lemniscate | 1 | B / base | 0.213 / 0.226 | 0.385 / 0.415 | 0.035 / 0.059 | 0.072 / 0.112 | 43.1 / 43.9 |
| lemniscate | 2 | B / base | 0.214 / 0.223 | 0.378 / 0.358 | 0.022 / 0.033 | 0.046 / 0.084 | 43.0 / 43.9 |
| hover 30 s | 1 | B / base | 0.040 / none | - | 0.066 / none | - | 0.4 |
| hover 30 s | 2 | B / base | 0.043 / none | - | 0.027 / none | - | 0.6 |

Hover h/z are RMS about the hold point (about the mean: xy 0.026/0.040, z 0.015/0.013). No hover baseline exists in
the frozen folder (only g4_hover wind runs, a different scenario), so hover is B-only.

| vel step 2 m/s | seed | set | rise 10-90 s | settle s | overshoot % | tilt_max | z excursion cm (up/down) |
|---|---|---|---|---|---|---|---|
| vstep | 1 | B / base | 0.431 / 0.412 | 0.93 / 0.49 | 5.96 / 3.36 | 28.5 / 26.5 | 1.3 / 8.9 vs 7.0 / -0.3 |
| vstep | 2 | B / base | 0.450 / 0.415 | 0.97 / 0.50 | 5.70 / 4.41 | 28.5 / 26.3 | 0.7 / 11.6 vs 6.0 / -0.1 |

Feed-forward check (diag/lem_s1_{B,base}.json, seed 1 lemniscate only; seed 2, vstep, hover not computed):
feedback/feed-forward RMS of the commanded accel: x 0.112 (B) vs 0.154 (base), y 0.087 vs 0.114; rms_fb x 0.29 vs 0.40,
y 0.43 vs 0.57 m/s2 against rms_ff 2.62 / 4.97. Feed-forward carries ~90 % of the demand on both sets.

Flags: plot.py is hard-coded to seed 1, so no seed-2 plots were made. No B vs base hover comparison. Single binary,
sim only, 2 seeds. Vel-step settle time is the B regression (about 2x slower, higher overshoot).
