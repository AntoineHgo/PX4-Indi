# P12 re-fly params audit (flown vs shipped, freeze 95a59131)

Check: `g7_defaults_diff.py --flown-ulg <ulg> --allow MC_INDI_EN --flown-only`, run in the docker wrapper
(`run_wt.sh` with `/tmp/indi_pr_control` mounted). Shipped = airframe 4040 set-default, else yaml default.
MC_INDI_EN is the allowed probe override in every set. Read-only audit: no flights, no other files changed.

| set | params source (runner -> driver) | ulg checked | mismatches |
|---|---|---|---|
| r6 | `loop.sh:20` strips K_R/K_P/K_Y/ACT_TC/POS_TB from `p6_g5_7_s327/params.params` into `build/p12_r6/g57_params.params`, passed as `--params` (`loop.sh:47`) | `build/p12_r6/g57_s1.ulg` | **STALE**: MC_INDI_ERPM_DLY 1.0 (shipped 0.0015), MC_INDI_POS_DLY 1.0 (shipped 0.01) |
| g2g4 | no params file; drivers set MC_INDI_EN, W_MAX, etc. in code (`p6_g2_accel_z_s318/drive.py`, `p82f2_confirm/drive_bp.py`, `p6_g2_rate_s329/drive.py`, `p6_g2_step_yaw_s343/step_drive.py`, `p6_g4_pretest_s319/drive.py`); airframe 4040 for the rest | `build/p12_g2g4/indi_g4_hover_typical_s3/flight.ulg` | clean (only MC_INDI_EN, allowed) |
| step_rp | no params file; `indi_flight/results/p91_step_rp_shaped/step_drive.py` sets params in code (`loop.sh:23`) | `build/p12_step/step_roll_j4_s1/flight.ulg` | clean (only MC_INDI_EN, allowed) |
| g5 | no params file; drivers `build/p12_g5/drive_shaped.py` (copy of `build/p85/drive_shaped.py`), `p84b_campaign/drive.py`, `p85_plan/drive_g53h.py`, `p6_g5_5_s311/drive.py` set params in code (`loop.sh:16-40`) | `build/p12_g5/indi_g52_s2/flight.ulg` | clean (only MC_INDI_EN, allowed) |
| g3 | `g3p6_run.py` (nominal = airframe 4040 set-default, base file `g3p6_base.params`) plus per-draw LHS overrides (`loop.sh:21`) | draw 0: `build/p12_b150/run_000_lhs.ulg.zst` (decompressed to /tmp); draw 149: `build/p12_b150/run_149_corner_C6.ulg` | G1_P/G1_R/G1_Y and ACT_TC differ from shipped on both draws, as requested by the draw (see below); no ERPM_DLY/POS_DLY mismatch |

G3 detail: draw 0 requested G1_R 1336.8, G1_P 1770.7, G1_Y 292.9, ACT_TC 0.065501; draw 149 requested G1_R 1647.2,
G1_P 1781.6, G1_Y 186.2, ACT_TC 0.066427. The flown values match these exactly (run.json `params_requested`).
These are deliberate per-draw physical perturbations, not stale values and not 4040 values. They are class (ii) in the
checker's terms. Neither G3 draw has ERPM_DLY or POS_DLY mismatches, so the delay params are at the shipped defaults.

Notes: the 4040 values (G1_*, K_P/K_R/K_Y 8.5, W_MAX 2700, ACT_TC 0.033) match the 4040 airframe on all clean sets.
The checker's "18 class (i)" count is the static table against the validated params file (`g7_defaults_diff.py` without
`--flown-ulg`), not the flown check. The flown check counts only flown-vs-shipped mismatches.
