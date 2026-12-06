# Brief: P6.FW.GAP.CODE1 (launch as-is: model sonnet, effort high, foreground)

Purpose: add the per-motor command-gain estimate to the INDI allocator so a weak motor stops causing loss of control.

- Read DECISIONS.md section "## D-Q57-GAP" (line ~1949) and design/q57_literature.md (method). Owner rule F-10
  (MISSION.md) applies to every line you write: upstream PX4 style, short comments, no project ids or paths.
- Work in the worktree /tmp/indi_pr_control (branch pr/indi-control), class IndiAllocator in
  src/modules/mc_indi_control. Scope of this step ONLY: the per-motor gain estimate g_i (measured u vs actuator-model
  u, low-pass with time constant tau_g, hold rules of D-Q57-GAP) as pure logic, plus unit tests: nominal g_i -> 1,
  one motor at 0.7 -> g_i -> 0.7 in a closed-loop test, hold while saturated or rpm stale. Break-check each test (break
  the behaviour, see the test fail, restore). NOT in scope: output-space limits, u/g on the sent command, new
  parameter, status field (step CODE2).
- Unit-test build: /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps. `make format` clean.
- Commit on pr/indi-control (conventional commit, `Assisted-by:` trailer only), do not push.
- Write progress as you go to indi_flight/results/p6_fw_gap_code1/CODE1.md (what changed, test names, break-check
  results, commit sha). Return 5 lines: sha, tests passing, break-checks, anything unverified.
