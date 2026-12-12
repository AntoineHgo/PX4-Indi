# P9.1 G2.STEP_RP shaped step: driver and key 1 (2026-12-12)

Spec: indi_flight/GATES.md "Owner amendment 2026-12-12 G2.STEP_RP (post-result)" (D-OWNER-STEPRP-SHAPED). Nothing was flown.

## Freeze pin check
`indi_flight/results/p6_refly2/chain_freeze.sha256` pins `p6_g2_step_rp_s343/step_drive.py` (sha 6fbd5511...), `p6_g2_step_yaw_s343/step_drive.py`,
run_scenario.py, run_wt_control.sh, g7_defaults_diff.py, accel_z drive.py and the px4 binary. It does NOT pin `bench/g2_step_rp_accel.py`.
So the pinned driver was left untouched (sha re-checked equal) and the option lives in a copy: `p91_step_rp_shaped/step_drive.py`.
Firmware, run_scenario.py and the pinned scripts: untouched.

## Driver (p91_step_rp_shaped/step_drive.py, step_fly.sh)
- `--jerk J` (m/s^3, anywhere on the command line before the positional `speed name seed axis`). Absent: raw step. Dry-run of the schedule
  generation with the same arguments gives rows byte-identical to the pinned driver's (`1000000 pva 0...`, one step row, one release row).
- Shaped: x/y acceleration rows (z by position, x/y position and velocity NaN, as the raw step) at T_ON = 10 s on the 20 ms setpoint period
  (SETPOINT_PERIOD_US of the scenario player): a_k = J k 0.02 starting at 0 (row at T_ON is 0), last row at T_ON + a_sp/J carries the exact
  raw-step text (`-2.627684 0.000000` roll heading 90) so the last ramp sample equals a_sp; a grid row within 1 ms of the end would be dropped
  (not the case for J 4 or 8). Release row (zero velocity, zero acceleration) at ramp end + 1.5 s; brake/stop times shift with it.
  J = 4: 37 schedule lines, ramp end 10.656921 s, release 12.156921 s. J = 8: ramp end 10.328460 s.
- steps.json (shaped only) adds `jerk_m_s3`, `t_ramp_start_sched_s`, `t_ramp_end_sched_s`, `ramp_s`, `hold_after_ramp_s`, `n_ramp_rows`;
  `edges_logged_as_applied` then also requires the ramp-end row to be logged as applied.
- `step_fly.sh AXIS SEED [JERK]` (copy of the p6 script, same SHA 356c9d3a check, default = raw step): run name `step_<axis>_j<JERK>_s<seed>`
  (raw: `step_<axis>_s<seed>`), output `build/p91_step_rp_shaped/<name>/`. Via the P8.5 runner style:
  `python3 indi_flight/results/p91_step_rp_shaped/step_drive.py --jerk 4 4 ../p91_step_rp_shaped/<name> <seed> <roll|pitch>`.

## Key 1 (indi_flight/bench/g2_step_rp_accel.py)
- Shaped mode implements GATES exactly (see the docstring paragraph SHAPED MODE): t_re = first logged trajectory_setpoint sample with accel along the
  step direction >= a_sp (1 - 1e-3); a_f = mean filtered truth over [t_re+1.0, t_re+1.5]; overshoot vs a_sp over [t_rs, t_re+1.5]; settle from t_re
  vs a_f +- 2 % |a_f| (0 if inside from t_re, never = FAIL); pass OS <= 5 %, settle <= 450 ms. Reported: steady gap (a_f - a_sp)/a_sp,
  unfiltered OS / settle / gap, tilt peak/mean over [t_rs, t_re+1.5], logged jerk (LS slope 10-90 %), scheduled jerk/ramp from steps.json.
- t_rs (ramp start) = last logged zero setpoint sample before the first non-zero one, so it is good to one 20 ms setpoint period; it only opens
  the overshoot window (truth acceleration is far below a_sp that early, so the overshoot cannot depend on it).
- CLI: `/usr/bin/python3 indi_flight/bench/g2_step_rp_accel.py [--shaped|--raw] [--json-dir D] RUN_DIR...` (no `-I`: pyulog is in the user site).
  Default: shaped iff RUN_DIR/steps.json has `jerk_m_s3`, else raw. Raw output untouched. Selftest: `... --selftest`.
- Spec point to know about: the final-value window [t_re+1.0, t_re+1.5] ends at the release edge and the zero-phase 10 Hz filter sees the post-release
  drop (1 s of data after the window is kept). Per the spec, this is scored as written; the unfiltered a_f is printed beside it.

## Self-tests (5 new, all with analytic or fine-grid known answers; ramp 0.65 s on the 5 ms setpoint grid, first-order lag tau 50 ms)
- sh_clean: t_re exact (0 us), logged jerk 4.043 = true, unfiltered settle 68 ms vs analytic 67.4 (tau ln(deficit/(0.02 A))), OS_u 0, gap 0.04 %, PASS.
- sh_os: 2nd order zeta 0.2 wn 25, 0.33 s ramp: OS_u 8.63 % vs fine-grid analytic 8.63 %, OS_f 8.44 %, FAIL.
- sh_gap: truth settles at 94 % A (drag-like): gap -5.96 %, a_f = 0.94 A, settle 68 ms (same as the clean case), PASS. Against a_sp it never settles.
- sh_slow: tau 250 ms: settle_u 688 ms vs analytic 687, FAIL by settle only, OS 0.
- sh_noise: 0.08 m/s2 noise, ramp 0.33 s (jerk 8): jerk 7.96, ramp 330 ms, PASS.
Selftest result: SELFTEST PASS (the 5 original raw tests unchanged and passing).

## Break-checks (each temporary, file restored from backup, selftest PASS afterwards)
1. Settle reference a_sp instead of a_f (`_settle_band(..., a_sp, ...)` in `_shaped_metrics`): SELFTEST FAIL; sh_clean, sh_gap ("settle never"), sh_slow fail.
2. t_re rule changed to first sample at >= 50 % a_sp (the raw-mode edge rule): SELFTEST FAIL; sh_clean (t_re -320 ms, settle 388 vs 67), sh_gap, sh_slow, sh_noise fail.
3. t_re = first non-zero setpoint sample (ramp start): FAIL on sh_clean (settle 713 vs 67), sh_gap, and sh_slow crashed (settle never).

## Regression (raw mode on the P8.5 logs)
`g2_step_rp_accel.py build/p85/indi_g2step_{roll,pitch}_s{1,2,3}`: table byte-identical to the one from the pre-edit scorer (copy in /tmp), and equal to
indi_flight/results/p85_g2/SCORES.md: OS_f 16.98 / 16.42 / 16.50 / 16.53 / 15.79 / 16.45 %, settle never x6, gap 6.93 / 5.84 / 6.31 / 6.70 / 6.65 / 6.80 %. step_score.json in those
build dirs was rewritten with the same values.

## Not verified
- `score_run_shaped` (ulog reading, steps.json fields) and the shaped driver in flight: no shaped log exists. The scorer maths is tested on synthetic arrays only.
- Logged trajectory_setpoint rate / staircase on a real flight (assumed 50 Hz sample-and-hold of the 20 ms rows); t_re then lands up to 20 ms after the scheduled ramp end.
- `bench/g2_step_rp_accel_key2.py` showed an uncommitted diff in the working tree that is not from this task (another agent).
