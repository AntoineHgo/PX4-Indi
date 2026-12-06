Purpose: wire the per-motor gain estimate into the INDI allocator and module (Q57 step 2, CODE2).

Model sonnet, effort high, foreground. Leaf P6.FW.GAP.CODE2. Same shape as design/gap_code1_brief.md.

Read first: DECISIONS.md "D-Q57-GAP" (line ~1949), design/q57_literature.md lines 28-50 (option B corrected,
update and hold rules), results/p6_fw_gap_code1/CODE1.md (what CODE1 built and left out).

Worktree /tmp/indi_pr_control, branch pr/indi-control, HEAD c9dbfd53f2 (CODE1, local, not pushed: do not push).
Unit-test build /tmp/indi_pr_control_build_s293, PYTHONPATH=/tmp/indi_pr_pydeps. Builds and SITL only in Docker
(indi_project/docker/run.sh, used in place); never write under indi_project/.

Scope (src/modules/mc_indi_control only; every stock module stays at zero diff against main):
1. IndiAllocator: allocate in output space. Per-motor limits become [g_i u_min, g_i u_max]; the command sent to
   motor i is u_out_i / g_i. Saturation priority (roll/pitch > yaw > thrust) unchanged. Measured torque and thrust
   stay on the same B (u_meas is already output space).
2. Frozen-onset restore (q57_literature item 3, missing in CODE1): on a stale or frozen flag onset for motor i,
   restore g_i to its value from about 0.6 s earlier (a small ring of past g_i). Test it, break-check it.
3. McIndiControl: call updateGain() every cycle with the hold inputs CODE1 defined; resetGain() on mode entry
   (restart counts as entry); new parameter MC_INDI_GAIN_TC (time constant of the two LPFs, default 0.3 s, range
   0.1-2.0, in mc_indi_control_params.yaml, PX4 parameter yaml style); g_i of the 4 motors in the module's status
   topic (msg field, units in the comment).
4. Tests: closed-loop 0.7 motor through allocate() + command(): steady attitude error and tilt return to the nominal
   value (gap removed); nominal motors keep g_i at 1 +- 0.02; output limits scale with g_i. Break-check each new
   behaviour once (u/g removed, limits not scaled, restore removed), restore with git checkout.
5. `make format` (or astyle on the changed files) clean, confirmed by its output. Unit tests all pass. SITL
   px4_sitl_indi builds.

Constraints: F-10 (upstream PX4 style, short comments that say what the code does not show, no project ids, paths,
"gate", "freeze", session or decision ids; explicit names with units). Separate commits for the allocator, the
module wiring/param/msg, and tests if natural; conventional commits, trailer `Assisted-by:` only. No change to gyro
filters, gains or other defaults.

Write as you go into results/p6_fw_gap_code2/CODE2.md (feat/indi-flight checkout, path relative to indi_flight/):
changes, test list, break-check table, format and build output, commit shas, anything not done or unverified.
Return a summary under 15 lines.
