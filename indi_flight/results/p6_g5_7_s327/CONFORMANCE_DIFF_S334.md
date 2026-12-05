# Conformance diff S334 (D-AUTO-B-G57)

Files changed (uncommitted; not pinned by any freeze hash: bench/chain_freeze.sha256 does not exist; none is called by results/p6_q50_refly_s334/chain.sh):

- bench/g57_check.py (key 1): EXPECT_INDI, INDI edges scored with n1n4_edges._tilt_jump / _thrust, speed rule only for P/M sources, per-edge speed_rule/speed_ok, lazy import of n1n4_edges (it imports g57_check)
- bench/g55_g57_key2.py (key 2): independent indi_edge_metrics, INDI sequence, actuator_motors loaded, NaN edges counted as FAIL, same speed rule
- bench/tests/test_g57_indi_conformance.py (new): synthetic self-test, 9 tests, break-checked against the HEAD scorers
- GATES.md: 8-line 'Scorer conformance (S334, D-AUTO-B-G57)' note at the end of section 5 (G5)
- results/p6_g5_7_s327/SCORES_S334.md (new): re-score, both keys; this file (new)

Not touched: limits, thresholds, bench/n1n4_edges.py, run_scenario.py, drivers.

`git diff --stat` (tracked files of this change; the chain-owned results/p6_q50_refly_s334/status.txt is excluded):

```
 indi_flight/GATES.md              |  8 +++++
 indi_flight/bench/g55_g57_key2.py | 65 +++++++++++++++++++++++++++++++--------
 indi_flight/bench/g57_check.py    | 63 ++++++++++++++++++++++++++++++-------
 3 files changed, 112 insertions(+), 24 deletions(-)
```

New untracked: bench/tests/test_g57_indi_conformance.py, results/p6_g5_7_s327/SCORES_S334.md, results/p6_g5_7_s327/CONFORMANCE_DIFF_S334.md.
