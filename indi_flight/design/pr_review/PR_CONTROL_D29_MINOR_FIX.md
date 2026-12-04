# PR_CONTROL_D29 minor fixes (pr/indi-control, on top of ef34c85c69)

Run: Docker via run_wt_control.sh, CONFIG_MODULES_MC_INDI_CONTROL=y appended to boards/px4/sitl/test.px4board for the run only (reverted, not committed).

1. aad07cc567 test: include vector in the position loop test. ctest Indi/MeasuredRotor/indi_rate: 6 of 6 pass after the change. Break-check: not applicable.
2. 77b7747dd2 refactor: normalisedThrustFromRpm -> normalisedThrustFromRotorSpeed(rotor_speed_rad_s, max_rotor_speed_rad_s), kMaxRpmRatio -> kMaxSpeedRatio, lib test names renamed, the 1.5 text removed from MeasuredRotor.hpp. ctest Indi|MeasuredRotor|indi_rate|SetpointHold: 9 of 9 pass, no warning. Break-check: not applicable (behaviour neutral).
3. 746546e2fd test: NearlySingularEffectivenessIsRejected (km 1e-10 yaw row, ct 1e-10 thrust row both give Singular, allocate invalid with zero u_cmd). unit-IndiAllocator 19 of 19 pass (18 + 1). Break-check: inverse checks and the scale check neutralised, the new test fails (plus 6 others as the geometry is then accepted wrongly); restored with git checkout, 19 of 19 pass again.
Not verified: which of the three checks alone catches each geometry (all three neutralised together).
