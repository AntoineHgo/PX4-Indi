# Key 2: is the STEP_RP truth taken at the model origin instead of the CG?

**CONFIRMED** (offset and inflation). The CG overshoot values are higher than claimed; every row still fails.
Script: `indi_flight/bench/key2_step_cg_check.py` (`--selftest` passed before the `--g3` option was added; not re-run after).

## Geometry, from source
- Truth: `GZBridge::poseInfoCallback` (/tmp/indi_pr_control) takes the pose named `_model_name` (model origin). `vehicle_local_position_groundtruth` and `sim_ground_truth` x, v, a are that point (v, a = backward differences).
- Flown `gz_model_info.txt` (step_roll_j4_s1): base_link (0.566 kg, inertial pose 0) and 4 rotors (0.011 kg each, x, y = +-0.0795) are all at z = +0.065 (FLU) from the model origin; sensors are massless, IMU at base_link.
  It comes from `quad5in_base/model.sdf` model pose `0 0 0.065`, merge-included by `quad5in`.
- **CG = (0, 0, -0.065) m in body FRD** (0.61 kg).

## Fit on the logs (independent of the source value)
f_imu - R^T(a_truth - g) = [alpha x + (w x)^2] r + bias, 20 Hz low-pass, lag fitted 0.00 ms.
r_z = -0.0648 to -0.0649 m on 8/8 (3D fit: z -0.0648, x,y within 4 mm). Horizontal residual rms: r = 0: 0.077-0.081; source r: 0.002 m/s2.
Rates: truth and IMU 800 Hz nominal; lpos truth 691 Hz mean (dropouts), median dt 1.25 ms, max 5 ms.
Side note: `vehicle_angular_velocity_groundtruth` holds Euler-angle rates, not body rates (GZBridge.cpp line ~879).

## Scores (overshoot %, settle ms; k1 / k2 = the two scorer definitions)
| run | OS origin (reproduced) | OS at CG | OS from IMU R f + g | k1 settle origin -> CG | k2 settle origin -> CG | gate at CG |
|---|---|---|---|---|---|---|
| roll j4 s1 | 15.01 | 6.09 | 5.98 | never -> never | 701 -> 708 | FAIL |
| roll j4 s2 | 14.10 | 5.80 | 5.78 | never -> never | 705 -> 703 | FAIL |
| roll j4 s3 | 14.72 | 5.80 | 5.69 | 1450 -> never | 958 -> 672 | FAIL |
| pitch j4 s1 | 23.45 | 10.53 | 10.44 | never -> never | 700 -> 722 | FAIL |
| pitch j4 s2 | 23.68 | 10.99 | 10.88 | never -> never | 984 -> 721 | FAIL |
| pitch j4 s3 | 22.63 | 10.04 | 9.88 | never -> never | 892 -> 714 | FAIL |
| roll j8 s1 | 46.38 | 25.39 | 25.26 | 1053 -> never | never -> 980 | FAIL (reported) |
| pitch j8 s1 | 43.72 | 23.63 | 23.49 | 999 -> never | 996 -> 945 | FAIL (reported) |

Origin OS and k2 settle equal SCORES_STEP_RP.md on all 8. Shifting the correction by +-1.25 ms moves CG OS by < 0.3 points.
Claimed about 5 % / 9 %: measured 5.8-6.1 (limit 5) / 10.0-11.0. Settle stays > 450 ms.

## Other rows reading truth at the origin
Size: position horizontal <= 0.065 sin(tilt) (0.017 m at 15 deg, 0.050 m at 50 deg), vertical 0.065 (1 - cos tilt) (2 mm at 15 deg); velocity <= 0.065 w (0.065 m/s per rad/s); acceleration about 0.065 alpha.

| row (scorer) | reads | effect / verdict |
|---|---|---|
| G3 item 5 (g3_checks, _key2) | position | about -0.013 to -0.018 m on the draws checked. **Draw 108: 0.303 -> 0.290, draw 145: 0.311 -> 0.298, FAIL -> PASS at CG** (key 1 logic). 46: 0.379 -> 0.364, 47: 0.430 -> 0.412, 146: 0.414 -> 0.398, still FAIL. 147, 149: not obtained at CG. G3 stays NOT PASSED |
| G3 item 3 (same) | position | <= 0.065 sin(tilt); no flip in the draws compared (partial) |
| G5.2 (g51_g52_key2, g52_check) | position | <= 0.02 m at 15 deg against margins >= 0.28 m: no flip expected |
| G5.3M / G5.3H (g53_*) | position, velocity | wp 0.08 vs 1.0, hold 0.10 vs 0.3 m; vmax 5.24 vs 5.5 m/s (needs w 4 rad/s): no flip expected |
| G5.5 (results/p6_g5_5_s311/score_g55.py, reads not checked) | unverified | tightest: end abs(vx) 0.079 vs 0.1 m/s (needs w 0.32 rad/s at the end) |
| G5.7 (g55_g57_key2, g57_check) | position, velocity, ax, ay | min speed 1.58 vs 1.5 m/s: needs w about 1.2 rad/s at that sample; unverified |
| G5.8, N rows (p6_g5_8 scorers, n1n4_*, n3_stale_hold) | position (which of these read truth not all checked) | excursion / dip 0.04-0.13 m vs 0.3-1 m: no flip expected; unverified |
| G2.ACCEL (g2_accel_cell) | truth v, p only for the PID recon path | INDI rows use the logged command and accelerometer: not affected |
| G2.ATT, G2.RATE, G4.PROFILES | rates / attitude / actuators | no lever-arm term (from grep and table columns, not a full code read) |
| G4.CHATTER key 2 | reads truth x, y, z | use not checked |

## Not finished / unverified
- G3 full re-scan at CG timed out (single core): 39 draws finished in the parallel-style run (no item 3 / 5 flip among them) plus the failing draws above; a PASS -> FAIL flip elsewhere is not excluded. Key 2 G3 scorer not run at CG.
- To finish: `PYTHONPATH=/tmp/f1_pydeps /usr/bin/python3 -u indi_flight/bench/key2_step_cg_check.py --g3 /tmp/<dir> build/p16_refly/g3b/run_*.ulg.zst` (run in background).
- G5 / N effects are bounds against reported margins, not re-scored.
- build/q72_causes/ and the "Correction to Q72" text were not opened; one grep over QUESTIONS.md printed a single line about roll/pitch authority saturation.
