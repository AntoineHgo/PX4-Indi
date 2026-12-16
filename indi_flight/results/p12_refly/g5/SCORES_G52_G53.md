# P12 G5.2 / G5.3M / G5.3H re-fly scores on freeze 95a59131 vs p98 (freeze ba446c3a)

Binary sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647 (run.json of each cell).
Flights build/p12_g5/<cell>/ (all rc 0). p98 values from results/p98_refly/g5_refly/SCORES_G52_G53.md.
Commands exactly as p98 (p85 recipe), with $B = indi_flight/bench, $W = build/p12_g5 and absolute paths.
G5.3M waypoints passed as `$W/indi_g53m_s$s/waypoints.json`; G5.3H key 1/2 and validity run with cwd $W.
Scorers unmodified (indi_flight/bench clean in git). Raw scorer output in `raw/`
(g52_s{1,2,3}.key{1,2}.txt, g52_prestep_hover.txt, g53m_s{1,2,3}.key{1,2}.txt, g53h.key{1,2}.txt, g53h.validity.txt).
No Traceback in any raw file. The g53h key 2 scorer also writes build/p12_g5/key2_g53_hold.txt (side file, not a result).

## Row results
| row | key 1 | key 2 | row result | key disagreement | scorer error | p98 (ba446c3a) |
|---|---|---|---|---|---|---|
| G5.2 velocity steps (3) | 3/3 PASS | 3/3 PASS | PASS | none on verdict | none | 3/3 both keys |
| G5.3M mission (3) | 3/3 PASS | 3/3 PASS | PASS | none on verdict | none | 3/3 both keys |
| G5.3H hold in wind (3) | 3/3 PASS | 3/3 PASS | PASS | none (RMS agree to 0.0003 m) | none | 3/3 both keys |

## G5.2 velocity steps (new / p98)
Limits: z os <= 0.3 m, x os <= 0.5 m, settle <= 4 s (band max(2 % d, 0.10 m)), z d >= 1, x d >= 2, nav 23, no LOC.
| seed | z d m k1 / k2 (p98 k1) | x d m k1 / k2 (p98 k1) | z os m k1 / k2 (p98) | x os m k1 / k2 (p98) | x settle s k1 / k2 (p98) | x settle s orig 2 % band k2 (p98) | z settle s k1 / k2 | LOC | key 1 | key 2 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2.00 / 2.015 (1.980) | 3.00 / 3.014 (2.960) | 0.018 / 0.018 (0.033) | 0.110 / 0.110 (0.076) | 0.07 / 0.07 (0.00) | 2.90 (3.38) | 0.00 / 0.00 | none | PASS | PASS |
| 2 | 2.00 / 2.008 (2.008) | 3.00 / 2.954 (3.010) | 0.009 / 0.009 (0.047) | 0.050 / 0.050 (0.106) | 0.00 / 0.00 (0.03) | 0.00 (0.37) | 0.00 / 0.00 | none | PASS | PASS |
| 3 | 2.00 / 2.026 (1.958) | 3.00 / 2.959 (2.921) | 0.075 / 0.075 (0.000) | 0.078 / 0.078 (0.035) | 0.00 / 0.00 (0.00) | 0.10 (6.00) | 0.00 / 0.00 | none | PASS | PASS |

Worst over seeds: z os 0.075 m (limit 0.3), x os 0.110 m (limit 0.5), x settle 0.07 s (limit 4), min z d 2.015 m (limit >= 1), min x d 2.954 m (limit >= 2).
Key 1 and key 2 agree on every overshoot to 0.001 m. Key 1 rounds the step sizes to 2 dp; key 2 gives the 3 dp values shown.
Pre-step hover (reason (i), prestep_hover.py, 3 s window before the first xy step), max m / RMS m, new (p98):
| seed | window s | max m | RMS m |
|---|---|---|---|
| 1 | 74.78-77.78 | 0.0201 (p98 0.0305) | 0.0097 (p98 0.0174) |
| 2 | 74.95-77.95 | 0.0403 (p98 0.0476) | 0.0258 (p98 0.0355) |
| 3 | 74.83-77.83 | 0.0301 (p98 0.0469) | 0.0262 (p98 0.0409) |

## G5.3M mission (new / p98)
Limits: every waypoint min distance <= 1.0 m, vmax <= 5.5 m/s, nav 23 only.
| seed | worst wp m k1 (p98) | worst wp m k2 (p98) | vmax m/s k1 / k2 (p98) | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 0.017 (0.051) | 0.014 (0.051) | 5.188 / 5.188 (5.237) | PASS | PASS |
| 2 | 0.029 (0.054) | 0.015 (0.053) | 5.225 / 5.225 (5.244) | PASS | PASS |
| 3 | 0.112 (0.117) | 0.073 (0.058) | 5.222 / 5.222 (5.234) | PASS | PASS |
Key 1 worst-wp = max over waypoints of the per-waypoint minimum distance (JSON `wp_min_dist_m`), as in p98. Key 2 uses its own window.
Nav state 23 only in all three (scorer reports `nav_state_values [23]`).

## G5.3H hold in wind (new / p98)
Limit RMS <= 0.3 m. Validity: g53h.validity.txt prints the run facts only (no yes/no line): nav [23] per the scorers,
GPS_DLY 110, wind fx mean first 12 s 0.184 N in all three (p98 recorded valid yes x3 on the same facts).
| seed | RMS m k1 / k2 (p98 k1) | max m k1 / k2 (p98 k1) | valid | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 0.042 / 0.0419 (0.055) | 0.071 / 0.0712 (0.091) | yes | PASS | PASS |
| 2 | 0.055 / 0.0553 (0.057) | 0.098 / 0.0981 (0.093) | yes | PASS | PASS |
| 3 | 0.061 / 0.0608 (0.061) | 0.111 / 0.1107 (0.114) | yes | PASS | PASS |

## Values that moved by more than 30 % from p98
- G5.2 z overshoot s2 (0.009 vs 0.047, -81 %), s1 (0.018 vs 0.033, -45 %), s3 (0.075 vs 0.000, from zero); x overshoot
  s1 (0.110 vs 0.076, +45 %), s2 (0.050 vs 0.106, -53 %), s3 (0.078 vs 0.035, +123 %). All far below the 0.3 / 0.5 m limits.
- G5.2 pre-step hover RMS s1 (-44 %) and s3 (-36 %); max s1 (-34 %) and s3 (-36 %). Window differs from p98.
- G5.3M key 1 worst-wp s1 (-67 %), s2 (-46 %); key 2 worst-wp s1 (-73 %), s2 (-72 %), s3 (+26 %). All far below the 1.0 m limit.
- G5.3H: no value moved by more than 30 % (RMS s1 -24 %, others within 5 %).
- Unchanged in verdict: all limits met with margin; all counts 3/3 PASS on both keys.
