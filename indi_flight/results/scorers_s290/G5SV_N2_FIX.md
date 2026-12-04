# G5 stack validity and N2 entry-refused: fixes for G5SV_N2_KEY2.md

Files: indi_flight/bench/g5_rows_check.py (mode_stack_valid / mode_stack_check / --mode-stack only, old stack rule untouched), indi_flight/bench/n2_refused_check.py, indi_flight/bench/tests/test_n2_stack_s290.py. Line numbers are after the edit.

## BLOCKER

- B1 (refusal marker): fixed. n2_refused_check.py evaluate(), criterion c: only the commander event `commander_modeswitch_not_avail` whose mode argument is the INDI mode, or the logged text "Switching to External 1 is currently not available", counts, both inside [t_req, t_req + 2 s]. `mc_indi_control_not_ready` is only listed as `supporting_not_ready` (window [t_req - 10.5 s, t_req + 2 s], reason = arguments[0]) and never gates.
  - Deviation from the review: the mode argument is read from `arguments[4]`, not `arguments[1]`. The event is packed as uint32 mavlink_mode (bytes 0-3) then the uint8 navigation_mode_t (byte 4); external1 = 16 = nav_state - 7 (src/lib/events/enums.json, ModeUtil/conversions.hpp:89). The text name is derived from nav_state - 22.
  - Harness requirement is at the top of the n2_refused_check.py docstring: the switch request must go through action_request ACTION_SWITCH_MODE (action 5; also logs t_req) or a MAVLink DO_SET_MODE from component 190 (from_external). `px4-commander mode ext1` (S287 driver) never produces the marker, so N2 cannot pass with it. The P6 harness has to do this.
  - Check on the S287 INDI log with --t-req 20.0: old = false c True from the 21.47 s not_ready event; new = FAIL, c False, 21.47 s listed as supporting only.
- B2 (module silence): fixed. Criterion b now uses the actuator path: vehicle_control_mode.flag_control_allocation_enabled true at every sample from the one holding t_req (it is 0 during INDI in the S287 log), plus no second actuator_motors publisher (timestamp_sample intervals < half the median after t_req = 0). indi_control_status is optional: if present, any mode_active / outputs_published sample after t_req fails; absent is no longer a failure; `n_status_after` is reported (None when absent). A log without vehicle_control_mode fails (no evidence).

## MAJOR

- M1 (stack window): fixed. mode_stack_valid(params, nav_t, nav_v, st_t, st_active, nav_state, t0, t1, st_pub, changes). Requires nav_state == INDI for every vehicle_status hold interval overlapping [t0, t1) (half-open at t1, so an exit sample exactly at t1 is allowed), vehicle_status at or before t0, status samples in the window with no gap > 0.1 s including the window edges, mode_active and outputs_published true on >= 95 % of them. CLI: `--mode-stack LOG --window T0 T1`. Without --window the window defaults to the contiguous INDI span (fails if the state leaves INDI inside it) and the output says it is not row-grade. Gate rows must pass the real metric window.
- M2 (MC_INDI_EN mid-flight): fixed. initial value plus every changed_parameters entry for MC_INDI_EN are replayed; any value != 1 at any instant of the window fails; a change to 1 before the window is accepted.
- M3 (zero hover thrust): fixed. Hover (mean of -thrust over [t_req-3, t_req-1]) not finite or <= 0 no longer divides: the step is taken against hover_param (MPC_THR_HOVER from the log parameters), with a note; with no usable hover_param, d_thrust_step is FAIL. NaN thrust gives no PASS and no crash.

## MINOR

- m1 outputs_published required for stack validity: fixed (st_pub required; absent = fail).
- m2 vehicle_status must bracket t_req: fixed (a is False plus a note otherwise).
- m3 main() still uses the old stack rule: not wired in, by instruction (old rule untouched). The new check is reached only through `--mode-stack` and must be called with the row's window; recorded here.
- m4 take INDI nav_state from the first mode_active sample: not done (needs a cross-topic lookup in both scorers; the 23 default stays, with `--indi-nav-state` as the override). Recorded.

## Tests

- `python3 indi_flight/bench/tests/test_n2_stack_s290.py` prints OK. New cases: window start/end under stock, INDI 1 s then stock, exit and re-entry, window outside INDI, status gap, active < 95 %, outputs_published missing, MC_INDI_EN changed mid-window / before the window / other parameter; not_ready only (in window and before t_req), refusal of another mode, marker 5 s late, no status topic still passes, allocator disabled, duplicate motor publisher, no vehicle_control_mode, zero hover with and without hover_param, NaN thrust, status not bracketing t_req.
- Break-check: 11 single-line mutations of the new code (one per fixed item, plus the gap and the second-publisher parts), each run against the test file. 9 were caught at once. Two (B2c no-vehicle_control_mode, m2 bracket) first survived because the test could not pass anyway without thrust and tilt inputs; those two cases were rebuilt on the full `_case` and then also caught. Final: 11/11 caught.
- `g5_rows_check.py --mode-stack indi_flight/results/pr_control_pretest_s287/03_03_36.ulg --window 65 80`: STACK-VALID (1500 active samples). `--window 55 80`: INVALID (nav_state [2, 23] in window, status gap). No --window (default INDI span 61.70 to 86.67 s): INVALID, indi_control_status first sample is at 61.90 s while nav_state became 23 at 61.70 s (0.2 s gap > 0.1 s at the window edge). That is real behaviour of the log, not a scorer bug; a metric window that starts after the entry transient is valid.
- n2_refused_check.py on that log with --t-req 20.0 (the earlier false-PASS case): FAIL. It is not a refused-entry log, so no genuine refused-entry log has been run yet; the checker is still untested on one.
