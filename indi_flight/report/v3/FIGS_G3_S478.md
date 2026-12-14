# G3 B150 figures F01, F02, F03, F15 (S478)

Scripts: `bench/report_figs_v3/g3_cache.py` (npz cache under `build/figcache_g3/`, not in git), `g3_figs.py` (PDFs into `report/pdf_v3/figures/`),
`tests/test_g3_figs.py` (run `/usr/bin/python3 bench/report_figs_v3/tests/test_g3_figs.py`; break-checked once: swapping the linear interpolation for a ZOH fails it).

Method. Truth = `vehicle_local_position_groundtruth` (equals `sim_ground_truth` on the shared samples), 800 Hz. Setpoint = `trajectory_setpoint` position.
Window = the scored item-4 window of `bench/g3_checks.py`: run.json `g3_timeline` [main_start_us, main_end_us], the `traj` lemniscate segment (17.81 s on every draw), per stack from its own run.json.
Error = truth - setpoint (x north, y east), z = height error up-positive = -(z - z_rest) + z_sp as the scorer (z_rest = first-second median, 0.005 m here).
Draws 0-119 are `lhs`, 120-149 are `corner_C1..C6` (5 each); "150 draws per stack" = 120 + 30.

- Pairing check: file-name sets equal (150 = 150); for every index run_index, sampler_seed, master_seed, gz_seed, kind, scenario and the whole `draw_factors` dict are equal on both sides, stack labels differ. 0 mismatches. (Window start times differ by a few ms between stacks, as expected.)
- Setpoint rate: `trajectory_setpoint` is logged at 33.4 Hz (33.3-33.7 over draws in the window; 30 ms spacing), below 50 Hz, so it is interpolated linearly onto the truth stamps (flagged; no ZOH).
- Unscored draws (never dropped silently): 31 INDI draws have no scored window and are excluded from the paired statistics and curves, counted on every figure, drawn as x markers in F15. PID has 150/150 scored.
  - 28 early exit: "firmware left INDI mode on rpm telemetry fault (exit to stock)" before the traj segment (`items_not_reached` item 2-5): 8, 15, 25, 27, 33, 39, 40, 43, 48, 50, 56, 58, 61, 62, 66, 70, 79, 86, 87, 91, 98, 103, 117, 120, 124, 139, 140, 148.
  - 3 failed, wall timeout 30 s in phase `indi_entry`: 75, 76, 143.
  - All 29 draws with telemetry loss (`tel_loss.on`) are in the unscored 31 (the other 2 are wall timeouts). No draw is "diverged" (horizontal error > 5 m) on either stack.
  - Selection caveat: the paired set is the 119 INDI-survivors; PID medians on all 150 are the same to 3 digits (x 0.656, y 0.403, z 0.049, horizontal 0.783 m).
- F01 `g3_err_bands.pdf`: median and 5-95 % band across the 119 paired draws (common 0.05 s grid). PID error is a large lemniscate-phase oscillation (x about +-1 m, y about +-0.7 m); INDI x stays within about +-0.3 m; z errors are similar and small (|median| < 0.1 m) for both.
- F02 `g3_rms_axes.pdf`: median RMS per axis, INDI / PID [m]: x 0.164 / 0.655, y 0.185 / 0.402, z 0.045 / 0.049, horizontal 0.245 / 0.782 (IQR INDI 0.199-0.326, PID 0.747-0.821). Fraction of paired draws with INDI < PID: x 119/119, y 119/119, horizontal 119/119 (100 %), z 68/119 (57 %, no real gap in z).
- F03 `g3_err_ecdf.pdf`: pooled horizontal-error ECDF, INDI shifted far left of PID; PID horizontal error is not a tail effect (its whole distribution sits at 0.3-1.6 m); vertical |z| nearly identical for both (below about 0.25 m at the 1e-6 level, log tail panel).
- F15 `g3_rms_scatter.pdf`: per-draw horizontal RMS, INDI vs PID. No paired draw is on or above y = x (119/119 below); INDI RMS ranges 0.13-0.61 m (worst draws 100, 136, 137), PID 0.71-0.94 m. Motor-fault draws (23 paired): INDI median 0.314 vs PID 0.774 m; no-fault (96): 0.236 vs 0.785 m. Correlation of horizontal RMS with steady wind factor: INDI 0.04, PID 0.09 (no visible wind dependence). Hence "where the advantage vanishes" is not in RMS on scored draws; the INDI weakness in G3 is the 31 unscored draws (telemetry-loss exit / timeouts), not tracking.

Not verified: tracking error is vs `trajectory_setpoint` (the position setpoint at the position-controller output), the same reference the scorer uses; the PID's large x lag may partly be the stock position loop following a setpoint without feed-forward in the logged setpoint, which was not investigated. Figure layout was checked on 60 dpi PNGs only.
