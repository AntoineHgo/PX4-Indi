# S318 probe: MC_INDI_THR_HOV 0.137 on the s317 binary (A-68 hypothesis), 1 flight, seed 1, z cell

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 17c0d96214ca478329ded408ed5261c25f29adfb906bc659dd1612ce7022385e (matches s317).
drive.py = s317 drive.py with one change: "MC_INDI_THR_HOV": 0.137 added to the PX4_PARAM_* env overrides (applied at px4 start, before INDI mode entry). No firmware or bench edit.

## Commands
Fly: indi_flight/bench/run_wt_control.sh -n s318_thrhov -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_thrhov_probe_s318/drive.py 4 seed1 1 z 10 1.0   (rc=0, disarmed OK)
Score: indi_flight/bench/run_wt_control.sh -n s318_thrhov_sc -t 600 -- python3 indi_flight/bench/g2_accel_cell.py .../seed1/z.ulg --axis z --Tp 10 --dist-csv .../seed1/disturbance.csv --mass 0.61 --out-json .../score_seed1.json --out-md .../score_seed1.md   (exit 1 = not PASS/valid)
Analysis: python3 an_probe.py (reuses ../p6_g2_accel_z_s317/an_s317.py helpers; output an_probe.out)

## Param read-back (.ulg)
MC_INDI_THR_HOV = 0.137 (0.13699999), MPC_THR_HOVER 0.137, MC_INDI_THR_MIN 0.05. px4.log: "MC_INDI_THR_HOV: curr: 0.5000 -> new: 0.1370".

## Results (a(z) rms 8-12 Hz, pre-window t0-30..t0-2, INDI active, no injection)
| run | THR_HOV | rms 8-12 Hz | min thrust_measured (pre / window) | min mean motor cmd | |T(8 Hz)| |
|---|---|---|---|---|---|
| s297 seed1 (old bin) | 0.5 | 0.228 | 0.126 / 0.120 | 0.120 (floor 0.12) | 1.40 |
| s317 seed1 | 0.5 | 1.172 | 0.081 / 0.066 | 0.050 (at floor) | 4.21 |
| probe | 0.137 | 0.001 | 0.137 / 0.093 | 0.136 pre, 0.087 window | 0.67 |
Probe never touches the 0.05 floor (min motor 0.087 in window; 0 % of samples <= 0.052).

## Scorer (probe)
Crossover 0.70 Hz, PM 61.97 deg, GM 16.51 dB (plateau GM 16.18), DM 244.5 ms, c->a peak (T_peak) 1.04 (limit 1.25), no flag for peak or missing crossover. Coherence min kept 0.945, median 0.9995; xcheck 1.43 dB / 6.4 deg (within 1.5 / 10). Verdict valid=False only because of the flag "coherence < 0.9 within one decade of crossover 0.70 Hz: re-fly, not a failure" (some excited bin, min over all bins 0.021, is below 0.9). |T| falls monotonically above 1.2 Hz (0.48 at 5.5 Hz, 0.67 at 8 Hz).

## Conclusion
Hypothesis confirmed: with MC_INDI_THR_HOV = 0.137 the 8.6 Hz oscillation disappears (pre-window 8-12 Hz rms 1.17 -> 0.001, below s297 0.23) and T(8 Hz) 4.21 -> 0.67 (< 1.25); one seed only, one coherence re-fly flag remains.
