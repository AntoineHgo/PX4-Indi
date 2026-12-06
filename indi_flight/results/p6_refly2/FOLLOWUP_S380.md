# p6_refly2 follow-up (S380): G2.ACCEL xy, G2.STEP_RP, G2.STEP_YAW

Script: indi_flight/results/p6_refly2/chain_followup.sh (binary sha prefix 0986b4b7, runner indi_flight/bench/run_wt_control.sh, Docker only).
Output: build/p6_refly2/<cell>.ulg (symlink to build/p6_refly2/work/<cell>/); status: indi_flight/results/p6_refly2/status_followup.txt.

Cells (16). The s337 folder does NOT hold these cells (its README says they were not flown there); sources are the S341 and S343 folders:
- G2.ACCEL xy (7), source p6_g2_accel_xy_s341 README + drive p6_g2_accel_z_s318/drive.py: x amp1.0 s1 (pre-test), x amp1.0 s2, s3, x amp2.0 s1, y amp1.0 s1, s2, s3. Timeout 600 s.
- G2.STEP_RP (6), source p6_g2_step_rp_s343 step_fly.sh + step_drive.py: roll s1-3, pitch s1-3. Timeout 420 s.
- G2.STEP_YAW (3), source p6_g2_step_yaw_s343 step_drive.py (axis yaw): s1-3. Timeout 420 s.

Pre-test: g2accel_x_amp1.0_s1 (first cell), rc=0 ok=yes, wall 57 s, ulg 181 MB, flight ran to disarm (sim_t 148 s, "OK"). Passed; the rest was started.
A first attempt failed before any flight (duplicate python3 in the call, rc=2, 1 s); that line was removed from status_followup.txt.

Background: PID 2684280 (bash chain_followup.sh), console build/p6_refly2/followup_console.log, started 20:41 local.
Resume (skips cells with an existing flat .ulg or rc=0 ok=yes status): from repo root,
  nohup indi_flight/results/p6_refly2/chain_followup.sh > build/p6_refly2/followup_console.log 2>&1 < /dev/null &
Filter to one cell: indi_flight/results/p6_refly2/chain_followup.sh '^g2step_roll_s1$'

Expected duration: about 1 min per flight plus Docker start, so roughly 15-20 min for the 15 remaining cells (estimate, not measured beyond the pre-test).
Caveat: the source STEP flights used binary sha 356c9d3a (their step_fly.sh checks it); this follow-up uses 0986b4b7 as instructed, so STEP cells are on a different binary from their S343 versions.
