# P6.G5.7 AMEND 10 edges with INDI mode (S327): pre-test + seeds 1-3

Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4 (worktree pr/indi-control), sha256 57625a30ac26d5b8afd7c777c31912c1948e337b46f10fd05ff7ff685fd0e5fa.
ROMFS check: `grep MC_INDI_THR_HOV /tmp/indi_pr_control/ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in` gives `param set-default MC_INDI_THR_HOV 0.137`.
Docker via bench/run_wt_control.sh, one flight at a time, timeout 900 s each, no stray containers at start.

Reproduce (repo root): `indi_flight/results/p6_g5_7_s327/fly.sh pretest_s0 0`, then `fly.sh seed1 1`, `fly.sh seed2 2`, `fly.sh seed3 3`.
Scoring: `python3 indi_flight/bench/g57_check.py indi_flight/results/p6_g5_7_s327/runs/<name>` and
`python3 indi_flight/bench/g55_g57_key2.py g57 indi_flight/results/p6_g5_7_s327/runs/<name>`.

Scenario `mode_switch10_indi` (bench/scenarios.py), seg mode `indi` = MAV_CMD_DO_SET_MODE 176 (1, 4, 11) (bench/run_scenario.py SEG_MODE_CUSTOM).
Controller arg `pid_default` (stock rate control, MC_RATE_CTL_TYPE not set); params: params.params (S153 INDI set minus MC_RATE_CTL_TYPE,
minus the parameters the binary does not have: MC_INDI_ID_OK, MC_INDI_ERPM_TO, MC_INDI_DT_MAX, MC_INDI_LND_SLEW, MC_INDI_ERPM_FRZ,
MC_INDI_SP_TO, MC_INDI_INJ_AX, MC_INDI_POS_EN, MC_INDI_PINJ_AX; full list in params_full_s153.params).

Code changes made for this run (uncommitted, in the working tree):
- bench/scenarios.py: new scenario mode_switch10_indi (the 10-edge sequence of the row). Needed: no existing scenario has an INDI segment.
- bench/run_scenario.py: SEG_MODE_CUSTOM gains "indi": (4, 11); overlay MC_INDI_ID_OK default guarded by presence in parameters.xml
  (the pr/indi-control binary has no such param; without the guard every run failed at boot).
Scorers and thresholds unchanged. Scorer EXPECT (nav states) was NOT changed, hence INVALID verdicts (see SCORES.md).

Runs: runs/pretest_s0, runs/seed1..3 (flight.ulg, run.json, px4.log, *.stdout), ignored by git via .gitignore.
