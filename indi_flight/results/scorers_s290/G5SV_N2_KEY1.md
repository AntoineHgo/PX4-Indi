# S290 G5 mode-stack validity and N2 refused-entry scorers (key 1)

## Files
- bench/g5_rows_check.py: new `mode_stack_valid` / `mode_stack_check`, flag `--mode-stack LOG.ulg... [--indi-nav-state N]` (old rows untouched).
- bench/n2_refused_check.py: new N2 scorer. Self-test: bench/tests/test_n2_stack_s290.py.

## Choices
- INDI mode id = vehicle_status.nav_state 23 (NAVIGATION_STATE_EXTERNAL1, first external mode; same default as hole_report.py and S287 ana2.py); overridable by flag. The module logs mode_id from register_ext_component_reply (not read from the log).
- Stack valid = MC_INDI_EN == 1 (initial params) AND nav_state 23 at some vehicle_status sample AND an indi_control_status sample with mode_active true inside a 23 window (state holds until next vehicle_status sample).
- N2 request time: `--t-req` (preferred), else first action_request with action 5 (SWITCH_MODE) and mode 23. The S287 driver uses `px4-commander mode ext1`, which logs no request topic, so the argument is required there. vehicle_command DO_SET_MODE not used.
- "0 module actuator_motors samples" is scored via indi_control_status (0 samples with outputs_published or mode_active true after the request); actuator_motors samples carry no producer tag. No indi_control_status in the log = FAIL (silence cannot be shown).
- Refusal logged within 2 s after request: event topic id of `mc_indi_control_not_ready` (module, 19087298) or `commander_modeswitch_not_avail` (commander), or a logged message "Switching to ... is currently not available". Ids are FNV-1a 24 bit | 1<<24, computed from events.h.
- Prior-mode limits: thrust step <= 20 % of hover (g57 definition, hover = mean over [t-3, t-1]) and tilt change <= 5 deg (max angle to the median pre-request body z over [t-0.1, t+1]); they are gated; a missing topic gives NOT-COMPUTED and no PASS.

## Self-test
`python3 indi_flight/bench/tests/test_n2_stack_s290.py` -> OK. Stack: pass, param off, never in mode, no status topic, never active, active outside window. N2: pass, message-only refusal, nothing logged, nav entered, module published, no status, thrust jump 40 %, tilt 8 deg, small in-limit changes. (pytest not installed; run as script.)

## Real logs (results/pr_control_pretest_s287/, --mode-stack)
- 03_03_36.ulg: STACK-VALID, 2477 active status samples inside nav_state 23, MC_INDI_EN 1.
- 03_03_34.ulg: STACK-INVALID (nav_state never 23, no indi_control_status); short boot-only log (3 status samples), expected.
- N2: no real refusal log exists yet. The loader ran on both S287 logs with --t-req (smoke only, verdicts meaningless: 03_03_36 enters INDI later).

## Unverified
- That `px4-commander mode ext1` or a MAVLink request sets nav_state 23 for this build in a refused case; nav_state number 23 assumes one external mode registered.
- Whether the real refused flight logs the event topic (event topic is in the S287 logs, so likely) and whether the commander rejection reaches the log (printRejectMode is rate-limited to 1 per s).
- action_request detection untested on real data.
