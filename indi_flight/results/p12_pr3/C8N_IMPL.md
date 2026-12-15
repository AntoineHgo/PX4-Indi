# C8N impl (neutral commit)
Commit 15e226b631 on pr/indi-control (parent 24ca6854a8), not pushed. One commit, includes the three late items (msg increment comments, request id comment, event/doc text).

## Done
- 21 Kconfig: depends on MODULES_CONTROL_ALLOCATOR && MODULES_MC_ATT_CONTROL && MODULES_MC_POS_CONTROL. SITL indi config regenerates, module still enabled.
- 33 msg: header comment added; NUM_MOTORS constant not added (msg float32[4] cannot reference a constant). thrust_scale comment (C2 F7) fixed; torque_increment = rate law increment (commanded minus feedback torque), thrust_increment = setpoint minus filtered base.
- 34 test file renamed indi_rate_control_test.cpp -> IndiRateControlTest.cpp (target now unit-IndiRateControl).
- S1 removed: IndiAccelControl::setAppliedThrust (+test), resetJerkHistory made private (2 tests removed), IndiRateControl::setLandedSlew, indiEffectiveGainK (+test). Grep of src/ showed no non-test use.
- Text: comment lines > 120 cols wrapped, trailing comments over 120 moved above the line, code lines > 120 wrapped in non-test files (about 20, astyle clean); McIndiControl.hpp request id comment "hash of the start time"; position config event text; enums.json reason 8 "selected but not running, or entry refused"; indi.md reason 8 sentence.
- No change under mc_rate_control, mc_att_control, mc_pos_control, control_allocator, control_allocation, commander.

## Tests (before -> after)
IndiAccelControl 71->68 (3 removed), indi_rate_control_test/IndiRateControl 83->82, IndiControlCycle 77, IndiAllocator 40, IndiPositionLoop 65, IndiRateLoop 28, MeasuredRotor 15, ModeActivation 19, SetpointHold 14, EstimatorResets 5, ArmingCheckEvents 4: all pass. SITL `ninja px4` links. Only the 11 INDI binaries were run, not the neighbours (AttitudeControl etc.), which are unchanged sources.

## Disassembly method
Before editing: built SITL and the unit targets, dumped with /tmp/c8n_dump.sh (objdump -d -r --no-show-raw-insn -C, split per function, addresses stripped) every object of IndiAccelControl, IndiRateControl, IndiControlLogic and modules__mc_indi_control in both build trees (/tmp/c8n_before). Rebuilt after, dumped to /tmp/c8n_after2, compared with /tmp/c8n_cmp.py (absolute jump targets normalised, symbol+offset kept).
Result: 683 functions, 681 identical, 2 REMOVED (setAppliedThrust in the two builds), 0 changed, 0 added. Test objects excluded.

## -> C8B (not done, would change kept functions or logic)
- accel_only false branch, z_only, setGains (accel), setBlendHold: every production caller passes accel_only=true, but removing the branches/fields changes update() and the Input layout, and the tests that use gains and z_only would go with it. Not attempted, so not disassembly-tested.
- C6 NIT-2 static_assert(kFallbackDelay_us < kReplyTimeout_us), C6 MINOR-1/-4, C1 5b code, C2 F1/F3: logic or code.
- C6 NIT "doc says only position/velocity" (accel stale also triggers position loss): doc text, not applied (not in the C8N spec rows).
## Not taken
- C35 M1-M4: review observations, no comment change.
## Unverified
- About 55 code lines > 120 cols remain in the *Test.cpp files and 5 in non-test files (indi_rate_control.cpp:595, IndiPositionLoop.cpp tilt_limited, McIndiControl.hpp:179, two IndiControlCycle.hpp one-line doc comments).
- No `make check_format` run, astyle fix_code_style.sh only. No SITL flight.
- Build env: msg change forced IDL regeneration; needed PYTHONUSERBASE=/tmp/c8n_userbase (pydeps + lark wheel) because cmake -E env drops PYTHONPATH.
