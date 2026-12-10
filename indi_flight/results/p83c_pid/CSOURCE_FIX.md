# CSOURCE_FIX: response to CSOURCE_KEY2.md (g2_accel_cell.py `--c-source pid`)

2026-12-10. Bench-only change, no flight, INDI path untouched.

## What changed (bench/g2_accel_cell.py; outer_law :209-219, pid_gains :223, pid_saturation_share :232-251, call in run_validity :270-275; tests test_g2_accel_cell.py :449-510)
- MAJOR 1 (saturation check): `pid_saturation_share()` (new) + call in the `pid` branch of `run_validity()`. Signal: `vehicle_local_position_setpoint.thrust[3]`
  against `.acceleration[3]`. Unsaturated, PositionControl gives thrust = (acc - g e_z) hover / g, so |thrust| / |acc - g e_z| is constant;
  tilt limit, thrust min/max and xy margin break it (hover-thrust-free form of the ARW condition, PositionControl.cpp:195-201, covers z as well).
  A sample deviating more than `SAT_THR_REL` = 0.02 from the whole-log median (non-finite counts as saturated) is saturated; share over the
  scored window must be <= `SAT_SHARE_MAX` (0.01, same limit as the INDI check). Missing thrust/acceleration/stream or no sample in the window
  -> run flag "saturation not checkable" (cell INVALID, never silently valid). The whole-log median is the reference so a window that is saturated
  throughout cannot set its own reference. Not added: the `setpoint_hold` analogue (key 2 called it optional parity; nav_state 14 held is checked).
- MINOR 2 (`outer_law`): `MPC_VELD_LP <= 0` is the stock "unfiltered D" (MulticopterPositionControl.cpp:117-121, alpha = 1), so the D term is `kd` (no NaN);
  NaN in ki/kd/fd raises SystemExit.
- Refactor for testability: the PID gain mapping moved from `main()` into `pid_gains(params, ax)` (same params, same order kp, kv, ki, kd, fd).
- Limits and thresholds unchanged (SAT_SHARE_MAX, tolerances, PM/GM/DM).

## Verification
- Before: 18/18. After: 22/22 (new: test_pid_saturation_check, test_pid_gain_mapping, test_pid_integral_term_is_scored, test_outer_law_veld_lp_guard;
  test_pid_c_source_log_paths fixture gained a vehicle_local_position_setpoint stream). Output of the 18 old tests identical (diff of the printed lines).
- Real log build/p83c_pid/bp_x_s1/z.ulg, `--axis x --Tp 20 --mass 0.61 --c-source pid`: markdown output byte-identical before/after (PM 44.10, GM 19.13,
  valid False only for the unchanged "fewer than 2 coherent lines" rule). Saturation check on the window 79..182 s: max relative deviation 0.13 % (limit 2 %), share 0.
- Break-checks (one mutation, test run, restore; file restored and `cmp`-identical, 22/22 after):
  (a) I term dropped in outer_law (`kv + 0*ki/s`): test_pid_integral_term_is_scored FAILS (xcheck 2.68 dB / 48 deg). Detected.
  (b) xy/z swapped in pid_gains: test_pid_gain_mapping FAILS. Detected.
  (c) saturation check skipped (`sat = 0.0`): test_pid_saturation_check FAILS. Detected.

## Unverified / not done
- The 2 % tolerance and whole-log median were checked on one real PID log (clean) and synthetic streams only; no real saturated PID log was scored.
  A hover-thrust estimate that drifts > 2 % inside a window would be counted as saturation (conservative: INVALID, not a false pass).
- MINOR 3 (MPC_VEL_LP / notch not modelled or required to be off) and the self-test-gap remark that the synthetic PID sim shares its law with
  `outer_law` (internal consistency only; the C++ agreement is by reading) are not addressed. MPC_VELD_LP above Nyquist (stock also falls back to unfiltered) is not modelled.
