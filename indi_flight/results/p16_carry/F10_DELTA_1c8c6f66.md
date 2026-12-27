# F-10 delta review, 03b1f01046..1c8c6f6661 (branch pr/indi-control, 32 files, read only, nothing built or run)

Method: diff read with -M for sources, headers, CMake, .msg, params yaml and docs/en; test files (and moved test
files) only through their added comment lines and TEST names. Added lines of src, msg, docs grepped for project
ids, paths, bookkeeping and history words: no project reference found.

| Severity | file:line | finding | proposed text |
|---|---|---|---|
| MAJOR | docs/en/flight_modes_mc/indi.md:275 | "lowers the collective thrust to zero over 0.5 s" disagrees with the code. TouchdownState::collective() lowers a factor of the position loop thrust by dt/0.5 s, so 0.5 s is the time from the full thrust to zero. In the landed stage it starts from the contact minimum (about 0.08 of 0.5 to 0.7 thrust) and is at zero in under 0.1 s | "the mode lowers the collective thrust to zero, at a rate that would take it from the position loop thrust to zero in 0.5 s, and stops the torque control, ..." |
| MINOR | src/modules/mc_indi_control/IndiControlCycle.cpp:422-423 | comment became one broken sentence ("... thrust z is negative up / and lowered during a touchdown") | "// the position loop thrust is a magnitude, thrust z is negative up" (the call to collective() shows the touchdown) |
| MINOR | src/modules/mc_indi_control/IndiAllocator.hpp:94-97 (use: IndiControlCycle.cpp, allocator_input) | names no longer match the only use: u_meas is set to zero, torque_increment and thrust_z_increment carry absolute requests; RateOutput::thrust_z_increment has another meaning (target minus filtered thrust) under the same name. The header documents the base + increment form | rename Input fields to base_state / torque / thrust_z, or comment them: "///< motor state the increments are added to, zero for absolute requests" |
| MINOR | docs/en/flight_modes_mc/indi.md:38 | "about 100 times per second, because ... a sample older than 20 ms": the stated reason gives 50 Hz (kSampleMaxAge_us = 20000) | "Every ESC has to report more often than every 20 ms (100 Hz or more is recommended, for margin) ..." |
| MINOR | src/modules/mc_indi_control/IndiControlCycle.hpp:257 | "at most that of maybe_landed" does not say what "that" is | "motor command collective on ground contact, at most the land detector's maybe_landed thrust limit" |
| MINOR | src/modules/mc_indi_control/TouchdownState.hpp:1-35 | licence block has "*" without the leading space used in the other files, and a double blank line after it | use the standard " *" header, one blank line |
| NIT | src/modules/mc_indi_control/IndiRateControl/IndiRateControl.cpp:597 | "// bound the output" restates the constrain below | delete |

## Previous findings (F10_DELTA_84a82071.md)
All 6 MINOR are no longer present (history wording in the tests gone, f_b_valid gone, thrust_scale description fixed).
The 3 NIT were not re-checked.

## Counts
BLOCKER 0 | MAJOR 1 | MINOR 5 | NIT 1

F-10 delta: not a PASS until the MAJOR (one docs sentence) is fixed.

## Not covered
Test bodies (IndiControlCycleTest, IndiRateControlTest, IndiAccelControlTest, IndiRateLoopTest, MeasuredRotorTest,
ModeActivationTest) were not read line by line. .github/instructions files were not opened in this pass. Docs claim of
the 16 / 18 rad/s simulation result and the list of ESC drivers without actuator_function were not verified.

## Resolution (S522)
- MAJOR and the ESC report rate MINOR: fixed in d910f1b3a4. Two comment MINOR and the NIT: fixed in 8051a3aede; the three files give the
  same preprocessed tokens before and after, so no gate row is invalidated.
- TouchdownState.hpp licence block: not changed, MeasuredRotor.hpp starts with the same form.
- IndiAllocator input names (u_meas, torque_increment, thrust_z_increment carry absolute requests): open MINOR, a rename for after the G3 batch.
