# P17 jerk feedforward fix: pretest (uncommitted worktree /tmp/indi_pr_control, pr/indi-control)

- px4 binary sha256 prefix: 330df79b (p16: cdb0d9c4), recorded in both run.json.
- Unit tests (/tmp/run_p16.sh): ctest 11/11 binaries passed, 328 TEST cases in the module sources excluding IndiRateControlTest.
  The wrapper does not build or run IndiRateControlTest.
- Test compile fix: SetpointHoldTest.cpp FreshSetpointIsFollowedWithItsFeedforward used an undeclared `trajectory`; expectation is now `kSecond_us - 50000`.
- Break check (keep old jerk on unchanged sample): JerkEndsWithTheSetpointRampAtAnyPhase FAILED, also JerkBackwardDifferenceAndHold.
  Source restored byte-identical (cmp), tests rebuilt 11/11 green.
- astyle (Tools/astyle/check_code_style.sh, changed .cpp/.hpp) and git diff --check: clean.
- Flights rc 0, raw build/p17_step/pre/, scores build/p17_step/score/.

Jerk 4, seed 1. Gate: overshoot <= 5 %, settle <= 450 ms. p16 -> p17.

| quantity | roll p16 | roll p17 | pitch p16 | pitch p17 |
|---|---|---|---|---|
| key 1 overshoot % (origin) | 15.01 | 6.76 | 23.45 | 6.57 |
| key 1 settle ms, filtered (origin) | never | never | never | 590 |
| key 1 settle ms, unfiltered (origin) | - | 651 | - | 596 |
| key 2 overshoot % (origin) | 15.01 | 6.76 | 23.45 | 6.57 |
| key 2 settle ms (origin) | 701 | 646 | 700 | 594 |
| gap % key 1 / key 2 (origin) | -6.37 / -6.24 | -6.49 / -6.38 | -7.18 / -7.08 | -7.16 / -7.08 |
| CG key 1 overshoot % | 6.09 | 0.39 | 10.53 | 0.03 |
| CG key 1 settle ms | never | never | never | never |
| CG key 2 overshoot % | 6.09 | 0.39 | 10.53 | 0.03 |
| CG key 2 settle ms | 708 | 629 | 722 | 576 |
| verdict origin and CG, both keys | FAIL | FAIL | FAIL | FAIL |

CG values: bench/key2_step_cg_check.py (position method), r_z fit -0.0648 m on all four runs.
One seed per axis; G2.STEP_RP is not re-established by this pretest.
