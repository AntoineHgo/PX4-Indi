# PR_CONTROL D27 notes: packaging of mc_indi_control

Commit 1b02a292d6 on pr/indi-control (on top of 22d74d160c), not pushed.

## Changes
- boards/px4/sitl/indi.px4board: added CONFIG_MODULES_MC_INDI_CONTROL=y. The file is a sorted full config like raptor.px4board (same as it minus LIB_RL_TOOLS/MC_RAPTOR), not an include of default. sitl/default.px4board unchanged.
- ROMFS/px4fmu_common/init.d/rc.mc_apps: `if param compare -s MC_INDI_EN 1` -> `mc_indi_control start`, after the MC_RAPTOR_ENABLE block. Stock controllers still start.
- src/modules/logger/logged_topics.cpp: `add_topic("indi_control_status", 50)` in add_debug_topics(). Rate 50 ms (max one sample per 50 ms), same as neural_control there. mc_raptor has no logger entry upstream, so the nearest analog (neural_control) was used.
- MC_INDI_EN exists in mc_indi_control_params.yaml (boolean, default 0, description "Start mc_indi_control on boot"), consistent with the rc line; no change.

## Build
`indi_flight/bench/run_wt_control.sh -n d27 -t 3000 -- "cd /tmp/indi_pr_control && make px4_sitl_indi"`: success (1912/1912), build in /tmp/indi_pr_control/build/px4_sitl_indi.
Module confirmed present: boardconfig has CONFIG_MODULES_MC_INDI_CONTROL=y, `nm -C bin/px4` shows 42 McIndiControl symbols, strings show indi_control_status.
Format: Tools/astyle/check_code_style.sh on logged_topics.cpp rc=0 (astyle in container).

## SITL use
`make px4_sitl_indi gz_x500` (target not run here), then in the PX4 shell `param set MC_INDI_EN 1`, reboot (module starts at boot), select flight mode "INDI". Also needs MC_INDI_W_MAX set and rpm telemetry per motor (per the param description). Log: enable the debug topics bit in SDLOG_PROFILE.
Not flown, not run.
