# P6.G5.7 AMEND re-score with the conformance scorers (S334, D-AUTO-B-G57)

Same S327 logs (`results/p6_g5_7_s327/runs/*/flight.ulg`), scorers changed per `DECISIONS.md` D-AUTO-B-G57 (see `CONFORMANCE_DIFF_S334.md`). Limits unchanged: thrust step <= 20 % of hover, attitude jump <= 5 deg, every edge. For every edge touching INDI (I = nav_state 23) the attitude figure is the N1 truth-tilt jump and the thrust step is the N1/N4 one on the mean actuator_motors collective. Key 1 = `bench/g57_check.py --validity leaveP`, key 2 = `bench/g55_g57_key2.py g57`. Speed = truth horizontal speed at the edge (key 1); the >= 1.5 m/s rule applies only to edges leaving P or M (marked `rule`), the others are reported only.

## pretest_s0

| # | edge | speed m/s | speed rule | attitude jump key1 / key2 (deg) | thrust key1 / key2 (% hover) | edge verdict key1 / key2 | agree |
|---|---|---|---|---|---|---|---|
| 1 | P>I | 2.16 | rule: ok | 0.74 / 0.74 | 8.60 / 8.60 | PASS / PASS | yes |
| 2 | I>P | 0.32 | report only | 0.31 / 0.31 | 0.11 / 0.11 | PASS / PASS | yes |
| 3 | P>I | 1.64 | rule: ok | 1.05 / 1.05 | 4.63 / 4.64 | PASS / PASS | yes |
| 4 | I>H | 0.25 | report only | 0.24 / 0.24 | 0.82 / 0.82 | PASS / PASS | yes |
| 5 | H>I | 0.01 | report only | 0.00 / 0.00 | 0.63 / 0.63 | PASS / PASS | yes |
| 6 | I>A | 0.02 | report only | 0.05 / 0.05 | 1.03 / 1.03 | PASS / PASS | yes |
| 7 | A>I | 0.01 | report only | 0.01 / 0.00 | 0.42 / 0.42 | PASS / PASS | yes |
| 8 | I>S | 0.01 | report only | 0.03 / 0.03 | 0.13 / 0.13 | PASS / PASS | yes |
| 9 | S>I | 0.00 | report only | 0.00 / 0.00 | 1.21 / 1.21 | PASS / PASS | yes |
| 10 | I>P | 0.04 | report only | 0.11 / 0.11 | 1.16 / 1.16 | PASS / PASS | yes |

Row verdict pretest_s0: key 1 **PASS** (valid True, sequence indi, speed-rule edges fast 2/2, LOC False, thrust_ok True, tilt_ok True); key 2 **PASS**; per-edge agreement all 10; verdicts agree True.

## seed1

| # | edge | speed m/s | speed rule | attitude jump key1 / key2 (deg) | thrust key1 / key2 (% hover) | edge verdict key1 / key2 | agree |
|---|---|---|---|---|---|---|---|
| 1 | P>I | 2.14 | rule: ok | 0.56 / 0.56 | 7.94 / 7.94 | PASS / PASS | yes |
| 2 | I>P | 0.31 | report only | 0.23 / 0.23 | 0.73 / 0.73 | PASS / PASS | yes |
| 3 | P>I | 1.65 | rule: ok | 0.95 / 0.95 | 4.17 / 4.17 | PASS / PASS | yes |
| 4 | I>H | 0.22 | report only | 0.28 / 0.28 | 1.04 / 1.04 | PASS / PASS | yes |
| 5 | H>I | 0.05 | report only | 0.07 / 0.07 | 0.10 / 0.10 | PASS / PASS | yes |
| 6 | I>A | 0.04 | report only | 0.01 / 0.01 | 0.44 / 0.44 | PASS / PASS | yes |
| 7 | A>I | 0.02 | report only | 0.00 / 0.00 | 0.33 / 0.33 | PASS / PASS | yes |
| 8 | I>S | 0.04 | report only | 0.02 / 0.02 | 0.15 / 0.15 | PASS / PASS | yes |
| 9 | S>I | 0.01 | report only | 0.00 / 0.00 | 0.53 / 0.53 | PASS / PASS | yes |
| 10 | I>P | 0.02 | report only | 0.01 / 0.01 | 0.21 / 0.21 | PASS / PASS | yes |

Row verdict seed1: key 1 **PASS** (valid True, sequence indi, speed-rule edges fast 2/2, LOC False, thrust_ok True, tilt_ok True); key 2 **PASS**; per-edge agreement all 10; verdicts agree True.

## seed2

| # | edge | speed m/s | speed rule | attitude jump key1 / key2 (deg) | thrust key1 / key2 (% hover) | edge verdict key1 / key2 | agree |
|---|---|---|---|---|---|---|---|
| 1 | P>I | 2.16 | rule: ok | 0.64 / 0.64 | 7.94 / 7.96 | PASS / PASS | yes |
| 2 | I>P | 0.31 | report only | 0.21 / 0.21 | 1.61 / 1.61 | PASS / PASS | yes |
| 3 | P>I | 1.64 | rule: ok | 0.89 / 0.89 | 4.32 / 4.33 | PASS / PASS | yes |
| 4 | I>H | 0.25 | report only | 0.19 / 0.19 | 0.15 / 0.15 | PASS / PASS | yes |
| 5 | H>I | 0.05 | report only | 0.05 / 0.05 | 0.16 / 0.16 | PASS / PASS | yes |
| 6 | I>A | 0.03 | report only | 0.06 / 0.06 | 0.90 / 0.90 | PASS / PASS | yes |
| 7 | A>I | 0.02 | report only | 0.00 / 0.00 | 0.32 / 0.33 | PASS / PASS | yes |
| 8 | I>S | 0.02 | report only | 0.02 / 0.02 | 0.03 / 0.04 | PASS / PASS | yes |
| 9 | S>I | 0.01 | report only | 0.00 / 0.01 | 0.06 / 0.06 | PASS / PASS | yes |
| 10 | I>P | 0.02 | report only | 0.00 / 0.00 | 0.41 / 0.41 | PASS / PASS | yes |

Row verdict seed2: key 1 **PASS** (valid True, sequence indi, speed-rule edges fast 2/2, LOC False, thrust_ok True, tilt_ok True); key 2 **PASS**; per-edge agreement all 10; verdicts agree True.

## seed3

| # | edge | speed m/s | speed rule | attitude jump key1 / key2 (deg) | thrust key1 / key2 (% hover) | edge verdict key1 / key2 | agree |
|---|---|---|---|---|---|---|---|
| 1 | P>I | 2.14 | rule: ok | 0.55 / 0.55 | 7.41 / 7.42 | PASS / PASS | yes |
| 2 | I>P | 0.32 | report only | 0.04 / 0.04 | 0.85 / 0.85 | PASS / PASS | yes |
| 3 | P>I | 1.64 | rule: ok | 0.97 / 0.97 | 4.30 / 4.30 | PASS / PASS | yes |
| 4 | I>H | 0.23 | report only | 0.10 / 0.10 | 0.76 / 0.76 | PASS / PASS | yes |
| 5 | H>I | 0.04 | report only | 0.03 / 0.03 | 0.27 / 0.27 | PASS / PASS | yes |
| 6 | I>A | 0.02 | report only | 0.02 / 0.02 | 1.48 / 1.48 | PASS / PASS | yes |
| 7 | A>I | 0.01 | report only | 0.01 / 0.00 | 0.09 / 0.09 | PASS / PASS | yes |
| 8 | I>S | 0.01 | report only | 0.03 / 0.03 | 0.11 / 0.11 | PASS / PASS | yes |
| 9 | S>I | 0.01 | report only | 0.00 / 0.00 | 0.22 / 0.22 | PASS / PASS | yes |
| 10 | I>P | 0.03 | report only | 0.07 / 0.07 | 1.06 / 1.06 | PASS / PASS | yes |

Row verdict seed3: key 1 **PASS** (valid True, sequence indi, speed-rule edges fast 2/2, LOC False, thrust_ok True, tilt_ok True); key 2 **PASS**; per-edge agreement all 10; verdicts agree True.

## Worst values per edge type (all four runs, both keys)

| edge type | max attitude jump (deg) | max thrust step (% hover) | max speed (m/s) |
|---|---|---|---|
| entry from P | 1.05 | 8.60 | 2.16 |
| exit to P | 0.31 | 1.61 | 0.32 |
| exit to H/A/S | 0.28 | 1.48 | 0.25 |
| entry from H/A/S | 0.07 | 1.21 | 0.05 |

## Overall: **PASS** (pretest_s0 PASS/PASS, seed1 PASS/PASS, seed2 PASS/PASS, seed3 PASS/PASS); key 1 / key 2 agree on every edge: True.

## Exit-edge thrust NOT COMPUTED (S327): cause

Probe of `runs/seed1/flight.ulg`: `vehicle_thrust_setpoint` has no sample in the 2 s before each exit edge from INDI (last sample 1.99-2.00 s
before the edge, i.e. before the INDI entry), because `mc_indi_control` does not publish it. The pre-edge window [e-0.1, e) is empty, its
mean is NaN. Scorer defect, not a vehicle fault. Fix: for every edge touching nav_state 23 the thrust step uses the N1/N4 definition on the
mean `actuator_motors` collective (160 samples per 0.1 s pair, present on both sides of every edge), same windows, same hover, same 20 % limit.
Side finding of the same defect: on INDI entry edges the old after-window held only 8 residual stock samples (88 in +-0.1 s), so the old
entry thrust (0.0-0.3 % of hover) was not a measurement; the motors-based entry steps are 4.2-8.6 % on P>I and <= 1.5 % elsewhere. Key 2 additionally
swallowed the NaN in `max()` (max(0.0, nan) = 0.0), so its exit edges were silently absent from the worst value; now NaN counts as FAIL.
