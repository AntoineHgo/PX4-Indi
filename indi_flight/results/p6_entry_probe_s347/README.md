# S347 entry jerk probe: N1 moving entry (3 m/s, seed 1) at MC_INDI_ENT_JERK 15 / 30 / 50

Firmware: pr/indi-control 5bc955f99b (worktree /tmp/indi_pr_control), no firmware change here.
Binary px4_sitl_indi/bin/px4 sha256 prefix **4d2044ecabc9** (full 4d2044ecabc9...c49350). Rebuilt in Docker (ninja, 435 steps).
Worktree checks (another agent mutation-tests that tree): before build `git status --short -uno` empty, HEAD 5bc955f99b93758c5ba70e1bab142c21be58fe86;
after build (and again after all flights and scoring) same: empty, same HEAD. The binary sha was unchanged after the flights. Caveat: a mutation could in principle
have been applied and reverted between the two checks, no way to exclude that from the checks alone.

## Table (single seed 1; N1 limits: step <= 10 %, tilt jump <= 5 deg, dip <= 0.3 m; all truth-based)
| binary / J [m/s^3] | collective step % hover (0.1 s) | tilt jump deg | dip m | first-stop dist m (v < 0.1 m/s for 0.5 s) at t after edge | max excursion past entry pos m | overshoot m (excursion minus first-stop point) | N1 |
|---|---|---|---|---|---|---|---|
| old 56a25bc633 (s337 move1, no jerk limit) | 15.12 | 0.35 | 0.00 | 0.43 at 3.70 s | 1.37 | 0.93 | FAIL |
| 5bc955f99b J=15 | 0.47 | 0.43 | 0.03 | 0.42 at 3.85 s | 1.59 | 1.18 | PASS |
| 5bc955f99b J=30 | 0.38 | 0.85 | 0.07 | 0.43 at 3.74 s | 1.28 | 0.85 | PASS |
| 5bc955f99b J=50 | 0.41 | 0.82 | 0.01 | 0.42 at 3.70 s | 1.29 | 0.87 | PASS |

Entry speeds 2.99-3.02 m/s. Speed first below 0.1 m/s (no hold window) happens at the turning point of the overshoot: 0.72 s / 1.59 m (J15), 0.59 s / 1.28 m (J30), 0.61 s / 1.29 m (J50), 0.63 s / 1.36 m (old).
So the vehicle brakes, overshoots the entry position by 1.3-1.6 m, comes back and settles 0.42 m from the entry point (about 3.7-3.9 s after the edge).
Definitions: indi_flight/bench/n1n4_stop_distance.py docstring (entry edge, speed from gradient of truth position, projection on entry velocity direction).

## Findings and caveats
- All three J values remove the step (15 % -> 0.4-0.5 %); J=15 vs 50 does not separate on the N1 step. J=15 gives the largest overshoot (+0.3 m vs 30/50); 30 and 50 are the same within one-seed noise.
- Single seed per cell: seed-to-seed spread NOT measured; differences of ~0.1 m, 0.4 deg tilt jump and 0.05 m dip are not distinguishable. The old row is the s337 frozen-binary flight (different binary build, same params otherwise: K 8.5, ACT_TC 0.033).
- The param took effect: logged initial MC_INDI_ENT_JERK = 15 / 30 / 50 (old log: parameter absent).
- Tilt max after entry 37-43 deg in all runs (old 42), no LOC.

## Commands (repo root)
- build: `indi_flight/bench/run_wt_control.sh -n s347_build -t 1700 -- "cd /tmp/indi_pr_control && ninja -C build/px4_sitl_indi"`
- flight, J in 15 30 50: `indi_flight/bench/run_wt_control.sh -n s347_j$J -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e PX4_PARAM_MC_INDI_ENT_JERK=$J -- "cd $PWD && python3 indi_flight/results/p6_g5_n1n4_move_fs_s295/drive.py 4 ../../../build/p6_entry_probe_s347/j$J 1 move"` (same driver, speed 4, case move, seed 1 as the s337 chain)
- score: `python3 -I indi_flight/bench/n1n4_edges.py --out build/p6_entry_probe_s347/j$J/n1n4.json <largest ulg>` (inside run_wt_control.sh)
- stop distance: `python3 -I indi_flight/bench/n1n4_stop_distance.py <ulg>...`; self-test `python3 indi_flight/bench/tests/test_n1n4_stop_distance.py`
- raw: build/p6_entry_probe_s347/ (untracked); old log: build/p6_refly_frozen_s337/work/n1n4_move1; old scores: indi_flight/results/p6_refly_frozen_s337/n1n4_move1.edges.json.
