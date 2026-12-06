# GAIN_TC 0.2 build (pr/indi-control)
- HEAD: f360337378 (MC_INDI_GAIN_TC default 0.3 -> 0.2, allocator default 0.5f -> 0.2f)
- SITL build rc: 0 (ninja 434/434, bin/px4 linked); binary sha8: 0986b4b7
- Unit tests: 283 passed, 0 failed (8 binaries: AccelControl 63, Allocator 30, ControlCycle 17, PositionLoop 48, rate_control_test 77, RateLoop 27, MeasuredRotor 15, ModeActivation 6)
- Format: astyle check_code_style.sh on IndiAllocator.hpp rc 0 (yaml not C++)
- Commands: `indi_flight/bench/run_wt_control.sh -n gaintc200 -t 2400 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`; `ninja unit-* ` in /tmp/indi_pr_control_build_s293 (host, dir not mounted in Docker); `PYTHONPATH=/tmp/indi_pr_pydeps ./unit-<name>`; `Tools/astyle/check_code_style.sh src/modules/mc_indi_control/IndiAllocator.hpp`; `sha256sum build/px4_sitl_indi/bin/px4`
