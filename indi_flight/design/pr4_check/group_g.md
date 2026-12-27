# Group g: page, parameter text, board (worktree /tmp/indi_upstream_g, detached on 495b5515d9)

Commits, oldest first:
- 74ff70fe3a docs(mc_indi_control): correct the INDI mode page and add a release note
- 71c0b6363c docs(mc_indi_control): mention notch filter latency in MC_INDI_ERPM_DLY
- c699380b75 build(boards): reduce px4_sitl_indi to its difference from the default

| finding | change | check done |
|---|---|---|
| 9 | link to the offboard example replaced by MAVLink SET_POSITION_TARGET_LOCAL_NED or a publish-only ROS 2 node; MAVLink added under Setpoints | read mavlink_receiver.cpp publish path |
| 27 | removed "not flown" sentence; "restart the simulation"; added commander takeoff / mode ext1 | ext1 read in Commander.cpp |
| 28 | developer note and the Return-mode claim removed | - |
| 29 | reason code 1 and Parameter Changes reworded; MPC_THR_HOVER range added | read isValidPositionConfig / isValidRateConfig |
| 31 | indi.px4board is one line | merge_config.py output before/after identical (799 lines) |
| S3 | notch latency sentence in MC_INDI_ERPM_DLY | not measured (1 to 2 ms from the finding) |
| S4 | Multi-Rotor bullet in releases/main.md | - |
| touchdown | page states the behaviour given in the task | NOT in the code at 495b5515d9, see below |

Page vs branch changes: no mention of the removed torque increment limit; fault latch and MC_REF_* text already match.

## Open / not verified
- Touchdown: at 495b5515d9 ground contact after a commanded descent ramps the collective to zero over 0.5 s and
  treats the rate loop as landed (TouchdownState.hpp, IndiControlCycle.cpp updateRate). The new page text (low thrust
  with attitude control until "maybe landed", then idle) needs the module change; check it after that lands.
- Same place: the page still says the touchdown ends on no flag or a climb, and that an acceleration-only setpoint
  stays at minimum thrust; recheck both against the final module code.
- commander takeoff / mode ext1 not run in SITL; no px4_sitl_indi build or CMake configure (worktree has no
  submodules; only the Kconfig merge was run, in px4-indi-sim). Docs not rendered; make format not run (no C/C++).
- Temporary files left in /tmp/g_cfg_indi and /tmp/g_edit.py.
