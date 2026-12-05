# hole_report.py crash fix (S338), scorer conformance, owner directive 2026-12-05 rule B (i)

## Cause
Not yaw-specific. `hole_report.indi_windows` (A-64 arming gate) did `np.where(arming_state == ARMED, nav_state, -1)` with
`nav_state` a uint8 ULog column. numpy >= 2 (Docker scorer image, 2.5.4) refuses the Python int -1 for uint8:
`OverflowError: Python integer -1 out of bounds for uint8`. Host numpy 1.26 promoted to int16, which is why it once worked.
Reproduced on yaw_amp0.003 and on 3 g2_rate_s330 logs (roll_800_s1, pitch_400_s2, yaw_800_s1): all crash before the fix, so roll/pitch
in this image crashed too (p6_g2_rate_s329/s333 READMEs record the same error). The self-test did not catch it because it passes int lists.

## Fix (commit e7ab756da0)
`ns = np.asarray(nav_state).astype(np.int64)` in `indi_windows` (1 line). Self-test `tests/test_hole_report.py` S338a/b use uint8 columns.
Not pinned by any chain (no chain_freeze.sha256 or chain.sh references it), edited in place.

## Before / after
- Self-test: old code -> `OverflowError` at the new uint8 case; new code -> `ALL PASS` (incl. S338a, S338b). Old code is hole_report.py at 85c247811d.
- Roll/pitch/yaw outputs unchanged: old `indi_windows` run under numpy 1.26 on the raw vehicle_status arrays of roll_800_s1, pitch_400_s2,
  yaw_800_s1 gives the same windows as the new code under numpy 2.5.4 (3/3 identical). Nothing else in the file changed. (A full
  byte-for-byte report diff before/after is impossible in the image: the old code crashes there.)
