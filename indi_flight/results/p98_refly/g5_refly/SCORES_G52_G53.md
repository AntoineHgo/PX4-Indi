# P98 G5.2 / G5.3M / G5.3H re-fly scores on freeze ba446c3a vs p85 (freeze 8bd32ce9)

Binary sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (checked on /tmp/indi_pr_control_f5 build).
Freeze ba446c3a. Flights build/p98_g5/<cell>/ (all rc 0). p85 values from results/p85_g5_indi/SCORES.md (freeze 8bd32ce9, sha 7dd93a74...).
Scorer commit (g52_check.py, also key-2 and g53 scorers unchanged since): d48e90c8ff. Same scorer commit as p85.
Commands exactly as p85 SCORES.md, with $B = indi_flight/bench, $W = build/p98_g5 and absolute paths (cwd = repo root; G5.3H key 1/2 and validity run with cwd $W, as in p85). G5.3M waypoints passed as `$W/indi_g53m_s$s/waypoints.json`. Scorers unmodified, no errors.
Raw scorer output: `raw/` in this folder (g52_s{1,2,3}.key{1,2}.txt, g52_prestep_hover.txt, g53m_s{1,2,3}.key{1,2}.txt, g53h.key{1,2}.txt, g53h.validity.txt). Note: `raw/` also holds G5.5 `.g55.txt` files written by a concurrent G5.5 scoring job, not by this run.

## Row results
| row | key 1 | key 2 | row result | key disagreement | scorer error |
|---|---|---|---|---|---|
| G5.2 velocity steps (3) | 3/3 PASS | 3/3 PASS | PASS | none | none |
| G5.3M mission (3) | 3/3 PASS | 3/3 PASS | PASS | none | none |
| G5.3H hold in wind (3) | 3/3 PASS | 3/3 PASS | PASS | none | none (validity yes x3) |

## G5.2 velocity steps (new / p85)
Limits: z os <= 0.3 m, x os <= 0.5 m, settle <= 4 s (band max(2 % d, 0.10 m)), z d >= 1, x d >= 2, nav 23, no LOC.
| seed | z d m new / p85 | x d m new / p85 | z os m k1/k2 new (p85) | x os m k1/k2 new (p85) | x settle s new band k1/k2 (p85) | x settle s orig 2 % band k1/k2 new (p85) | z settle s k1/k2 new (p85) | LOC | key 1 | key 2 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.980 / 2.023 | 2.960 / 2.979 | 0.033 / 0.033 (p85 0.027) | 0.076 / 0.076 (p85 0.066) | 0.00 / 0.00 (p85 0.00) | 3.38 / 3.38 (p85 0.03) | 0.00 / 0.00 (p85 0.00) | none | PASS | PASS |
| 2 | 2.008 / 1.999 | 3.010 / 2.981 | 0.047 / 0.047 (p85 0.002) | 0.106 / 0.106 (p85 0.079) | 0.03 / 0.03 (p85 0.00) | 0.37 / 0.37 (p85 0.12) | 0.00 / 0.00 (p85 0.00) | none | PASS | PASS |
| 3 | 1.958 / 2.006 | 2.921 / 3.025 | 0.000 / 0.000 (p85 0.007) | 0.035 / 0.035 (p85 0.101) | 0.00 / 0.00 (p85 0.01) | 6.00 / 6.00 (p85 0.63) | 0.00 / 0.00 (p85 0.00) | none | PASS | PASS |

Pre-step hover (reason (i), prestep_hover.py, 3 s window before first xy step), max m / RMS m, new (p85):
| seed | window s | max m | RMS m |
|---|---|---|---|
| 1 | 75.15-78.15 | 0.0305 (p85 0.0563) | 0.0174 (p85 0.0432) |
| 2 | 74.01-77.01 | 0.0476 (p85 0.0419) | 0.0355 (p85 0.0316) |
| 3 | 74.81-77.81 | 0.0469 (p85 0.0739) | 0.0409 (p85 0.0612) |

## G5.3M mission (new / p85)
Limits: every waypoint min distance <= 1.0 m, vmax <= 5.5 m/s, nav 23 only.
| seed | worst wp m k1 new (p85) | worst wp m k2 new (p85) | vmax m/s k1 new (p85) | vmax m/s k2 new (p85) | key 1 | key 2 |
|---|---|---|---|---|---|---|
| 1 | 0.051 (p85 0.040) | 0.051 (p85 0.030) | 5.237 (p85 5.195) | 5.237 (p85 5.195) | PASS | PASS |
| 2 | 0.054 (p85 0.127) | 0.053 (p85 0.021) | 5.244 (p85 5.217) | 5.244 (p85 5.217) | PASS | PASS |
| 3 | 0.117 (p85 0.080) | 0.058 (p85 0.040) | 5.234 (p85 5.222) | 5.234 (p85 5.222) | PASS | PASS |
Key 1 worst = max over waypoints of per-waypoint minimum distance (`wp_min_dist_m`), as in p85.

## G5.3H hold in wind (new / p85)
Limit RMS <= 0.3 m. Validity (validity_g53h.py): yes for all three (nav [23], GPS_DLY 110, wind fx mean 0.184 N).
| seed | RMS m k1 new (p85) | RMS m k2 new (p85) | max m k1 new (p85) | max m k2 new (p85) | key 1 | key 2 | valid |
|---|---|---|---|---|---|---|---|
| 1 | 0.055 (p85 0.053) | 0.0549 (p85 0.0530) | 0.091 (p85 0.077) | 0.0908 (p85 0.0774) | PASS | PASS | yes |
| 2 | 0.057 (p85 0.053) | 0.0574 (p85 0.0527) | 0.093 (p85 0.073) | 0.0927 (p85 0.0734) | PASS | PASS | yes |
| 3 | 0.061 (p85 0.053) | 0.0614 (p85 0.0534) | 0.114 (p85 0.086) | 0.1144 (p85 0.0863) | PASS | PASS | yes |

## Values that moved by more than 30 % from p85
- G5.2 z overshoot s2 (0.047 vs 0.002) and s3 (0.000 vs 0.007); x overshoot s2 (+34 %) and s3 (-65 %); x settle on the original 2 % band (s1 3.38 vs 0.03, s3 6.00 vs 0.63; reported only, not gated).
- G5.2 pre-step hover max s1 (-46 %) and RMS s3 (-33 %).
- G5.3M worst-waypoint key 1 s2 (-57 %), key 1 s3 (+46 %); key 2 s1 (+70 %), key 2 s2 (+152 %), key 2 s3 (+45 %); all far below the 1.0 m limit.
- G5.3H max s3 (+33 %, 0.114 vs 0.086) for both keys; max s1/s2 +18 % to +27 % (below 30 %).
- Unchanged in verdict: all limits met with margin; all counts are 3/3 PASS on both keys.
