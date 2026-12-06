# SITL build S358

- Date: 2026-12-06
- Worktree: /tmp/indi_pr_control (pr/indi-control)
- Worktree sha: 01d061f94c (feat(mc_indi_control): run the motor gain estimate every cycle and publish it)
- Build command: `indi_flight/bench/run_wt_control.sh -n build358 -t 2400 -- "cd /tmp/indi_pr_control && make px4_sitl_indi 2>&1 | tail -n 60"`
- Result: OK (ninja 1452/1452, `bin/px4` linked)
- Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
- Binary sha8: 1be387ec
- Log: indi_flight/results/p6_fw_gap_code2/SITL_BUILD_S358.log
