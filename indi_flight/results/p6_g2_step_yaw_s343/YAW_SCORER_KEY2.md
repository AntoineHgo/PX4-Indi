# Second-key review: --sp-source trajectory_setpoint (commit 9ce4a7dab7)

Verdict: AGREES. Spec: GATES.md "G2-STEP", Measurement definition (t_on, window, step size/final value, overshoot/settle on est and truth).

## Checks
1. Default path unchanged: AGREES. In g2_step_metrics.py the default `sp_source="vehicle_attitude_setpoint"` loads the same topics, `euler_zyx_deg(q_s)[k]`, and the same `step_metrics` call. In t127_step_metrics_key.py the `else` branch is the old code, and `SP_SOURCE` defaults to the old topic. `main()` only strips the option when it is present. On the roll/pitch/yaw-from-q_d path no line changed behaviour. The default run on the yaw log fails with "no setpoint step found" as the README says (no attitude setpoint in INDI mode).
2. New path follows the spec: AGREES. Key 1 feeds NaN-free, unwrapped yaw into the unchanged `find_steps`/`step_metrics`, so the t_on rule (>= 50 % of the step from the median of the previous 1 s), POST_US median step size, return-step window minus 50 ms, and est/truth metrics are the same code. The est-vs-sp wrap offset is absorbed by `wrap180(est - sp_pre)`. Key 2 uses finite samples, unwrap, the existing offset code, the same pre-median/50 % crossing and the window rule. Roll/pitch is refused in both.
3. Key-1 test `test_trajectory_yaw_source_nan_and_wrap`: exercises `traj_yaw_deg` and `step_metrics` with a known answer (t_on, step 45.0, settle 0.2 ln 50). Break check on a scratch copy (unwrap removed from `traj_yaw_deg`): the test FAILS as intended; real file untouched, 8/8 pass. Gap: `load_flight`'s own plumbing (timestamp mask, roll/pitch refusal) is not covered, see MINOR.
4. Key-2 check written: `indi_flight/bench/tests/test_t127_trajectory_yaw.py` (fake ULog, 2nd-order response zeta 0.59 so overshoot is 10.07 %, 160 -> 205 deg wrap, NaN gaps, step at 3.0 s). Run directly: PASS (t_on == 3.0 s, window 3950 ms, setpoint step 45.00, est and gt overshoot within 0.5 of 10.07 %). Break checks on a scratch copy (NaN filter removed; yaw sign flipped): both FAIL (RuntimeError "setpoint never crosses 50 %"). Real file untouched.
5. Re-run on build/p6_g2_step_yaw_s343 seeds 1-3 with the README commands: key-1 JSON byte-identical to g2_step_key1.json; key-2 seed 1 md identical to key2_step_yaw_s1.md; seeds 2/3 g2 rows equal the README table (est OS 0.20/0.21, settle 1035.0/998.8, truth OS 0.00, rise k1 587.66/587.51 vs k2 588.8, truth settle 2913.75/1118.75 vs 2916.2/1120.0). README numbers confirmed.

## Findings
- BLOCKER: none. MAJOR: none.
- MINOR 1: README "Not tested: the key-2 change has no synthetic test" is now stale; the key-2 test exists (this review).
- MINOR 2: key-1 `load_flight` plumbing is not covered by a test (only `traj_yaw_deg`); verified here only by the real-log re-run.
- MINOR 3: key 2 still takes the return-step edge as the first non-moved sample > 200 ms after t_on (pre-existing, not changed by 9ce4a7dab7); it agrees with key 1 window (3950 ms) on all three logs.
