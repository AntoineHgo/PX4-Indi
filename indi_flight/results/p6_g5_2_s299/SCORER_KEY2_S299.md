# Second-key review of two scorer changes (S299)

Commits: 407b682a03 (G5.3 hold --nav-state), d7c38228aa (G5.2 --steps). Read-only review, no code edited.

## Default paths
- Self-tests (run as scripts, pytest is not installed): test_g53_hold_check, test_g52_check, test_g51_g52_key2, test_g51_check all OK.
- 407b682a03: without the argument the nav_state is 4 in both keys (check, key2). Only the validity state set and the hold-edge diagnostic change. Default run on s1 gives INVALID (nav 23), as expected.
- d7c38228aa: every --steps branch is guarded by `steps`/`stp`. Without it the old code path runs.

## New path (--steps), against D-G52-SP and GATES G5.2
- Overshoot sign: max(0, s.max - d), s along the commanded direction (z: up = -dir_z), measured from the start at t_on. This matches the commanded end point, d = 2 m z / 3 m x.
- Window: release to release + 6 s in both keys. Key 1 cuts the z window at the x edge, which is later, so no difference.
- Settle band: key 1 z uses max(2 % d, 0.10 m), x uses 2 %. Key 2 uses 2 % for both.
- Measured d only feeds validity (d >= 1 m z, 2 m x). Both keys do this. The commanded d is used for overshoot and settle.
- nav_state is taken from steps.json (23) over t_on(z) to the end of the last step window (+6 s) in both keys.
- Time base: steps.json times are ULog sim seconds. Key 1 and key 2 both compare them with timestamp * 1e-6 of vehicle_local_position_groundtruth and vehicle_status, so the base matches.
- Independence: the two scorers share no code (key 2 imports only numpy, pyulog, stdlib).

## Known difference, key 2 z settle (plain 2 %)
- It predates d7c38228aa. g51_g52_key2.py step_metrics(band=0.02) is identical in d7c38228aa^.
- It can change a verdict. For d = 2 m the plain band is 0.04 m, narrower than Q10 B's 0.10 m, so key 2 settle >= key 1 settle. A run with key 1 settle <= 4 s and key 2 settle > 4 s would be PASS on key 1 and FAIL on key 2.
- It does not change the verdict on s1: z settle is 2.30 s (key 1) vs 3.015 s (key 2), both <= 4 s. The s1 row fails anyway on the overshoot.

## Findings
- BLOCKER: none.
- MAJOR: none.
- MINOR: key 2 z settle does not apply Q10 B. Either add the band to key 2 or note in the gate evidence that key 2 is the stricter reading.
- MINOR: key 2 --steps requires the "x" key to be absent or complete. A missing "x" is silently treated as a z-only run, not as invalid. The same holds for key 1.
- MINOR: g53_hold_key2.py rewrites key2_g53_hold.txt next to the run dirs on every call (existing behaviour). A single-run re-score overwrites the 3-run file. I restored it with git checkout after my check.

## Re-score
- results/p6_g5_3h_s299/s1, both keys with --nav-state 23: PASS, rms 0.0562 m, max 0.0931 m, nav [23]. Committed scores match: yes.
- results/p6_g5_2_s299/s1 with steps.json:
  - Key 1: z os 0.436 / settle 2.301 (band 0.10), x os 0.717 / settle 5.807, FAIL.
  - Key 2: z os 0.436 / settle 3.015, x os 0.717 / settle 5.807, nav 23 only, LOC none, FAIL.
  - Committed: scores.txt and g52_check.json agree (0.436, 2.30, 0.717, 5.81). Match: yes.
