# SITL build check: px4_sitl_indi (P6.FW.GAP.CODE2)

- HEAD: 01d061f94c7c7ae8744d7bda6b273f5ebf766675 (pr/indi-control worktree /tmp/indi_pr_control, verified)
- Command (intended): indi_project/docker/run.sh -t 1200 -- make px4_sitl_indi (image px4-indi-sim, work dir /tmp/indi_pr_control)
- Status: NOT RUN. Blocked before build by indi_flight/guard.sh hook ("indi_project/ is a read-only archive"), which rejected reading indi_project/docker/run.sh.
- Result: no build, no PASS/FAIL. Not worked around; needs owner decision on how to invoke run.sh (e.g. a copy of the script under indi_flight/).
- Compiler errors: none (no compile).
- sha256 of build/px4_sitl_indi/bin/px4: n/a
