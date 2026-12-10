# Key 2 of the PID c-source saturation fix (commit 82ad98bf4d)

Reviewer: independent second key, 2026-12-10. Code reviewed to the spec in CSOURCE_KEY2.md (MAJOR 1 saturation check, MINOR 2 VELD_LP, MINOR 4 test gaps). CSOURCE_FIX.md was not read. No flights, no docker, scorer not edited; mutations on copies under /tmp (k2_m_*), a Python port of the stock limiter chain in /tmp/k2_port.py.

## Verdict: AGREES. No BLOCKER, no MAJOR. Four MINOR (one false-flag case that errs on the invalid side, never on the pass side).

## Q1. Does pid_saturation_share() see the stock limiters?
Derivation (PositionControl.cpp:217-236): unsaturated and coupled, `thrust = (acc - g e_z) hover/g`, so |thrust| / |acc - g e_z| = hover/g, hover free. `getLocalPositionSetpoint` (:273) logs `_thr_sp` after `_velocityControl` (so after thrust min, tilt, thrust max, xy margin) and `_acc_sp` before any of them: the ratio is the right observable. I ported `_accelerationControl` + the limiting steps of `_velocityControl` and computed the relative ratio deviation (hover 0.137, MPC_THR_MIN 0.05 as in the log, MPC_TILTMAX_AIR 45 deg, MPC_THR_XY_MARGIN 0.3):
- tilt limit: 46 deg demand -1.8 %, 50 deg -9.1 %, 60 deg -29 %. Detected once the demand exceeds the limit by about 1.1 deg or more; no limiter that preserves the ratio (cos of the limited tilt divides the collective, so the ratio always moves).
- thrust min (MPC_THR_MIN 0.12, hover 0.137): az 1.5 -> +3.4 %, 2 -> +10 %. Detected.
- thrust max (0.2): az -6 -> -9.4 %. Detected.
- xy limiting (thrust-z priority / margin): +1.8 % .. +4.1 % over the first moments of limiting, growing with demand. Detected beyond about 2 %.
Everything below the 2 % band is missed by construction (a sub-2 % cut of the commanded thrust or about 1 deg of tilt); acceptable for a linearity validity gate, noted not blocking. Not covered (not in the spec): velocity limits in `_positionControl` (:132-137), the z integral clamp (:171), jerk/accel limits upstream.
Real log (build/p83c_pid/bp_x_s1/z.ulg): ratio within 0.23 % of its median in every 10 s window 34-190 s, share in the scored window 79-182 s = 0.0. HTE in that log drifts 0.5 % (0.1362-0.1369) inside 20 s windows, far inside 2 %; ground / idle samples (about 10 % of the log, thrust 0) do not move the median.

## Q2. INDI path unchanged
- Tests: 22/22 pass. The previous test file against the new module: 17/18, the single failure is `test_pid_c_source_log_paths`, which has no vehicle_local_position_setpoint stream and now (correctly) makes the PID cell invalid. All INDI tests pass.
- `outer_law` is bit-identical to the old one for INDI-type calls and for finite PID gains (np.array_equal on 4 argument sets); `run_validity` with pid=False returns the same strings on a status-only log. In `main`, the INDI gain expression is unchanged (g2_accel_cell.py:555) and `gk` is no longer overwritten for pid but is only used in the INDI branch (:545, :555).

## Q3. MPC_VELD_LP <= 0
Stock (MulticopterPositionControl.cpp:117-121): `!(veld_lp > 0 && setCutoffFreq ok)` -> alpha 1, derivative unfiltered. outer_law :217 returns `+ kd` unfiltered for fd <= 0 and raises SystemExit on NaN (:213-214). Matches. Stock also falls back to unfiltered when the cutoff is not achievable (>= Nyquist of the loop rate): not modelled (see MINOR 3).

## Q4. Do the new tests fail when the behaviour is broken? (copy, one mutation each; baseline 22/22)
| mutation | result |
|---|---|
| saturation comparison disabled (`elif False`) | FAIL test_pid_saturation_check |
| "not checkable" branch disabled | FAIL test_pid_saturation_check |
| SAT_THR_REL 0.02 -> 0.5 | FAIL test_pid_saturation_check |
| non-finite samples not counted | FAIL test_pid_saturation_check |
| median replaced by a fixed wrong reference | FAIL test_pid_saturation_check and test_pid_c_source_log_paths |
| I term dropped in outer_law | FAIL test_pid_integral_term_is_scored (2.68 dB / 48 deg) |
| z group uses xy gains (pid_gains) | FAIL test_pid_gain_mapping |
| xy group uses z gains | FAIL test_pid_gain_mapping |
| kp/kv swapped in pid_gains | FAIL test_pid_gain_mapping |
| NaN guard removed | FAIL test_outer_law_veld_lp_guard |
| fd <= 0 branch removed | FAIL test_outer_law_veld_lp_guard |
All detected.

## Findings

### MINOR 1: the ratio is not constant for the default MPC_ACC_DECOUPLE = 1 (false flags, conservative)
g2_accel_cell.py:232-238 and test lines 431-447 assume `thrust = (acc - g e_z) hover/g`, true only for coupled mode (PositionControl.cpp:220-222). Stock default is decoupled (MPC_ACC_DECOUPLE 1, limits_params.yaml:97-112, also forced at :575 on ground), where body_z ignores acc_z, and |thrust| = (hover/g)(g - az) sqrt(ax^2+ay^2+g^2)/g. Ratio deviation from hover/g: exactly 0 for xy-only or z-only acceleration, but -2.4 % at (ax, az) = (3, 2), +4.6 % at (5, -3), and 5.3 % of samples flagged for Gaussian acc with sigma 1.5 m/s^2 per axis, with no limiter acting. The cell then reads invalid (never a false pass). The scored log is not hit (max |acc| 1.96, deviation 0.2 %), and the xy-axis cells have small az. Fix before bigger amplitudes: model the decoupled formula (read MPC_ACC_DECOUPLE from the params) or normalise by it. The synthetic test (`_pid_sp`) uses the coupled law, so it cannot see this.

### MINOR 2: whole-log median reference
Line 250: the reference is the median over the whole log, not the window (the docstring at :235 says "window median", the constant's comment at :52 says whole-log: inconsistent wording). A legitimate hover-estimate step or drift above 2 % between log median and window, or a log that is mostly not flying with hover param != estimate (ground samples, e.g. MPC_THR_HOVER 0.5 vs 0.137), flags the whole window: invalid, never a false pass. The deliberate choice (a window median would hide a window that is mostly saturated) is sound; just document it. On this log the HTE drift is 0.5 %, no issue.

### MINOR 3: not modelled
Stock "cutoff not achievable -> unfiltered" for MPC_VELD_LP above loop Nyquist (MulticopterPositionControl.cpp:117-121); MPC_VEL_LP and notch (earlier MINOR 3, unchanged). Velocity-limit and integrator-clamp nonlinearities are outside the thrust ratio; the 3 Hz cross-check is their only guard.

### MINOR 4: test coverage
`pid_saturation_share` is tested only with the coupled synthetic law and a flat 20 % cut; no test feeds the stock chain (decoupled, tilt limit at the band edge). The main() wiring of pid_gains and of `pid` into run_validity is not exercised by a test (the gain mapping is tested on pid_gains directly, which main calls at :553). The sub-2 % blind zone is not documented in the docstring.
