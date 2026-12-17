# P14 upstream candidate: commits

- Worktree: /tmp/indi_upstream, branch `pr/indi-control-upstream`
- Base: 923020339e (upstream/main, build(style) #30030). Not fetched, not moved, not pushed.
- Tip: f133b84f756e6a524269fe3d25bcd86ee2438487 (7 commits, 51 files, +19098/-0 vs base)
- Every commit ends with exactly `Assisted-by: Claude Code (claude-opus-5-5)`, no Co-Authored-By.
- Not built, not tested, not formatted (items 5-6 are out of scope for this step).

| SHA | Commit | Content |
| --- | --- | --- |
| a0a8946c60 | fix(gz_bridge): increment esc_status counter per publish | cherry-pick of 2504b1d44a, 2 lines (`_esc_status_counter`, `esc_status.counter = ++...`) |
| 71582830ad | feat(msg): add IndiControlStatus and INDI not-ready reason enum | msg/IndiControlStatus.msg, msg/CMakeLists.txt line, events enums.json `mc_indi_not_ready_reason_t` |
| d752bcb493 | feat(indi_rate_control): add INDI rate controller library | src/lib/indi_rate_control (+tests), add_subdirectory line |
| 8cf7c391e2 | feat(indi_accel_control): add INDI acceleration controller library | src/lib/indi_accel_control (+tests), add_subdirectory line |
| 90d294af6a | feat(mc_indi_control): add INDI multicopter control module | src/modules/mc_indi_control (params, Kconfig, unit tests), rc.mc_apps start, logged_topics.cpp, test.px4board line |
| 8203f356e3 | feat(boards): add px4_sitl_indi board with the INDI control module | boards/px4/sitl/indi.px4board |
| f133b84f75 | docs(indi): add INDI multicopter flight mode page | docs/en/flight_modes_mc/indi.md, index.md, SUMMARY.md |

## Board
`boards/px4/sitl/indi.px4board` = byte copy of upstream `boards/px4/sitl/default.px4board` at 923020339e plus
`CONFIG_MODULES_MC_INDI_CONTROL=y` (after MC_HOVER_THRUST_ESTIMATOR). Note: the upstream raptor.px4board precedent
is a stale full copy of an older default (it lacks e.g. failure injection, zenoh), so I copied the current default
rather than raptor, to match "upstream SITL board plus one line". The old sim-PR board also had
`CONFIG_MAVLINK_DIALECT="development"` and `..._SIM_SCENARIO_PLAYER=y`: both dropped (neither is in default.px4board).

## Dropped from pr/indi-sim and why
Scenario player module, SimGroundTruth/SimScheduleApplied msgs, gz_bridge fault/schedule params and the ~215 lines of
SIM_GZ_ESC_FB/ERPM/DLY/THR_SC/SEED code in GZMixingInterfaceESC.{cpp,hpp} (only the 2-line counter fix kept), server.config,
airframe 4040_gz_quad5in and its MC_INDI_* lines, rcS hook, MAVLINK_DIALECT line. Nothing from indi_flight/ or indi_project/.
No kept module/lib/msg/docs file referenced a dropped topic or symbol (grep for SimGroundTruth, SimScheduleApplied, scenario,
4040, sim_, harness: only hits were the doc's SIM_GZ_ESC_FB mentions and a test airframe constant `kQuad5in` in
IndiAllocatorEffectivenessTest.cpp, which is a plain geometry fixture and was kept unchanged).

## Docs rewrites (docs/en/flight_modes_mc/indi.md, only change vs 03b1f01046)
SIM_GZ_ESC_FB does not exist on upstream (it is a sim-PR param), so:
1. "(`SIM_GZ_ESC_FB` `0`, the default: the motor speed command is echoed as rpm, ...)" -> "(the motor speed command is echoed as rpm, ...)"
2. bullet "Leave `SIM_GZ_ESC_FB` at `0`: ... The rotor speed is then exactly the command, so ..." -> "The stock x500 model has no joint state publisher, so the reported rotor speed is exactly the command and `MC_INDI_ACT_TC` does not describe the simulated motors."
The page already targeted gz_x500 / px4_sitl_indi with module defaults (no 4040 or scenario player text). SIM_GZ_EC_MIN1..4 and SIM_GZ_EC_MAX exist upstream, kept.
