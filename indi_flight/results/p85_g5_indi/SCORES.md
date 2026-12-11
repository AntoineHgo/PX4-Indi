# P8.5.d INDI G5.2 / G5.3M / G5.3H / G5.5 scores on freeze 8bd32ce9 (binary sha256 7dd93a74...)

Raw logs `build/p85/<run>/flight.ulg` (untracked), each run.json `['p85']` binary_sha256 = 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06,
stack indi, runner_rc 0 (checked for all 9 + 18 INDI runs; g52/g53 run.json carry no exit_status key, G5.5 all exit_status ok).
o1 and offb_vel_step rescored from build/p84b/{lem6,vstep}_indi_s1-3 (frozen binary per PLAN_P85; those run.json have no `p85` key, sha not re-checked here).
Scorer commit: d48e90c8ff (G5.2 xy settle band max(2 %, 0.10 m) both keys, D-AMEND-G52-XYBAND). Self-tests bench/tests/test_g52_check.py and test_g51_g52_key2.py pass (incl. new x 0.08 m case).
Per-run outputs: `raw/` in this folder. Scorers otherwise unmodified. Host python3 (pyulog), no scipy needed. cwd = repo root, W=build/p85, B=indi_flight/bench.

## Verdicts
| row | cells | key 1 | key 2 | row result | P6 (frozen 0986b4b7 refly2 / s337) |
|---|---|---|---|---|---|
| G5.2 | 3 | 3/3 | 3/3 | PASS | refly2 2/3 FAIL (s1 x settle 4.06 s on the 2 % band); s337 3/3 |
| G5.3M | 3 | 3/3 | 3/3 | PASS | refly2 3/3, wp <= 0.061, vmax 5.267-5.281 |
| G5.3H | 3 | 3/3 | 3/3 | PASS | refly2 3/3 RMS 0.062-0.083 / max <= 0.139; Q50 s334 RMS <= 0.053, max 0.093 |
| G5.5 (o1-o7 + vel step) | 24 | 24/24 | 24/24 | PASS | s337 24/24, max H 0.239 V 0.105 |

Invalid / not-computed cells: none (every `invalid` list empty, nav_state 23 at every status sample, no LOC). Key disagreements on verdict: none.

## G5.2 velocity steps (3 INDI)
Commands (s = 1..3):
- key 1: `python3 $B/g52_check.py $W/indi_g52_s$s --steps $W/indi_g52_s$s/steps.json`
- key 2: `python3 $B/g51_g52_key2.py g52 $W/indi_g52_s$s --steps $W/indi_g52_s$s/steps.json`
Limits: z os <= 0.3 m, x os <= 0.5 m, settle <= 4 s (band max(2 % d, 0.10 m) both axes), z d >= 1, x d >= 2, nav 23 only, no LOC.

| seed | z os m k1/k2 | x os m k1/k2 | x settle s NEW band 0.10 m k1/k2 | x settle s ORIGINAL 2 % band (0.06 m) k1/k2 | z settle s k1/k2 | LOC | key 1 | key 2 | P6 refly2 x settle (orig band) / verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.027 / 0.027 | 0.066 / 0.066 | 0.00 / 0.000 | 0.03 / 0.034 | 0.00 / 0.000 | none | PASS | PASS | 4.06 / FAIL |
| 2 | 0.002 / 0.002 | 0.079 / 0.079 | 0.00 / 0.000 | 0.12 / 0.118 | 0.00 / 0.000 | none | PASS | PASS | 0.66 / PASS |
| 3 | 0.007 / 0.007 | 0.101 / 0.101 | 0.01 / 0.007 | 0.63 / 0.632 | 0.00 / 0.000 | none | PASS | PASS | 0.04 / PASS |

Step sizes: z d 2.023 / 1.999 / 2.006 m, x d 2.979 / 2.981 / 3.025 m (valid). All 3 pass also on the original band (worst original-band settle 0.63 s), so the amendment does not change any G5.2 verdict here. Tally 3/3 both keys.

Reason-(i) evidence: calm pre-step hover horizontal truth error, `python3 indi_flight/results/p85_g5_indi/prestep_hover.py $W/indi_g52_s{1,2,3}` (raw/g52_prestep_hover.txt).
|x - hold| = |vehicle_local_position_groundtruth xy - trajectory_setpoint position xy| over the 3 s before the first xy step (steps.json x.t_on):
| seed | window s | max m | RMS m |
|---|---|---|---|
| 1 | 74.64-77.64 | 0.0563 | 0.0432 |
| 2 | 75.07-78.07 | 0.0419 | 0.0316 |
| 3 | 74.59-77.59 | 0.0739 | 0.0612 |
Hover scatter (max 0.042-0.074 m, RMS 0.032-0.061 m) is of the same size as the original 0.06 m band.

## G5.3M mission (3 INDI)
Commands: key 1 `python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $W/indi_g53m_s$s`; key 2 `python3 $B/g53_mission_key2.py --nav-state 23 $W/indi_g53m_s$s`.
Limits: every waypoint min distance <= 1.0 m, vmax <= 5.5 m/s, nav 23 only.
| seed | worst wp m k1 / k2 | vmax m/s k1 / k2 | key 1 | key 2 | P6 refly2 worst wp k1/k2, vmax |
|---|---|---|---|---|---|
| 1 | 0.040 / 0.030 | 5.195 / 5.195 | PASS | PASS | 0.013 / 0.013, 5.267 |
| 2 | 0.127 / 0.021 | 5.217 / 5.217 | PASS | PASS | 0.061 / 0.049, 5.272 |
| 3 | 0.080 / 0.040 | 5.222 / 5.222 | PASS | PASS | 0.037 / 0.029, 5.281 |
Key 1 worst-wp = max over waypoints of the per-waypoint minimum distance (JSON `wp_min_dist_m`); key 2 uses its own window (smaller values), as in P6. Tally 3/3 both keys.

## G5.3H hold in wind (3 INDI)
Commands (cwd $W): key 1 `python3 $B/g53_hold_check.py --nav-state 23 indi_g53h_s1 indi_g53h_s2 indi_g53h_s3`; key 2 `python3 $B/g53_hold_key2.py --nav-state 23 ...`; validity `python3 indi_flight/results/p85_plan/validity_g53h.py ...` (raw/g53h.*.txt). Limit RMS <= 0.3 m.
| seed | RMS m k1 / k2 | max m k1 / k2 | valid | key 1 | key 2 | P6 refly2 RMS / max (k1) |
|---|---|---|---|---|---|---|
| 1 | 0.053 / 0.0530 | 0.077 / 0.0774 | yes (nav [23], GPS_DLY 110, wind fx mean 0.184 N) | PASS | PASS | 0.083 / 0.139 |
| 2 | 0.053 / 0.0527 | 0.073 / 0.0734 | yes | PASS | PASS | 0.062 / 0.125 |
| 3 | 0.053 / 0.0534 | 0.086 / 0.0863 | yes | PASS | PASS | 0.072 / 0.118 |
Tally 3/3 both keys.

## G5.5 offboard trajectories (24 INDI cells)
Command: `python3 indi_flight/results/p6_g5_5_s311/score_g55.py <run_dir> --nav 23` (key 1 + key 2 inside; raw/<run>.g55.txt, last line JSON). Limits: H <= 0.5 m (o2 0.5685 via v_rms rule), V <= 0.3 m; vel step rms3 <= 0.2, end <= 0.1, dz <= 0.3.
Runs o2-o7 from build/p85/indi_g55_<scenario>_s$s; o1 from build/p84b/lem6_indi_s$s; vel step from build/p84b/vstep_indi_s$s (all with --nav 23).
| scenario | s1 H/V | s2 H/V | s3 H/V | k1 | k2 | max key2 H diff |
|---|---|---|---|---|---|---|
| o1_lemniscate (p84b) | 0.2235/0.0242 | 0.2241/0.0158 | 0.2219/0.0586 | 3/3 | 3/3 | 0.0003 |
| o2_circle_z (lim 0.5685) | 0.2356/0.0702 | 0.2467/0.0298 | 0.2408/0.0468 | 3/3 | 3/3 | 0.0005 |
| o3_lemniscate_gust | 0.2144/0.0182 | 0.2168/0.0390 | 0.2228/0.0363 | 3/3 | 3/3 | 0.0005 |
| o4_lemniscate_payload | 0.2285/0.0245 | 0.2191/0.0439 | 0.2220/0.0414 | 3/3 | 3/3 | 0.0006 |
| o5_zsine_com_shift | 0.0321/0.0200 | 0.0357/0.0773 | 0.0511/0.0497 | 3/3 | 3/3 | 0.0001 |
| o6_zsine_mass | 0.0408/0.0350 | 0.0559/0.0238 | 0.0531/0.0535 | 3/3 | 3/3 | 0.0001 |
| o7_lemniscate_tau2 | 0.2192/0.0308 | 0.2302/0.0355 | 0.2056/0.0286 | 3/3 | 3/3 | 0.0006 |
| offb_vel_step rms3/end/dz (p84b) | 0.010/0.002/0.087 | 0.014/0.009/0.122 | 0.011/0.009/0.152 | 3/3 | 3/3 | n/a |
Worst: H 0.2467 m (o2 s2, lim 0.5685), V 0.0773 m (o5 s2, lim 0.3), vel step dz 0.152 m (lim 0.3), rms3 0.014 (0.2), end 0.009 (0.1). P6 s337: PASS 24/24, max H 0.239, V 0.105.
Rates: trajectory_setpoint ~33.4 Hz, groundtruth ~686 Hz (see JSON). Tally 24/24 both keys.
