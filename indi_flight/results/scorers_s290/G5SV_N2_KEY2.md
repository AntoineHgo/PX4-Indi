Key 2 review of commit 95a84b3366 (g5_rows_check.py mode_stack_valid / --mode-stack, n2_refused_check.py, tests/test_n2_stack_s290.py). Written before reading G5SV_N2_KEY1.md. Firmware checked: /tmp/indi_pr_control (pr/indi-control).

Verdict: NOT READY to score gate rows. 2 BLOCKER, 3 MAJOR, 4 MINOR. Self-test passes (python3 tests/test_n2_stack_s290.py -> OK). Breaking one condition in a scratch copy (window clause in mode_stack_valid; thrust limit in evaluate) made a test fail each time, so the existing asserts are live. The gaps below are not covered by them.

## What checks out

- INDI id 23: NAVIGATION_STATE_EXTERNAL1 = 23 (msg/versioned/VehicleStatus.msg:55). McIndiControl.cpp:143-172 registers one external mode and takes mode_id from the commander reply, so it is 23 only while no other external mode registered first. On the S287 log the check gives STACK-VALID (2477 active samples); the log with no INDI entry gives STACK-INVALID. Right.
- Event ids: eid() reproduces events::ID (FNV-1a 32, & 0xffffff, | 1<<24; platforms/common/include/px4_platform_common/events.h:102-106). mc_indi_control_not_ready is in McIndiControl.cpp:239, commander_modeswitch_not_avail is in Commander.cpp:2847, and the string "Switching to %s is currently not available" is Commander.cpp:2840. The `event` topic is written to the ulog as a data topic (logger.cpp:994-1030, fields timestamp/id) and `id` matches the eid() values in the real log.
- NaN / missing: NaN thrust leaves d_thrust_step out so `passed` is False; NaN attitude gives e_tilt_change False; missing thrust or attitude topics give not_computed and False; missing indi_control_status gives b False; a missing vehicle_status raises (no PASS). Time base: all log clocks are `timestamp` in us * 1e-6, consistent; timestamp_sample is not used and is not needed.

## BLOCKER

B1. n2_refused_check.py:62-64, 82 (criterion c) is not a refusal marker.
 - `mc_indi_control_not_ready` is emitted from replyToArmingCheck (McIndiControl.cpp:253), on every arming-check request while the module is not ready, not on a switch request. It is repeated at most every kNotReadyReportInterval_us = 10 s per reason (McIndiControl.hpp:117, McIndiControl.cpp:226). Measured in the S287 INDI log: this id fires at 21.47, 31.70, 102.07 s with no switch request.
 - False PASS: scorer run on that log with --t-req 20.0 gives c_refusal_logged True from the 21.47 s event (a is False there only because the log really entered INDI). Any non-ready period near t_req passes (c) whether or not the request was refused.
 - False FAIL: a vehicle already landed/not ready for more than ~2 s has already reported the same reason up to 10 s earlier, so no event falls in [t_req, t_req + 2 s].
 - The commander markers (Commander.cpp:2840/2847) only fire via printRejectMode. The `px4-commander mode ext1` path used by the S287 driver sends a vehicle_command DO_SET_MODE with from_external = false (Commander.cpp:466-527, 1073: printRejectMode only if from_external && source_component == 190). So with the CLI driver the commander marker never appears and (c) rests only on the unreliable not_ready event. The action_request path (Commander.cpp:1954) does print it.
 - Fix: (1) the N2 driver must request the switch through a path that calls printRejectMode (action_request ACTION_SWITCH_MODE, which also gives t_req in the log, or a MAVLink command from component 190) and (c) must require the commander message/event whose mode is External 1 (event arguments[1] is the navigation_mode enum, message text "External 1"; today any refused mode in the window counts, line 63 and REFUSAL_IDS). (2) Keep not_ready only as supporting evidence, with a window [t_req - 10.5 s, t_req + WIN_S] (state already reported) and its reason argument arguments[0] recorded. (3) Add synthetic tests: not_ready event before t_req only, commander event for another mode, event 5 s after t_req.

B2. n2_refused_check.py:54-57 and 59-61: criterion b cannot be evaluated on the intended log, and it is vacuous otherwise. indi_control_status is published only from runRate, which runs only with _mode_active and after enterMode (McIndiControl.cpp:578-607, publishStatus at :433). In a refused entry the module never publishes status.
 - A log where INDI was never entered has no such topic at all (confirmed on flight2_s4 03_05_38.ulg: topic absent), so the scorer says "no indi_control_status in log ... (FAIL)" for every genuine pure-N2 run.
 - When the topic exists from an earlier INDI phase, n_status_after = 0 gives b = True: silence of the status topic is taken as silence of the actuators. That is true only because status and motors share the same gate, and it does not test actuator_motors.
 - Fix: do not use status silence as the primary proof. Use actuator_motors directly (it is logged): in the module path `vehicle_control_mode.flag_control_allocation_enabled` must stay true through [t_req, end] (McIndiControl.cpp:444 gates publishMotors on it; both are logged), and the actuator_motors sample rate/timestamps must match the stock allocator only (no second publisher: count samples whose timestamp_sample repeats within 1 ms, or compare with the vehicle_torque_setpoint timestamp_sample sequence). Keep status as supporting only when present (absent = not evidence, not FAIL), and report n_status_after in the output so a 0 is visible.

## MAJOR

M1. g5_rows_check.py:381-405 (mode_stack_valid) does not implement "nav_state = INDI id over the metric window" (MODE_GATE_AMENDMENTS.md:61). It passes if nav_state is 23 at any one vehicle_status sample and mode_active is true at one status sample inside it. A run that enters INDI for a second and flies the metric window under the stock mode scores STACK-VALID. Fix: add t0/t1 arguments (the row's metric window) and require nav_state == 23 for the whole window (every vehicle_status hold interval covering [t0, t1]) and mode_active and outputs_published true on >= 95 % of status samples in it, with no status gap above 0.1 s (status period is 10 ms, McIndiControl.hpp:118). Add tests: INDI for 1 s then stock; exit and re-entry inside the window; window outside any INDI interval.

M2. g5_rows_check.py:388, 415: only u.initial_parameters is read. MC_INDI_EN changed after log start (the old main() already collects `changes`) is ignored in both directions. Fix: pass changed_parameters and require the value to be 1 at every instant of the window (or fail on any change of MC_INDI_EN).

M3. n2_refused_check.py:69-71 (and 45): `hv = mean over [t_req-3, t_req-1]` of -thrust. Zero or NaN hover (landed or no samples) raises ZeroDivisionError (crash, not PASS, but N2 includes the landed scenario where thrust is 0). Also in the landed case 20 % / 5 deg of "hover" is meaningless. Fix: guard hv <= 0 or non-finite as FAIL with a note ("hover thrust not measurable"), and for the landed variant use absolute thrust step in units of hover_thrust param (or MPC_THR_HOVER) instead.

## MINOR

m1. g5_rows_check.py:393-404: outputs_published is not required for stack validity; mode_active alone does not show INDI drove the motors (publishMotors returns while the stock allocator is still enabled, McIndiControl.cpp:444).
m2. n2_refused_check.py:50-52, 82: with an empty vehicle_status array check (a) is vacuously True. Require at least one vehicle_status sample at or after t_req and one at or before it, else FAIL.
m3. mode_stack_check is only reachable from the --mode-stack CLI; main() still uses the old stack rule, so no row consumes the new check yet. State this where the rows are scored, or wire it in with the window of M1.
m4. n2_refused_check.py:12-14 docstring and 129: the INDI nav_state is a constant 23. If another external mode is ever registered first, 23 is wrong silently. Cheaper robust option: take the id from the nav_state held at the first indi_control_status mode_active == true sample, and fail if it differs from 23.

## Verdict

Do not use n2_refused_check.py or --mode-stack for gate rows yet. Fix B1, B2 and M1 (needs the driver change for B1), then re-run the self-test with the new cases and re-check on one real refused-entry log (the author notes it is untested on one).
