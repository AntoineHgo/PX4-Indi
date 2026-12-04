# P6.G2.RATE / P6.G2.ATT reuse check (S310, read-only, nothing run)

## Verdict: rows 1, 2, 6 cannot be scored from existing data. Cells must be flown (rate), row 2 is merged away.

## 1. Amended test (design/pr_review/MODE_GATE_AMENDMENTS.md G2)
- Row 1 rate roll/pitch/yaw: same multisine and thresholds (GM >= 6 dB, PM >= 45 deg, DM as GATES.md G2), no injection code. d = sim physical torque disturbance (G1.5 injector, within 1 step), c = module torque setpoint from `indi_control_status`, L = -c/(c+d). Flown in INDI after stock take-off, 10 s settle after entry. Valid only with `indi_control_status` fault 0 and `nav_state` = INDI for the whole window; u = c+d from the logged torque.
- Row 2 attitude: AMEND, no separate cell. Measured "with the rate-row method at the acceleration input (G2 outer row)". So row 2 = the accel-input cells, not a new flight.
- Row 6 configs 800/400 Hz pass, 267 reported (KEEP). Second key, plateau GM, hole reporter KEEP.
- Both keys (key 1 production scorer, key 2 independent re-derivation) are required per project rule.

## 2. Existing logs on the new firmware (mc_indi_control)
- Only acceleration-input z cells exist: results/p6_g2_accel_pretest_s296, p6_g2_accel_s297 (seed1, seed2), p6_g2_accel_amp_s299 (amp 0.25/0.5/1.0). Binary /tmp/indi_pr_control/build/px4_sitl_indi (pr/indi-control, tip e544a526e2 now; the build sha is not in run.json, which holds only axis/Tp/amp/seed). z.ulg/run dirs are on disk, untracked. They are FAILED/INVALID for the accel row (Q42 B) and carry no torque excitation.
- NO flown torque-input (rate) cell exists on the new firmware. The "24 rate cells" in route_check 3e are the old v1 cells (results/g2_rate_batch_s99, g2_rate_pretest_s99 and later freeze cells), flown with `MC_INDI_INJ_AX/PT` injection in the old indi_rate_m3a module. That code is not in mc_indi_control (amendments: "Injection code is gone"), and the logs lack indi_control_status. They are history and do not score the new mode. The "6 attitude cells" (old results/g2_* ax3 yaw-att) likewise measured the old INJ_PT 1 attitude break.

## 3. Scorer status
- bench/g2_rate_model_s165.py is a model comparison reading old margins.txt from v1 dirs (roll|pitch|yaw 400|800 s1/s2); no ULog scorer for c = torque_measured + torque_increment (fields exist in IndiControlStatus) and d from the sim wrench exists. The rate-row ULog scorer would be new (adapt bench/g2_accel_cell.py: windowing, T_est, margins, cross-check; its key 2 twin g2_key2_outer_s164.py).
- bench/disturbance.py has torque_steps (steps) and force_multisine (force only, no torque). Missing: a torque multisine profile (body roll/pitch/yaw) - small edit modelled on force_multisine, with disturbance.csv as the d record.
- Also unverified: whether the torque_increment logging rate (~100 Hz status) suffices at 800/400 Hz loops; accel cell notes c at 89-100 Hz, so the band must stay <= ~11 Hz, but the rate loop crossover is ~4 Hz (old v1) so it may fit. Rate-hz 400 needs the loop-rate parameter on the new module (not checked).

## 4. Score command
None: no complete cell.

## 5. Flight list if flown (estimate, not verified)
- Needs first: torque_multisine profile + rate-cell ULog scorer for key 1 and key 2 (code, no flight).
- Cells: 3 axes x 2 rates (800, 400) x 2 seeds = 12 flights (267 Hz reported: +3 axes x 1 seed = 3). Row 2 needs no extra flights once accel xy/z cells exist (accel row is FAILED as written for z, xy not flown).
- Harness per cell, patterned on s297: `indi_flight/bench/run_wt_control.sh -n <name> -t 900 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 <driver.py> 4 <run> <seed> <axis> <Tp> <amp>` (new driver; speed 4), then the scorer via run_wt_control.sh.
- Wall: old v1 rate cell about 1 min wall at speed 4 (RETEST_PLAN); an accel cell here is longer (50 s multisine + take-off/settle), assume 3-4 min incl. scoring: 12 flights ~ 45 min serial, 15 ~ 1 h.
