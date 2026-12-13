# P9.8 G3 re-fly, 150 draws (B150 on freeze 3d97667b)

- Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a
- Samples: build/g3p6/b150_samples (master seed 20261207, draws 0-149)
- Runner: run_wt_f5.sh (mounts /tmp/indi_pr_control_f5); loop: b150_loop.sh (container prefix p98b_)
- Launch: `nohup bash indi_flight/results/p98_refly/b150_loop.sh "$(seq -s ' ' 0 149)" > build/g3p6/p98_b150_loop.log 2>&1 &`
- Resume from run N: `nohup bash indi_flight/results/p98_refly/b150_loop.sh "N ... 149" > build/g3p6/p98_b150_loop_rN.log 2>&1 &` (check status.txt first)
- Status: indi_flight/results/p98_refly/status.txt (lines `idx rc start end`, `DONE` at end)
- Raw log dir: build/g3p6/p98_b150 (run_III_TAG.{json,ulg,driver.log}, checks/ after post-flight)
- Post-flight per draw: build/g3p6/p98_b150 via indi_flight/bench/g3p6_post.sh (not a gate verdict)
- b150_loop.sh header line 2 is stale (copied from the P6 pre-test); not edited while the loop runs (bash reads the script incrementally). Per-flight scores from g3p6_post.sh are provisional: key 2 is being amended (P9.6.K2); P9.6.RS re-scores every draw.

## PID reference (P9.8.P)
- Script: indi_flight/results/p98_refly/pid_loop.sh (same binary, same draws as b150_loop.sh; waits, polling every 60 s, until status.txt ends in `DONE` and no p98b_ container runs)
- Launch: `nohup bash indi_flight/results/p98_refly/pid_loop.sh "$(seq -s ' ' 0 149)" > build/g3p6/p98_pid_loop.log 2>&1 &` (repo root)
- Resume from N: same command with `"$(seq -s ' ' N 149)"` and log p98_pid_loop_rN.log (check status_pid.txt first)
- Status: indi_flight/results/p98_refly/status_pid.txt (`idx rc start end`, `DONE` at end); containers p98p_*
- Raw dir: build/g3p6/p98_pid (post-flight via g3p6_post.sh, as the INDI loop)
- PID selection: `--stack pid` of indi_flight/bench/g3p6_run.py (stock OFFBOARD, MC_INDI_EN=0), as indi_flight/results/p6_g3_pid60/pid60_loop.sh flew PID60. Draws 0-149 all flown (covers PID60 and item-4 draws >= 60).
