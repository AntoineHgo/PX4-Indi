# P6.G5.7 AMEND: 10 edges with INDI mode (S327)

Sequence P->I, I->P, P->I, I->H, H->I, I->A, A->I, I->S, S->I, I->P (I = INDI nav_state 23). Limits: thrust step <= 20 % of hover,
attitude jump <= 5 deg, every edge. Pre-test `pretest_s0` (seed 0) plus seeds 1-3. Raw logs in `runs/` (not committed).

Scorer verdicts as produced: both keys print `INVALID` for all four runs because the scorer `states_ok` check (EXPECT list of
the S139 sequence, no nav_state 23) fails. Per-edge values below are reported anyway. Thrust is NOT COMPUTED on the 5 edges that
leave INDI (setpoint NaN in both keys; cause not verified).

Key 1 = `bench/g57_check.py` (validity leaveP), key 2 = `bench/g55_g57_key2.py g57`. Edge numbering: 1 P->I, 2 I->P, 3 P->I,
4 I->H, 5 H->I, 6 I->A, 7 A->I, 8 I->S, 9 S->I, 10 I->P. Speed = truth horizontal speed at the edge (key 1).

## Per seed per edge: attitude jump (deg) key1 / key2, thrust step (% hover) key1 / key2

| edge | speed (m/s) pre / s1 / s2 / s3 | attitude key1 / key2 (pre) | s1 | s2 | s3 | thrust (pre) | s1 | s2 | s3 |
|---|---|---|---|---|---|---|---|---|---|
| 1 P->I | 2.2 / 2.1 / 2.2 / 2.1 | 33.08 / 34.31 FAIL | 32.25 / 33.25 FAIL | 32.78 / 33.35 FAIL | 33.08 / 33.64 FAIL | 0.0 / 0.01 PASS | 0.2 / 0.19 | 0.2 / 0.24 | 0.3 / 0.25 |
| 2 I->P | 0.3 | 0.87 / 0.87 PASS (edge exits I) | 0.91 / 0.92 | 0.88 / 0.88 | 0.78 / 0.78 | NOT COMPUTED | NC | NC | NC |
| 3 P->I | 1.6 | 27.03 / 28.33 FAIL | 26.37 / 27.49 FAIL | 27.43 / 28.41 FAIL | 26.88 / 28.19 FAIL | 0.0 / 0.00 PASS | 0.3 / 0.27 | 0.0 / 0.04 | 0.0 / 0.01 |
| 4 I->H | 0.3 | 2.81 / 2.81 PASS | 2.86 / 2.86 | 2.93 / 2.93 | 2.86 / 2.86 | NC | NC | NC | NC |
| 5 H->I | 0.0 | 0.15 / 0.04 PASS | 0.74 / 0.67 | 0.70 / 0.70 | 0.63 / 0.64 | 0.0 / 0.04 PASS | 0.0 / 0.01 | 0.0 / 0.02 | 0.0 / 0.01 |
| 6 I->A | 0.0 | 0.04 / 0.04 PASS | 0.03 / 0.03 | 0.03 / 0.03 | 0.03 / 0.03 | NC | NC | NC | NC |
| 7 A->I | 0.0 | 0.17 / 0.17 PASS | 0.41 / 0.41 | 0.27 / 0.27 | 0.15 / 0.15 | 0.0 / 0.00 PASS | 0.0 / 0.02 | 0.0 / 0.02 | 0.0 / 0.03 |
| 8 I->S | 0.0 | 0.00 / 0.02 PASS | 0.00 / 0.02 | 0.00 / 0.02 | 0.00 / 0.01 | NC | NC | NC | NC |
| 9 S->I | 0.0 | 0.42 / 0.28 PASS | 0.30 / 0.24 | 0.35 / 0.39 | 0.06 / 0.11 | 0.2 / 0.17 PASS | 0.0 / 0.00 | 0.1 / 0.10 | 0.2 / 0.22 |
| 10 I->P | 0.0 | 4.34 / 4.30 PASS | 3.27 / 3.33 | 3.50 / 3.55 | 3.82 / 3.84 | NC | NC | NC | NC |

Values as printed by the scorers (key 1 one-decimal percent for thrust; key 2 two-decimal). The pre-test column is the first value of each pair.
NC = NOT COMPUTED (vehicle_thrust_setpoint NaN in the edge window in both keys).

## Per seed summary

| run | key 1 max attitude (deg) | key 2 max attitude (deg) | key 1 / key 2 max thrust (% hover) | keys agree | verdict key 1 | verdict key 2 |
|---|---|---|---|---|---|---|
| pretest_s0 | 33.08 (edge 1) | 34.31 (edge 1) | 0.2 / 0.17 | yes (both FAIL attitude, same NC pattern) | INVALID (states), attitude FAIL | INVALID (states), attitude FAIL |
| seed 1 | 32.25 | 33.25 | 0.3 / 0.27 | yes | INVALID, attitude FAIL | INVALID, attitude FAIL |
| seed 2 | 32.78 | 33.35 | 0.2 / 0.24 | yes | INVALID, attitude FAIL | INVALID, attitude FAIL |
| seed 3 | 33.08 | 33.64 | 0.3 / 0.25 | yes | INVALID, attitude FAIL | INVALID, attitude FAIL |

Key 1 thrust values are the printed one-decimal percent; key 2 two-decimal. Key-2 max thrust (0.17, 0.27, 0.24, 0.25 %) is the
`max thrust step / hover` line of the key-2 output.

## Verdicts

- Edges: 10 of 10 happen with the commanded states in all four runs (runner `mode_switches` all ack True; scorer nav_state sequence
  2,23,2,23,4,23,1,23,15,23 per the key-2 edge list).
- Thrust limit (20 %): PASS on every computed edge; worst 0.3 %. 5 per run NOT COMPUTED (exit edges from INDI, edges 2, 4, 6, 8, 10); 20 of 40 per-run edge values across the 4 runs.
- Attitude limit (5 deg): FAIL on edges 1 and 3 (P->I entries from posctl at 1.6-2.2 m/s), 32-34 deg (edge 1) and 26-28 deg (edge 3)
  in both keys. Other edges PASS (worst 4.34 deg on the I->P exit edge 10, PASS by 0.7 deg in key 1).
- Validity: scorer INVALID in all runs (states_ok False, the EXPECT list is the S139 sequence). Speed rule of the row: entry edges
  5, 7, 9 (H, A, S -> I) at 0.0 m/s (sticks centred there by design), so the row's entry >= 1.5 m/s rule is not met on 3 of 5 entries.
- Keys agree on every verdict and every edge within 0.1 deg / 0.1 % (thrust value differences are rounding).
- Overall G5.7 AMEND: NOT PASSED (attitude FAIL on the P->I entries; validity INVALID under the scorer and the row's entry-speed rule).
