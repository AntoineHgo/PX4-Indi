# P8.2.e4a held-out scoring (gain set B vs old frozen gains)

Seed 3, held-out cells never used to pick gains. B = MC_INDI_ROLL_P/PITCH_P 10, XY_P 0.6, XY_VP 2.4; base = 6.5 / 1.2 / 2.4.
Metrics: track_metrics.py (sim ground truth vs analytic reference over the traj window), values in m_<cell>_<B|base>.json. Lengths in m, tilt in deg.
Raw logs: build/p82e4_heldout/<cell>/flight.ulg (h2 base: build/p6_refly_frozen_s337/indi_o2_circle_z_s3.ulg, the earlier frozen re-fly).
Cells: H1 traj_lemniscate, H2 o2_circle_z, H3 o1_lemniscate + 3 m/s wind (peak 4.5, gust, dir 0 deg).

| cell | gains | h_rms | h_max | z_rms | z_max | tilt_max |
|---|---|---|---|---|---|---|
| H1 | B    | 0.184 | 0.310 | 0.020 | 0.054 | 38.7 |
| H1 | base | 0.187 | 0.298 | 0.025 | 0.068 | 39.3 |
| H1 | B/base | 0.98 | 1.04 | 0.78 | 0.80 | 0.98 |
| H2 | B    | 0.230 | 0.312 | 0.070 | 0.118 | 33.0 |
| H2 | base | 0.227 | 0.295 | 0.042 | 0.087 | 33.4 |
| H2 | B/base | 1.01 | 1.06 | 1.69 | 1.35 | 0.99 |
| H3 | B    | 0.217 | 0.322 | 0.036 | 0.072 | 43.0 |
| H3 | base | 0.238 | 0.393 | 0.085 | 0.147 | 44.3 |
| H3 | B/base | 0.91 | 0.82 | 0.43 | 0.49 | 0.97 |

Reading: horizontal tracking is flat to slightly better with B (h_rms 0.91-1.01); no sign of horizontal overfitting. H2 z is worse with B (z_rms x1.69, 0.070 vs 0.042 m), the one regression; H1 and H3 z improve.

Checks
- All five runs: run.json exit_status "ok", error null, driver.log ends "disarmed ... OK".
- Gains applied: px4.log of B runs shows MC_INDI_ROLL_P 6.5->10 and MC_INDI_XY_P 1.2->0.6; base runs show no param change (defaults).
- Wind on H3 (both B and base): run.json has a "wind" block (steady 3, peak 4.5, onset at traj start 68.4 s); disturbance.csv has 23045 wrench updates, fx up to +0.41/+0.43 N (B/base), disturbance.log "trigger ... profile ended ... wrench cleared", vel_none_ticks 0. Not checked: the wind effect directly in the ulg velocity.

Unverified
- Binary sha is NOT in any run.json. fly.sh used /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control 46dc60edf1); its bin/px4 today has sha256 c7a23bd98cd7c4eeab770a8a2913fe698ff3011af6f28eae1ec802829f374548, mtime 2026-12-09 19:31, before the flights (2026-12-10 00:30 onward). Assumed unchanged, not proven.
- H2 base is a different campaign (p6 re-fly), so its binary/driver may differ from the other four; it is not a paired flight.
- One seed, one flight per cell: differences of a few percent are within unknown run-to-run noise.

## P8.2.e4b sensitivity on H1 (seed 3, set B, one gain at a time +-20 %)

Lengths in m, tilt in deg. Ratios are cell / H1 B. Source: m_<cell>.json (track_metrics.py).

| cell | changed gain and value | h_rms | h_max | z_rms | z_max | tilt_max | h_rms ratio | z_rms ratio |
|---|---|---|---|---|---|---|---|---|
| h1_B | B reference: ROLL/PITCH_P 10, XY_P 0.6, XY_VP 2.4 | 0.184 | 0.310 | 0.020 | 0.054 | 38.7 | 1.00 | 1.00 |
| h1_B_r2 | B repeat 2, same gains | 0.190 | 0.313 | 0.048 | 0.078 | 38.6 | 1.03 | 2.43 |
| h1_B_r3 | B repeat 3, same gains | 0.193 | 0.384 | 0.034 | 0.075 | 38.5 | 1.05 | 1.72 |
| s_attp08 | ROLL_P and PITCH_P 8 (B 10, -20 %) | 0.186 | 0.307 | 0.085 | 0.117 | 38.7 | 1.02 | 4.36 |
| s_attp12 | ROLL_P and PITCH_P 12 (B 10, +20 %) | 0.182 | 0.314 | 0.051 | 0.091 | 38.5 | 0.99 | 2.59 |
| s_xyp08 | XY_P 0.48 (-20 %) | 0.176 | 0.308 | 0.026 | 0.061 | 38.3 | 0.96 | 1.34 |
| s_xyp12 | XY_P 0.72 (+20 %) | 0.180 | 0.290 | 0.020 | 0.048 | 38.7 | 0.98 | 1.03 |
| s_xyvp08 | XY_VP 1.92 (-20 %) | 0.208 | 0.386 | 0.048 | 0.100 | 38.5 | 1.13 | 2.46 |
| s_xyvp12 | XY_VP 2.88 (+20 %) | 0.161 | 0.281 | 0.042 | 0.080 | 38.3 | 0.88 | 2.16 |

Spread of the three H1 B flights (min-max): h_rms 0.184-0.193 m, z_rms 0.020-0.048 m.

