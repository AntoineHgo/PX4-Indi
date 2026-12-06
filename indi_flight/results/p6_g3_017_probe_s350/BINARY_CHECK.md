# S350 017 probe: binary check

- Launch: README.md:4 runs `run_wt_control.sh -n g3probe017 -t 3000 -- bash build/g3p6/probe017/fly.sh` with NO `-e PX4_INDI_BUILD=...`. fly.sh:3 calls g3p6_run.py directly.
- run_wt_control.sh:21-28 forwards only `--env PX4_INDI_REPO` and mounts /tmp/indi_pr_control; it sets no build dir, no binary, no etc dir.
- g3p6_run.py:39 PX4_BUILD defaults to /tmp/indi_pr_control/build/px4_sitl_indi, so run.json (ctrl_indi/run_017_sampled.json:14-15) records the worktree binary, sha 4d2044ec. That is correct, but not what was flown.
- g3p6_run.py:108 imports run_scenario, which at run_scenario.py:46 takes BUILD from PX4_INDI_BUILD, falling back to REPO/build/px4_sitl_default. Its spawn (run_scenario.py:297-298) uses `{BUILD}/bin/px4` and `{BUILD}/etc`. Unset env, that is the main-repo v1 build.
- Evidence it ran v1: build/px4_sitl_default/etc/init.d/rc.mc_apps:20 starts `mc_indi_rate_control`. The probe rootfs rc.mc_apps (build/g3p6/probe017/ctrl_indi/_work_run_017_sampled/rootfs/etc/init.d/rc.mc_apps:20) has the same line. px4.log:64 registers mc_indi_rate_control.
- Worktree rc.mc_apps (ROMFS/px4fmu_common/init.d/rc.mc_apps:62 and build/px4_sitl_indi/etc) starts `mc_indi_control`. No mc_indi_rate_control in the worktree src.
- Result: INDI DO_SET_MODE ack False (ctrl_indi.log:5) is the v1 binary refusing mode 23. The run.json sha does not show this, because it records the intended binary, not the spawned one.
- Not checked: sha of build/px4_sitl_default/bin/px4 (not hashed in this pass).
- FIX: relaunch with the build pinned, i.e.
  run_wt_control.sh -n g3probe017 -t 3000 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- bash build/g3p6/probe017/fly.sh
  (same pattern as g3p6_run.py:4). Also make g3p6_run.py assert that BUILD == PX4_BUILD before spawning.
