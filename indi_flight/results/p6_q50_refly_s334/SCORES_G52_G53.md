# S334 re-fly scores: G5.2, G5.3M, G5.3H (INDI, MC_INDI_THR_HOV 0.137)

Scored from the flights listed in status.txt (all rc=0, thr_hov=0.137). Work dirs: build/p6_q50_refly_s334/work/. No script modified, no containers touched, nothing committed.
Raw outputs: score_<row>_s<N>_k1.txt / _k2.txt (G5.3H: score_g53h_k1.txt, score_g53h_k2.txt, score_g53h_validity.txt).

## G5.2 (z step, x step; limits: z os <= 0.3 m, x os <= 0.5 m, settle <= 4 s; nav_state 23 only)

| seed | key 1 (g52_check.py) | key 2 (g51_g52_key2.py) |
|---|---|---|
| 1 | z os 0.031 m, z settle 0.00 s; x os 0.112 m, x settle **4.20 s (> 4) FAIL**; FAIL | z os 0.031, z settle 0.000; x os 0.112, x settle **4.198 s FAIL**; FAIL |
| 2 | z os 0.000, settle 0.00; x os 0.046, settle 0.00; PASS | z os 0.000, settle 0.000; x os 0.046, settle 0.000; PASS |
| 3 | z os 0.000, settle 0.00; x os 0.032, settle 0.69; PASS | z os 0.000, settle 0.000; x os 0.032, settle 0.686; PASS |

## G5.3M (waypoints; limits: wp min dist <= 1.0 m, vmax <= 5.5 m/s; nav_state 23)

| seed | key 1 (g53_mission_check.py) | key 2 (g53_mission_key2.py) |
|---|---|---|
| 1 | worst wp dist 0.024 m (whole window 0.021), vmax 5.280 m/s; PASS | worst wp dist 0.021 m, vmax 5.280 m/s; PASS |
| 2 | worst wp dist 0.050 m (whole window 0.034), vmax 5.276 m/s; PASS | worst wp dist 0.034 m, vmax 5.276 m/s; PASS |
| 3 | worst wp dist 0.038 m (whole window 0.038), vmax 5.273 m/s; PASS | worst wp dist 0.038 m, vmax 5.273 m/s; PASS |

Key 1 reports two wp-distance variants (window and whole-window); key 2 matches the whole-window value. Both pass.

## G5.3H (hold RMS <= 0.3 m; nav_state 23; validity check)

| seed | key 1 (g53_hold_check.py) rms / max | key 2 (g53_hold_key2.py) rms / max | validity (validity.py) |
|---|---|---|---|
| 1 | 0.053 m / 0.077 m; PASS | 0.0527 m / 0.0774 m; PASS | MC_INDI_EN 1, GPS_DLY 110, 2800 indi_control_status rows, truth ~680 Hz; wind Fx mean first 12 s 0.184 N (expected 5 m/s 0.184 N) |
| 2 | 0.052 m / 0.093 m; PASS | 0.0519 m / 0.0929 m; PASS | same; mean 0.184 N, max 0.463 N |
| 3 | 0.050 m / 0.080 m; PASS | 0.0505 m / 0.0802 m; PASS | same; mean 0.183 N, max 0.459 N |

validity.py prints data only (no pass flag); the values above are consistent with the stated wind profile, so validity is taken as holding.

## Commands run (repo root; W=build/p6_q50_refly_s334/work; B=indi_flight/bench)

```
for s in 1 2 3:
  python3 indi_flight/bench/g52_check.py $W/g52_indi_s$s --steps $W/g52_indi_s$s/steps.json
  python3 indi_flight/bench/g51_g52_key2.py g52 $W/g52_indi_s$s --steps $W/g52_indi_s$s/steps.json
  python3 indi_flight/bench/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $W/g53m_indi_s$s
  python3 indi_flight/bench/g53_mission_key2.py --nav-state 23 $W/g53m_indi_s$s
cd $W && python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/g53_hold_check.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3
cd $W && python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/bench/g53_hold_key2.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3
cd $W && python3 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/indi_flight/results/p6_g5_3h_s299/validity.py g53h_s1 g53h_s2 g53h_s3
```

pyulog was present on the host; run_wt_control.sh was not needed. No command errored.

## Row verdicts

- **G5.2: FAIL.** Seed 1 fails under both keys on x settle (4.20 s key 1, 4.198 s key 2, limit 4 s). Seeds 2 and 3 pass. Keys agree.
- **G5.3M: PASS.** 3/3 seeds pass under both keys. Worst waypoint distance 0.050 m (limit 1.0), worst vmax 5.280 m/s (limit 5.5).
- **G5.3H: PASS.** 3/3 seeds pass under both keys, worst RMS 0.053 m (limit 0.3), worst max 0.093 m. Validity data consistent. Keys agree to within 0.001 m.
