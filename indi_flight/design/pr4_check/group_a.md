# Group A: PR #4 findings 1 and 4 (allocator saturation)

Commit 9a852bf8b7 on pr/indi-control-upstream (/tmp/indi_upstream), on top of 20ef24f7a2. Not pushed.
`fix(mc_indi_control): allocate the absolute torque from a zero base`, trailer `Assisted-by` only.

## Diff
- IndiControlCycle.cpp `updateRate()`: the allocator input has `u_meas` zero, `torque_increment = torque_cmd`,
  `thrust_z_increment = -thrust` (absolute). The filtered-base clamp stays only to compute `output.thrust_z_increment`,
  which keeps its meaning in `indi_control_status.thrust_increment` (target minus filtered base).
- IndiAllocator.cpp: `largestScaleThatFits` takes a start interval; new `largestScaleInBetween`: when scale 0 and 1 do not
  fit, scan 7/8..1/8 from the top for a fitting scale and bisect up to the next grid point; 0 only if none fits.
- IndiAllocator.hpp: header comment mentions the zero base. No gain, default or parameter change.
- Style: `Tools/astyle/check_code_style.sh` on the 3 files: clean (make format needs prek, not used).

## Numbers (before 20ef24f7a2 / after), PR_TREE=/tmp/indi_upstream, logs in /tmp/pr4out/{before,after}
- allocator_calls: yaw-saturated base, nonzero-base call unchanged (s_rp 0: the allocator still honours a base it is given).
  Roll reversal, nonzero base (finding 4): roll cmd +0.331/+0.311/+0.274/+0.261 -> -0.261 at 0/20/100/500 ms
  (s_rp 0.83/0.71/0.14/0.00). Zero base row (what the cycle now sends): -0.261, s_rp 0.65 (roll scale 1 for the
  absolute request: "zero base, same target" row s_rp 1.000 before and after).
- yaw_gust_sweep (default CYCLE=tree, so PR and FIXED columns are both the tree): 20 rad/s2 gust, yaw 45/90/172 deg
  max tilt 20.4/40.2/51.3 -> 2.4/2.4/2.4 deg; no-authority time 100/274/382 -> 0 ms. 5-inch row 8.5 -> 8.5 deg.
- random_upsets: x500 not recovered 2/2/2/4 of 200 -> 0/0/0/0 (worst height loss 290 m -> 12 m); quad5in 0/0 -> 0/0.
- unsaturated_sync: max |B u_state - torque_cmd| 8.2e-08 -> 6.7e-08, thrust 8.9e-08 -> 6.0e-08 (unchanged ~1e-7).
  Frequency rows identical. Unsaturated cycle count 3926 -> 3942 (a few cycles that saturated before no longer do).
- sanity: same shape, takeoff transient differs slightly (tilt at 1 s 10.32 -> 10.70 deg), settles identical (0.00 at 6 s).
- wind_steady_state: identical (cases 0/1 differ only by the sign of -0.000).

## Latch cases (D-PR3-C2, D-PR3-C2F)
No existing program covered them. New: bench/pr4_review/alloc/latch_cases.cpp (in the bookkeeping repo, uncommitted).
Allocator level (gain 0.8, measured 0.95): roll +0.1 honoured with all motors over gain, roll -0.1 honoured with
one motor over gain. Cycle level (gain 0.8, measured 0.95, roll disturbance): delivered roll = rate-law torque (2e-8).
Result: passes before (20ef24f7a2) and after. Deliberate break: allocator base unclamped
(`base(i) = input.u_meas(i)`) -> FAIL on the one-motor case (roll change -0.018 against -0.1). The all-motors case
does not catch that break (uniform state has no roll component). 

## Unverified / limits
- The cycle-level check (D-PR3-C2F) does not catch an unclamped feedback torque: with the zero base the delivered torque no
  longer depends on the feedback base, so that invariant now holds by construction. Also not caught on the old tree
  with the break (the uniform 0.95 state has no roll component); a non-uniform state saturated in the sim, dropped.
- No module unit tests exist in the tree (no test files for mc_indi_control); full SITL build and flights not run.
- Closed-loop numbers are the reviewer's rigid-body programs, no noise, not gate evidence.
- Finding 4 is exercised only by the allocator_calls nonzero-base row; with the zero base scale 0 always fits in the cycle.
- The scan misses a feasible interval narrower than 1/8 of the scale range that lies between grid points.
- `indi_control_status.thrust_increment` is unchanged in meaning; `torque_increment` already came from the rate loop.
