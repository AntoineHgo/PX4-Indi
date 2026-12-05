# G2.RATE key 2: what exists and the gap (read-only analysis, nothing run)

## 1. What "key 2" means in the repo
- `p6_g2_rate_tool_s312/G2_RATE_KEY2.md` and `G2_RATE_KEY2_RECHECK.md` are independent CODE REVIEWS of key 1 (findings B1 inertia, M1 loop break). They are not a second metric recompute. The recheck checked inertia and signs by hand and ran the 17-test self-test. No per-cell key-2 number exists.
- The modules named "key2" in `bench/` are `g2_key2_outer_s164.py` (own `dft`, `frf`, `margins`) and `g2_plateau_key2_s175.py` (`analyse`: Q13 A gain margin). Both were written for the OUTER loop freeze (S163, fixed inputs under `results/g2_freeze_s160`, `g2_att_freeze_s162`, band 0.2..8 Hz, NP=5). Their CLIs take no run folder.

## 2. Independence from key 1
- NOT independent for margins. `g2_rate_cell.py` imports both (`import g2_key2_outer_s164 as K`, `import g2_plateau_key2_s175 as PK`) and calls `K.margins` (l.419) and `PK.analyse` (l.437). PM, DM, crossovers and GM therefore come from the SAME code in key 1; a "key 2" calling them would only re-run it.
- FRF: key 1 has its own (`ls_phasors`, `frf_rate`, `loop_gain`, joint least squares). `K.frf` is a different FRF (non-uniform DFT, L = -Gyd/Gxd, x = c+d, y = c; same convention, so L should agree). But `K.frf` hardcodes the bin range 0.15..8.5 per Tp and band FMIN/FMAX 0.2..8, NP=5. G2.RATE uses 1..60 Hz, np=3, so it cannot be used unmodified.
- Shared inputs either way: conversion chain (ulog read, d to body axis / (I G1), c = torque_measured). Reviewed by hand in S315, not recomputed by code.

## 3. Is there a command?
No. Confirmed: `grep` shows `K.margins` / `PK.analyse` only inside `g2_rate_cell.py`; S330 `SCORES_INVALID_RUN1.md` says the same. `g2_plateau_gm_s164.py` and `g2_rate_model_s165.py` are batch/freeze scripts for old cells (model cross-check, not a per-log scorer).
Key-1 command per cell (S329 pattern, only path changed; S330 raw logs are `build/g2_rate_s330/<axis>_<rate>_s<seed>/`, ulg named `z.ulg` there, S329 renamed it `flight.ulg`):
    indi_flight/bench/run_wt_control.sh -n s330_sc -t 600 -- python3 indi_flight/bench/g2_rate_cell.py build/g2_rate_s330/roll_800_s1 --axis roll --rate-hz 800 --out-json <out>.json

## Smallest change: NEW `indi_flight/bench/g2_rate_key2_cli.py` (~20 lines for the wrapper, plus the independent part below)
1. argparse: run folder, `--axis`, `--rate-hz`. Reuse key-1 LOADING only: `find_ulg/read_ulog`, `find_inertia`, `find_g1`, `load_disturbance`, `body_torque`, `measured_torque` (import `g2_rate_cell as R`), giving `t_c, c, t_d, d_norm`.
2. Call `K.frf(t, d_on_c_grid, x=c+d, y=c, Tp)` after setting `K.FMIN=1, K.FMAX=60, K.NP=3` and widening its `nb` range (needs a one-line change in `K.frf`, or a copy in the new file). Keep bins with coherence >= 0.8, form L, print PM/DM/crossovers/GM per cell and the diff against key-1 `metrics_*.json` (tolerance e.g. 0.5 deg PM, 0.2 dB GM).
3. This gives an independent FRF only. For independent margins the wrapper must also contain its own margin routine (log-f interpolation of |L| and unwrapped phase, crossings, PM, DM = PM/wc, GM per Q13 A plateau rule, about 40 more lines) instead of `K.margins` / `PK.analyse`. Without it the project rule (second independently written script) is not met for PM/GM/DM.

## Unverified
- Not run: no `K.frf` call with changed constants, so whether it works on 1..60 Hz data is untested.
- Whether the owner counts the S312/S315 code review plus shared margins as "key 2" is a policy question; I read the rule as needing a numeric recompute.
- The S330 flights (run 1) have 0 injection rows, so no valid cell exists to test a wrapper on today; S329 `roll800_s1` (in `build/g2_rate_s329/`) is the only valid reference (key 1: PM 43.37, GM 9.52 dB, DM 19.56 ms), and its folder presence was not checked.
