# Second key: velocity-step overshoot window (ac42b3ad3d)

Date 2026-12-10. Reviewed: results/p82e3_training/track_metrics.py diff, against GATES.md "Scorer fix 2026-12-10"
and the rules-for-changing-a-test text (QUESTIONS.md l.176-179, reason iv "measures the wrong quantity").

## Verdict: AGREES (no BLOCKER, no MAJOR)

Checked and found correct:
- Start: tt = 0 at t00 = first truth vx > 0.1 (unchanged). End: t_edge - t00, t_edge = first trajectory_setpoint
  sample after the step-up with velocity[0] < 0.5 * max. Overshoot, vx_peak and settle all use it.
- Both stacks: one code path, no stack branch; old values kept as overshoot_pct_old / vx_peak_old / settle_s_old
  (rule: original result next to the new one).
- Time base: truth t and trajectory_setpoint timestamps are both log microseconds * 1e-6; vhold fallback
  (ev t_us * 1e-6) is the same base. Units: step 2 m/s, percent of step, seconds.
- Settle band unchanged (5 % of step = 0.1 m/s); only the upper cut moves from 4.8 s to t_end. Window is wider
  than 0.3 s as before, so a step-down before settle only shortens the window, no crash.
- No limit changed.

## Findings
- MINOR: step sign. step_down_edge_s uses np.nanmax(v_sp) and v < 0.5*max, so for a negative step
  the first sample after t_up already qualifies and the window collapses to about 0 s (wrong, not a fallback). Scenario is always
  +2 m/s, so no effect today; test documents it.
- MINOR: fallback is silent. If no edge is found (NaN setpoint during hold, log cut) the result equals a slightly
  shorter old window with no flag. Suggest writing edge_source = "setpoint" | "vhold_fallback" into the JSON.
- MINOR: t_up = first sample above half of the log-wide max, so any earlier velocity setpoint in the log
  (not the case in offb_vel_step) would shift the search start.
- MINOR (record): the GATES text under this heading is not headed "Owner amendment 2026-12-08 <row>" as the rule
  asks, and results/p82f1_vstep_diag/README.md l.72 says the DECISIONS record is not written. Add the row name
  and a DECISIONS entry.
- Note: the ending is the setpoint edge, not the vehicle response, so the earliest post-edge sample cannot
  be counted; any real overshoot peak after t_edge (slow stack lag) would be excluded, which is the intended rule.

## Self-test
`/usr/bin/python3 indi_flight/bench/tests/test_vstep_window_key2.py` (extracts the two functions from
track_metrics.py by AST, no pyulog needed). Synthetic 0 -> 2 m/s, zeta 0.7 (true overshoot 4.60 %), down edge at
4.75 s with a spike to 2.14 m/s: old window 7.00 %, new window 4.60 %, t_end 4.72 s. Also asserts the no-edge
fallback, step-down before settle, negative-step limitation (edge returned < 0.1 s). Result: PASS.
