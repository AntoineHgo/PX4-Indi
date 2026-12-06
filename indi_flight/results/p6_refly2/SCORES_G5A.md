# G5.2 / G5.3H / G5.3M / G5.5 INDI re-fly (p6_refly2) scores, keys 1 and 2

Logs `build/p6_refly2/work/<run>/` (untracked). Scorers unmodified, exact commands below, run on host with `PYTHONPATH=/tmp/indi_pr_pydeps`, repo root as cwd, W=`build/p6_refly2/work`, B=`indi_flight/bench`. Per-log outputs in this folder as `<run>.key1.txt` / `.key2.txt` (G5.5: `<run>.g55.txt`, keys 1 and 2 inside; G5.3H: `g53h.key1/key2/validity.txt`, three seeds per file as in s337). Limits are as printed by the scripts (GATES.md G5). s337 = `results/p6_refly_frozen_s337/` (same binary family, previous re-fly). PASS rule: every seed passes on both keys.

## Verdicts
| row | key 1 | key 2 | row verdict | s337 |
|---|---|---|---|---|
| G5.2 | 2/3 | 2/3 | **FAIL** | PASS 3/3 |
| G5.3H | 3/3 | 3/3 | **PASS** | PASS 3/3 |
| G5.3M | 3/3 | 3/3 | **PASS** | PASS 3/3 |
| G5.5 | 24/24 | 24/24 | **PASS** | PASS 24/24 |

## G5.2 velocity steps
Commands: key 1 `python3 $B/g52_check.py $W/g52_indi_sN --steps $W/g52_indi_sN/steps.json`; key 2 `python3 $B/g51_g52_key2.py g52 $W/g52_indi_sN --steps $W/g52_indi_sN/steps.json`. Limits: z/x overshoot <= 0.3/0.5 m, settle <= 4 s, nav 23 only, no LOC.

| seed | z os m k1/k2 | x os m k1/k2 | x settle s k1/k2 | key 1 | key 2 | s337 x settle s (k1/k2) | s337 verdict |
|---|---|---|---|---|---|---|---|
| 1 | 0.000 / 0.000 | 0.042 / 0.042 | 4.06 / 4.059 | FAIL | FAIL | 3.06 / 3.056 | PASS/PASS |
| 2 | 0.023 / 0.023 | 0.011 / 0.011 | 0.66 / 0.661 | PASS | PASS | 0.00 / 0.004 | PASS/PASS |
| 3 | 0.026 / 0.026 | 0.075 / 0.075 | 0.04 / 0.043 | PASS | PASS | 2.92 / 2.918 | PASS/PASS |

Row: **FAIL** (key 1 2/3, key 2 2/3). Seed 1 x settle 4.06 s > 4 s limit on both keys (margin -0.06 s); s337 seed 1 was 3.06 s. Keys agree on every seed.

## G5.3H hold in wind
Commands (cwd `$W`): `python3 $REPO/$B/g53_hold_check.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3` (key 1); `python3 $REPO/$B/g53_hold_key2.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3` (key 2); `python3 $REPO/indi_flight/results/p6_g5_3h_s299/validity.py g53h_s1 g53h_s2 g53h_s3`. Limit: RMS <= 0.3 m.

| seed | RMS m k1/k2 | max m k1/k2 | valid | key 1 | key 2 | s337 RMS k1/k2 | s337 verdict |
|---|---|---|---|---|---|---|---|
| 1 | 0.083 / 0.0831 | 0.139 / 0.1394 | yes | PASS | PASS | 0.050 / 0.0504 | PASS/PASS |
| 2 | 0.062 / 0.0622 | 0.125 / 0.1249 | yes | PASS | PASS | 0.058 / 0.0577 | PASS/PASS |
| 3 | 0.072 / 0.0720 | 0.118 / 0.1175 | yes | PASS | PASS | 0.056 / 0.0560 | PASS/PASS |

Row: **PASS** (key 1 3/3, key 2 3/3). Validity script: all three valid (see `g53h.validity.txt`; wind fx mean 0.184 N in window, nav 23 throughout). RMS up from 0.050-0.058 (s337) to 0.062-0.083 m, still far under 0.3.

## G5.3M 4-waypoint mission
Commands: key 1 `python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $W/g53m_indi_sN`; key 2 `python3 $B/g53_mission_key2.py --nav-state 23 $W/g53m_indi_sN`. Limits: waypoint dist <= 1.0 m, vmax <= 5.5 m/s, nav 23 only.

| seed | worst wp m k1/k2 | vmax m/s k1/k2 | key 1 | key 2 | s337 worst wp k1/k2 | s337 verdict |
|---|---|---|---|---|---|---|
| 1 | 0.013 / 0.013 | 5.267 / 5.267 | PASS | PASS | 0.077 / 0.057 | PASS/PASS |
| 2 | 0.061 / 0.049 | 5.272 / 5.272 | PASS | PASS | 0.048 / 0.026 | PASS/PASS |
| 3 | 0.037 / 0.029 | 5.281 / 5.281 | PASS | PASS | 0.048 / 0.048 | PASS/PASS |

Row: **PASS** (key 1 3/3, key 2 3/3). Key 1 worst-wp column is the max of the per-waypoint minimum distances; key 2 reports the same quantity on its own window (seed 2 0.061 vs 0.049, both far under 1.0). Keys agree on verdict.

## G5.5 offboard trajectories
Command: `python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/indi_<scenario>_s<N> --nav 23` (key 1 and key 2 inside, last JSON line has `k1`, `k2`, `verdict`, `invalid`). Limits: H <= 0.5 m (o2 0.5685 per script), V <= 0.3 m; vel step: last-3 s rms <= 0.2, end |vx| <= 0.1, dz <= 0.3.

| scenario | s1 H/V k1 | s2 H/V k1 | s3 H/V k1 | key 1 | key 2 | key2 H differs by | s337 max H/V |
|---|---|---|---|---|---|---|---|
| o1_lemniscate | 0.216/0.060 | 0.235/0.035 | 0.214/0.028 | 3/3 | 3/3 | 0.4 mm | 0.239/0.069 |
| o2_circle_z | 0.223/0.071 | 0.218/0.040 | 0.229/0.036 | 3/3 | 3/3 | 0.2 mm | 0.227/0.052 |
| o3_lemniscate_gust | 0.220/0.090 | 0.226/0.030 | 0.223/0.096 | 3/3 | 3/3 | 0.6 mm | 0.222/0.105 |
| o4_lemniscate_payload | 0.228/0.025 | 0.218/0.058 | 0.219/0.030 | 3/3 | 3/3 | 0.6 mm | 0.221/0.071 |
| o5_zsine_com_shift | 0.043/0.024 | 0.045/0.049 | 0.031/0.064 | 3/3 | 3/3 | 0.3 mm | 0.058/0.089 |
| o6_zsine_mass | 0.059/0.025 | 0.057/0.084 | 0.035/0.031 | 3/3 | 3/3 | 0.1 mm | 0.055/0.083 |
| o7_lemniscate_tau2 | 0.224/0.026 | 0.222/0.066 | 0.220/0.031 | 3/3 | 3/3 | 0.2 mm | 0.215/0.087 |
| offb_vel_step (rms3/end/dz) | 0.012/0.003/0.048 | 0.015/0.004/0.058 | 0.015/0.015/0.058 | 3/3 | 3/3 | n/a | max rms3 0.012, max dz 0.070 |

Row: **PASS** (key 1 24/24, key 2 24/24). Invalid cells: 0 (every `invalid` list empty, nav 23 throughout). Key 1 vs key 2 disagreements: 0. H/V column is key 1; key 2 H/V is in the same JSON (H2, V2) and in each .g55.txt.

## Flags
- Key disagreements: none on verdicts. NOT-COMPUTED cells: none. INVALID cells: none.
- G5.2 seed 1 FAILS on both keys (x settle 4.059 s > 4 s); this is a real limit miss, not a script artefact.
- Not verified here: the defaults check on these logs (DEFAULTS_DIFF.md is the chain's), and no check that the scorer scripts are byte-identical to s337 beyond git state (none edited).
