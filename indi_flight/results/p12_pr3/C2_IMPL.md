# C2 implementation notes (S482), worktree /tmp/indi_pr_control, branch pr/indi-control, parent dca7f77a40

## Plan
1. IndiAllocator::allocate(): base clamped per motor into [0, gain_i] (after the non-finite fix). torque_meas /
   thrust_z_meas still B * (finite-fixed, unclamped) u_meas.
2. Order as stock airmode-disabled: roll/pitch + thrust request mixed together (yaw 0); collective only reduced
   (minimal reduction that puts every motor under gain_i, may go below the base collective); if no reduction fits
   (a motor under 0 at the same time) roll/pitch scaled (bisection, feasibility = exists reduction >= 0);
   then yaw mixed with the upper bound extended by 15% of the range (stock MINIMUM_YAW_MARGIN), yaw scaled (bisection),
   then the collective reduced again for the remaining excess.
3. Output: scale_thrust = applied/requested absolute collective thrust (1 when not reduced), thrust_unachieved =
   collective reduced. saturated = clipped || collective reduced || yaw < 1 || rp < 1 (same as before, gain learning
   unchanged). No change in McIndiControl.cpp (status fields keep their names and ranges).
4. Position loop: thrust ceiling MPC_THR_MAX, floor MPC_THR_MIN, horizontal margin MPC_THR_XY_MARG.
5. Tests, break-checks, format, commit.
