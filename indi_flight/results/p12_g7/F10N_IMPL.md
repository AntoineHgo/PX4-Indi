# F-10 clean-up implementation (base 84a820713c)

Worktree /tmp/indi_pr_control, branch pr/indi-control. Docker only (px4-indi-sim for format/tests, px4io/px4-dev:v1.16.0-rc1-258-g0369abd556 for NuttX).

## Rows (file:line after edit)
1. DONE IndiControlCycleTest.cpp:1931 "default: 1 per cycle at 800 Hz"
2. DONE IndiControlCycleTest.cpp:1934 "lower end of the range: 0.01 per cycle at 800 Hz"
3. DONE IndiRateControlTest.cpp:1591 "t = (K e - a_f)/G1, the law without lead"
4. DONE ModeActivationTest.cpp:345 test renamed DiffersBetweenStarts
5. DONE indi_accel_control.hpp:99 f_b_valid -> specific_force_valid (also _prev_ member :232, .cpp, IndiAccelControlTest.cpp, IndiPositionLoop.cpp:236). f_b, mean_u, a_ff, a_ref untouched.
6. DONE msg/IndiControlStatus.msg:26 "ratio of delivered to requested collective thrust, [0, 1]"
7. DONE indi_accel_control.cpp:359 one comment line (formula and restating line dropped)
8. DONE indi_rate_control.cpp:551, 583, 612 one line each
9. DONE IndiControlCycle.hpp: removed doc comments of isValidPositionConfig and limitPerSample; isValidRateConfig reduced to "Valid means finite, with loop gains above zero". Others kept (they add unit/limit).
10. DONE mc_indi_control_params.yaml: effect-of-raising/lowering sentences removed from MC_INDI_K_R/K_P/K_Y, LEAD, XY_P, Z_P, DELAY, YAW_WT. Not touched (not named in the row, still hold such sentences): FRZ_T, line 44 param, torque rate limit, yaw LPF, XY_VP/Z_VP, POS_TB, pos entry. ACT_TC already clean.

## Verification
- make format then make check_format: "Format checks passed".
- make px4_sitl_test, make tests: 100% passed, 247 of 247.
- Placeholder grep on added lines (D-.., A-nn, Snnn/Qnnn, indi_flight, indi_project): no hit.
- NuttX fmu-v5x with temp indi.px4board (removed afterwards), base rebuilt at 84a820713c:
  base  text 2033120 data 7168 bss 98460
  after text 2033048 data 7168 bss 98460  (-72 B)
  `objcopy -O binary -j .text` cmp: DIFFERS (base 2018832 B, after 2018760 B).
  Cause investigated: nm symbol lists are identical except the size of g_cromfs_image (0x2e6ba -> 0x2e674, -0x46..72 B total after alignment).
  objdump -d diff: instructions identical; only literal-pool .word addresses of symbols behind the cromfs image shift by 0x48. The cromfs
  blob is the embedded xz metadata (parameter/message text), which changed because of the yaml and .msg text edits. So code is identical,
  the .text section (which also holds this data blob) is not byte-identical. Expected consequence of rows 6 and 10; not a code change.
  Elfs in /tmp/f10n_base and /tmp/f10n_after.
