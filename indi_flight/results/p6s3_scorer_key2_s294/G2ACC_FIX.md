# G2 acceleration scorer fix (D-G2ACC-EST), verification record

Files: `indi_flight/bench/g2_accel_cell.py`, `indi_flight/bench/tests/test_g2_accel_cell.py` (uncommitted, no commit made).
Run tests: `python3 indi_flight/bench/tests/test_g2_accel_cell.py` (own runner, pytest is not installed). Result: 13/13 PASS (~15 s).
Break-check: `python3 indi_flight/results/p6s3_scorer_key2_s294/break_check.py` -> `break_check_output.txt`:
9 baselines PASS, 22/22 mutations make their named test FAIL, "break-check: OK".

## Finding -> change -> covering test
| Finding | Change in g2_accel_cell.py | Test |
|---|---|---|
| B1 wrong loop structure | `loop_gain`: L = -c(a-d)/(a(c-d)) from G_cd, G_ad; a from `vehicle_acceleration` rotated by `vehicle_attitude`, measurement filter (IMU_ACCEL_CUTOFF) divided out; cross-check -c/a vs analytic F(kp,kv) per bin <= 3 Hz (1.5 dB / 10 deg), breach or missing gains = INVALID | `test_structure_B_known_margins` (4 plants, 2 seeds, noise, first-order filter on a): PM within 0.3 deg, GM within 0.5 dB (asserted: 0.5 deg, 1 dB, 5 % DM); `test_old_key1_formula_would_fail`; `test_crosscheck_breach_is_invalid` |
| B2 no crossover = pass | no gain crossover -> INVALID; no phase crossover -> GM only as "> X dB", needs X >= 6 dB and PM/DM, else INVALID; |T| = |(G_ad-1)/(G_cd-1)| > 1.25 -> INVALID (catches mass x0.5, sign flip) | `test_no_gain_crossover_is_invalid`, `test_no_phase_crossover_rule` (hardened here), `test_wrong_mass_or_force_scale_not_pass` |
| M1 periods | NP < 3 -> SystemExit in `score_cell` and CLI | `test_fewer_than_three_periods_refused` |
| M2 run validity | `run_validity()`: mode_active, setpoint_hold, allocator_valid, saturated/thrust_unachieved share <= 1 %, rpm stale/frozen masks, landed, missing topics = failure; flags make the run INVALID; periodicity residual > 0.05 invalidates | `test_run_validity_conditions`, `test_run_flags_and_periodicity_make_invalid` (hardened here) |
| m1 clock-offset double count | `--clock-offset` removed | not tested (removal) |
| m2 auto falls back to recon | `--c-source` default `status`, `auto` removed | `test_status_field_absent_refused` |
| m5 gt_acceleration plausibility | removed | n/a |
| m6 Tp default | `--Tp` required, `score_cell` refuses None | covered by signature, not a dedicated test |
| m3 time base, m4 Q13 plateau | NOT addressed (see below) | none |

Synthetic structure-B requirement (0.5 deg / 1 dB): met. Worst deviation in the 8 runs: PM 0.28 deg (z, inner 5 Hz, seed 2), GM/plateau GM 0.45 dB (z, inner 20 Hz), DM < 1 %.
Field names used by `run_validity` match `msg/IndiControlStatus.msg` at 9d52af48d5 (checked via git show).

## Tests changed in this pass (break-check found 4 weak ones)
- `test_no_phase_crossover_rule`: now asserts the "GM not established" flag and `checks["gm"]` False for the X < 6 case (the high-gain run was
  invalid through the cross-check anyway, so two mutations survived).
- `test_run_flags_and_periodicity_make_invalid`: added Tp wrong by 4 ms (only the periodicity flag fires) and 2 ms (valid).
- `test_accel_pipeline_rotation_and_filter`: added phase check (-45 deg order 1, -90 deg order 2); magnitudes alone were equal.
- `test_fewer_than_three_periods_refused`: removed a vacuous `or True`.

## key2_synth.py / key2_refusals.py (not edited)
Both rely on the old API (`score_cell(t_c, c, t_d, d, Tp=..)` without `t_a`, `a_axis`, gains) and CRASH with
`TypeError: score_cell() missing 2 required positional arguments`. Outputs: `key2_synth_output_fix.txt` (traceback),
`key2_refusals_output_fix.txt` (R0-R12 all CRASH, Q13 line only). Not adapted; they need an `a` signal and gains by the key-2 reviewer.
Note: `key2_refusals.py` overwrites its own `key2_refusals_output.txt` on every run; I restored the original with `git checkout`.

## Unverified / limits
- Force scale x2 (mass too small by 2) is NOT detected: c = -F a closes identically for any d scale, so the cross-check cannot see it
  (printed in `test_wrong_mass_or_force_scale_not_pass`: valid, PM 69.4 vs true 63.9). Mass must come from disturbance.log.
- Cross-check on synthetic high-gain loops (kv 20-40, inner 20 Hz) breaches 1.5 dB / 10 deg (up to 2.3 dB / 28 deg at bins <= 3 Hz) although
  the data are structure B; cause not investigated. Fine at the default-like gains tested (kv 2.4-4); flight gains above that may give false INVALID.
- Real-log path (`read_ulog`, `main`, `vehicle_acceleration` rotation on a real ULog, `vehicle_land_detected` semantics) not run on a log; only
  synthetic dicts. Sim-hole leave-out, injected-d == generator, two-amplitude linearity stay outside the scorer (stated in `run_validity` docstring).
- m3: no check of csv `t_a` against trigger onset / time base; a 50 ms shift of c is only partly covered by the 10 deg cross-check phase tolerance.
- m4: Q13 A plateau rule inherited unchanged from `g2_key2_outer_s164.margins`.
- Measurement filter assumed 2nd-order Butterworth at IMU_ACCEL_CUTOFF in `main`; unit tests use a first-order filter, order-2 only via the response check.

## F1 fix (mass variant)
- Change: `flown_mass_check()` in `bench/g2_accel_cell.py`, called in `main()`. It reads `run.json` `model_variant.scale.mass`
  (written by run_scenario.py) and the base mass of `disturbance.log`. A mass scale off 1 by more than 1 %, a used mass
  (`--mass` or log) off the flown mass by more than 1 %, or a missing or unreadable run.json or log mass makes every axis
  `valid=False, pass=False` with the reason in flags and `out["mass_invalid"]`. Nothing is rescaled. Nominal runs are unchanged.
- Tests: new `test_flown_mass_guard` (nominal, no variant, other variant key -> None; mass=1.3, mass=1.3 with 1.95 kg,
  `--mass` off by 17 %, run.json missing, log missing, log without mass -> INVALID).
- Break-check: guard conditions disabled on a scratchpad copy -> `test_flown_mass_guard` FAILS (as required).
- Results: test file 14/14 passed (13 before + 1); `break_check.py` prints "break-check: OK", unchanged.
