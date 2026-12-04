# N1/N4 truth-tilt step: targeted re-check (commit 3c8d4328d4, bench/n1n4_edges.py `_tilt_jump`)

Verdict: no BLOCKER, no MAJOR. Two MINOR notes. Nothing committed, firmware untouched.

## Code against specification (bench/n1n4_edges.py:106-113, caller :213-216)
- Window bounds: `mean_in` (:66) uses `a <= t < b`; after = [te, te+0.1), before = [te-0.1, te). Matches the spec, edge sample
  belongs to the after window. THR_WIN = 0.1 (:39).
- Tilt: `zaxis` (:46) takes q as w,x,y,z, z component = 1-2(x^2+y^2) = R[2,2]; tilt = degrees(arccos(clip(.,-1,1))). Correct
  body-z-from-vertical angle, deg, and sign-free (so NED/ENU does not matter; the angle from the vertical axis is the same).
- Time base: att comes from `vehicle_attitude_groundtruth` (:263) when both truth topics are logged; stamps via `_t` = timestamp_sample
  if all > 0 (equal to timestamp in this log). Edge time te = vehicle_status.timestamp of the nav_state change (same ULog clock).
- abs: yes (:112). NaN path: either window with 0 samples -> NaN (:112-113); the caller flags any non-finite criterion in `bad_data`
  -> verdict NOT-COMPUTED (:226-227); NaN <= 5 is False, so it cannot PASS. Not-finite is checked before PASS.
- Exit edge: same call `_tilt_jump(att, te)` for kind == "exit" with te = new-state timestamp (23 -> next), for the N4 criteria (:213-216);
  matches D-N4-TILT. Limit TILT_LIM = 5.0 (:36).

## Findings
- MINOR 1 (:106-113, :43): a window with a single truth sample passes (`na >= 1`); the thrust step requires MIN_WIN_SAMPLES = 3.
  Spec only says "empty window -> NaN", so this is in spec; truth runs at 800 Hz (70 samples/window here), so no practical risk.
- MINOR 2 (:243-244, :255): the fallback to estimator attitude when truth topics are missing is silent in the verdict
  (`source` is recorded per edge, `d["truth"]`) although the spec says "ground-truth". Gate use should read `source == "truth"`.
- Not an issue: a truth log that ends before te+0.1 gives NaN, not PASS (test below).

## Self-tests
`cd indi_flight/bench/tests && python3 test_n1n4_edges.py`: 24 run, 24 ok, 0 failed. Relevant:
`test_tilt_jump_is_truth_window_step_q40b` (6 deg FAIL value 6.0, 2 deg PASS value 2.0, drop of 6 deg FAIL = abs, no sample after the
edge -> NOT-COMPUTED with "tilt" in not_computed), `test_exit_tilt_limit`.

## Real log: S287 pre-test (flight/rootfs/fs/log/2026-12-04/02_56_43.ulg, 131 MB, still present, pr/indi-control 746546e2fd)
`python3 bench/n1n4_edges.py <log> --md`: overall PASS, mode id 23, hover 0.137, 2 scored edges, 1 skipped (disarm fallback 18>23 @104.99).
| edge | t [s] | transition | tilt jump | limit | verdict |
| N1 | 62.147 | 4>23 | 0.0171 deg | 5 | PASS (thrust 0.048 %, dip 0.0006 m, no LOC) |
| N4 | 97.137 | 23>18 | 0.0603 deg | 5 | PASS (thrust 6.28 %, silent, single publisher) |
Note: the README (0.27 / 0.11 deg) and the stored n1n4_s287.md (0.499 / 0.189 deg) came from the older tilt error measure, not this step.

## Hand check (independent script, full rotation matrix R, tilt = angle(R[:,2], [0,0,1]), scratchpad hand.py)
N1 @62.1475: 70 samples before, 72 after; mean tilt after 0.249502 deg, before 0.232347 deg, |diff| 0.017156 deg (scorer 0.0171).
N4 @97.1375: 77 before, 70 after; 0.229904 vs 0.169543 deg, |diff| 0.060362 deg (scorer 0.0603). Both agree.

## Unverified
- Only one flight scored here (hover, tilts below 0.3 deg), so the scorer's behaviour on a real large jump (near 5 deg) is covered by
  the synthetic tests only. The other S287 logs (flight2, flight2_s4) were not re-scored.
