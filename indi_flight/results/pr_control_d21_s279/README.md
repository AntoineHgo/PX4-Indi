# pr/indi-control first commit (D21 S279)

- Branch pr/indi-control, worktree /tmp/indi_pr_control, base pr/indi-sim (516a88d5153), commit a5c7abdf62 (not pushed).
- Lib diff indi-fw-pr vs feat/indi-flight (src/lib/indi_rate_control, src/lib/indi_accel_control): none (git diff --stat empty). Files taken from indi-fw-pr.
- API check on main: AlphaFilter.hpp, LowPassFilter2p.hpp, mathlib.h, matrix/math.hpp, px4_platform_common/defines.h all exist on main; libs link only mathlib. Build on a main-based tree succeeded.
- F-10 grep: two hits, both plain English "freezes" (indi_accel_control.hpp:88 anti-windup comment, indi_rate_control.cpp:88 filter alpha comment). No ids or indi_* paths. No edits made.
- Format: check_code_style.sh clean on all 6 cpp/hpp (it flags CMakeLists.txt, which astyle does not apply to; same on stock files).
- Tests (docker px4-indi-sim, make tests TESTFILTER=Indi, plus ninja for the rate test, which the filter does not match): unit-IndiAccelControl 63/63, unit-indi_rate_control_test 14/14 (77 total across both), 2/2 ctest pass.
- Logs: tests.log, ctest.log, ctest_rate.log. run_wt.sh mounts only /tmp/indi_pr_sim; a sed copy with /tmp/indi_pr_control was used (scratchpad).

Orchestrator check (S279): the test logs show 77 rate tests + 63 accel tests = 140, all pass (the 14 above was a mis-inference). Commit message amended: 1949d84ab4 (was a5c7abdf62); its sha changes again when pr/indi-control is rebased onto the fixed pr/indi-sim.
