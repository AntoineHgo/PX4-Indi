# G3 re-fly on freeze ac424d5c20 (binary 47b8d27a): INDI scores (facts only, no verdict)

Source: `SCORE_SUMMARY_INDI.md` (150 draws, master seed 20261207); per-flight JSONs build/p17_refly/g3_score/b150/checks.
v5 = 4d47c8d3 (`../../p16_refly/g3b/`, with its re-flown draw 93), v4 = 84a82071 (`../../p12_refly/g3_q67/`). PID = p98 run, reused
(build/g3p6/p98_pid, `../../p98_refly/SCORES_PID.md`), sampler_seed equal on all 150 draws. Key 1 and key 2 agree on every draw and item.
binary_sha256 is recorded in all 150 run jsons and starts with 47b8d27a in all. Scored: 147 draws (28 early exits: item 1 only; 119 on
items 2-5). Unscored: 75, 76, 143 (entry refused), see RC1.md. Numbers: `../score_scripts/g3_tables.py`, `g3_fault_scan.py`, `g3_fault_sum.py`.

## Item counts
| item | key 1 pass/fail | key 2 pass/fail | v5 fail (of) | v4 fail (of) | PID fail (of 150) |
|---|---|---|---|---|---|
| 1 | 147/0 | 147/0 | 0 (147) | 0 (147) | 0 |
| 2 | 119/0 | 119/0 | 0 (119) | 9 (119) | 7 |
| 3 | 119/0 | 119/0 | 0 (119) | 0 (119) | 1 |
| 4 | 108/11 | 108/11 | 11 (119) | 4 (119) | 150 |
| 5 | 111/8 | 111/8 | 7 (119) | 12 (119) | 3 |

Early exits: 28 (same draws as v5). Draws with any fail: 19 (v5 18, v4 23). No fail, not early exit: 100 (v5 101).
- Item 4: 11 [22, 41, 89, 114, 116, 118, 125, 135-138], same draws as v5; 0 counted after Q35 C (ITEM4_Q35C.md).
- Item 2 PID-only on draws with an INDI verdict: 21, 105, 107; item 3: 21.

## Item 5 (value = peak position error in the first 5 s after the fault, part A, max_quiet_err; limit 0.3 m; event fault@t0)
8 fails: **7 INDI-only** (12, 47, 78, 108, 145, 146, 149; max 0.464 m on 146), 1 shared (147, 0.468 m). Rows include v5 fail 46, now a pass.
Corner: motor = drawn motor factor (motor number); tau = motor time constant scale (tau_scale); delay = loop delay (actuator = IMU).
| draw | INDI key 1 / key 2 (m) | limit (m) | PID, same draw | v5 (m) | v4 (m) | class | motor | tau | delay (ms) | telemetry faults |
|---|---|---|---|---|---|---|---|---|---|---|
| 12 | 0.304 / 0.304 F | 0.3 | 0.167 pass | 0.269 P | 0.345 | INDI-only, new | 0.753 (1) | 2.40 | 1 | - |
| 46 | 0.257 / 0.257 P | 0.3 | 0.237 pass | 0.379 F | 0.800 | passes now | 0.728 (2) | 1.94 | 2 | dropout |
| 47 | 0.415 / 0.415 F | 0.3 | 0.193 pass | 0.430 F | 0.368 | INDI-only | 0.744 (1) | 1.14 | 3 | - |
| 78 | 0.307 / 0.307 F | 0.3 | 0.197 pass | 0.246 P | 0.247 | INDI-only, new | 0.740 (3) | 1.04 | 2 | - |
| 108 | 0.307 / 0.307 F | 0.3 | 0.168 pass | 0.303 F | 0.533 | INDI-only | 0.752 (1) | 2.72 | 1 | - |
| 145 (C6) | 0.311 / 0.311 F | 0.3 | 0.270 pass | 0.311 F | 0.644 | INDI-only | 0.70 (3) | 3.0 | 5 | frozen |
| 146 (C6) | 0.464 / 0.464 F | 0.3 | 0.222 pass | 0.414 F | 0.406 | INDI-only | 0.70 (1) | 3.0 | 5 | - |
| 147 (C6) | 0.468 / 0.468 F | 0.3 | 0.335 FAIL | 0.370 F | 0.417 | shared (INDI higher) | 0.70 (2) | 3.0 | 5 | frozen |
| 149 (C6) | 0.328 / 0.328 F | 0.3 | 0.240 pass | 0.380 F | 0.954 | INDI-only | 0.70 (3) | 3.0 | 5 | dropout |

- Part B (5-10 s window): pass on every draw with an item-5 value; max position error 0.027-0.134 m. The gust event passes wherever present.

### v5 to this freeze, per draw (all 119 draws with an item-5 value in both)
| | median abs diff (m) | max abs diff (m) | median signed diff (m) | draws with abs diff > 0.05 / > 0.1 |
|---|---|---|---|---|
| key 2 | 0.017 | 0.122 (46, down) | -0.002 (56 up) | 15 / 1 |
| key 1 | 0.019 | 0.122 (46, down) | +0.002 (63 up) | 14 / 1 |

- Pass/fail changes: 46 F->P (0.379 -> 0.257), 12 P->F (0.269 -> 0.304), 78 P->F (0.246 -> 0.307). Larger moves on fails: 147 +0.098, 146 +0.050, 149 -0.052.
- 12 is 0.004 m over the limit, 78 and 108 are 0.007 m over, 145 is 0.011 m over: each is within the median abs diff.
- Reading limit: the two sets differ in firmware (the jerk feedforward fix) and in run. The diffs centre on zero, but one flight per
  draw and freeze cannot separate run-to-run spread from an effect of the fix on single draws (e.g. 46, 147).

## Early exits: the 28 rpm-loss draws (total loss on one motor)
Detected 28/28: stale mask bit set 0.033-0.047 s after on_us; frozen mask 0. All left INDI by nav_state 23 -> 5 (Return), then 18, 2.
Onset -> nav_state 5: 0.22-0.53 s (v5 0.17-0.53). No other draw left INDI early. Same draw list as v5.
Item 1 after exit: 28/28 pass both keys, no NaN, no ground contact flagged by key 1.
Key 2: tilt max 0.5-17.5 deg, drop <= 0.071 m, excursion <= 0.41 m. Key 1: 0.5-10.7 deg, <= 0.010 m, <= 0.12 m.

## Telemetry faults, visibility
- esc_connectiontype = 5 on all 150 logs. Dropped frames: 76 draws have error count > 0 (28 loss, 48 dropout only). No stale or frozen
  mask on any non-loss draw.
- Frozen rpm: 35 draws, 7 also total loss. On the 28 frozen-only draws INDI is not left and all pass item 1; fails: item 4 on 22, 114,
  135, 138; item 5 on 145, 147.

## Validity
- Key 2 max_dt_s = 0.005 s on draw 22 only; all others <= 0.00125 s. No ulog dropout records. Allocator valid and measurement in use on
  every active status sample. Draw 22 is an item-4 fail (also failed on v5 with a smaller value).

## Not verified
- No repeat flights: no spread estimate from identical binary and draw. PID not re-flown.
- Cause of the item-4 and item-5 results, and of any v5 difference (no cause search). Effect of the 0.005 s step on draw 22.
- Draw 2/4/141 rpm value counts and command range on frozen draws (checked on v5) not redone.
