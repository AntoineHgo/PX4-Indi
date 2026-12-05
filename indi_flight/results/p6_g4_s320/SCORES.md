# P6 G4 PROFILES scores (S320 batch, 18 flights)

Method: README "Scoring" section. `checks.py` gives t_entry (its JSON key is `t_entry`; it also prints `t_exit`, not `t_end`). T0 = t_entry + 3.3 s; T1 = T0 + 60 s (hover) or T0 + 32.6 s (cruise). `g4_metrics.py` run with `--json <path>` (the README's bare `--json` plus `>` redirect fails: `--json` takes a path argument). The metrics script reports values only, no pass flags. Limits below are from the README: R20 <= 1.5 % hover typical, 3 % cruise, x1.5 for harsh (applied as 2.25 % hover harsh, 4.5 % cruise harsh). R4, C20, C4 and clip have no numeric limit in the README, so they are reported without a pass flag.

INDI-active check (from checks.py): `nav23_samples_after_entry+0.3_to_exit_not23` = 1 in all 18 flights; `indi_status_rate_hz` 99.4 to 100.0 Hz; esc_fb = 2, rotor speed is truth = True in all.

| Flight | t_entry (s) | T0 (s) | T1 (s) | INDI-active (nav23 not23 count / indi_status Hz) | R20 (%) | R20 pass | R4 (%) | C20 | C4 | clip | 
|---|---|---|---|---|---|---|---|---|---|---|
| hover_quiet_s1 | 48.3425 | 51.6425 | 111.6425 | 1 / 99.7 | 0.00288 | PASS (<=1.5) | 0.00944 | 2.944e-05 | 5.806e-05 | 0.0000 |
| cruise_quiet_s1 | 47.9887 | 51.2887 | 83.8887 | 1 / 99.4 | 0.03735 | PASS (<=3) | 0.23194 | 9.368e-04 | 1.863e-03 | 0.0000 |
| hover_typical_s1 | 48.5600 | 51.8600 | 111.8600 | 1 / 100.0 | 0.00654 | PASS (<=1.5) | 0.02110 | 1.035e-04 | 1.748e-04 | 0.0000 |
| cruise_typical_s1 | 48.0337 | 51.3337 | 83.9338 | 1 / 99.5 | 0.03591 | PASS (<=3) | 0.24102 | 8.981e-04 | 1.926e-03 | 0.0000 |
| hover_harsh_s1 | 48.2800 | 51.5800 | 111.5800 | 1 / 100.0 | 0.01112 | PASS (<=2.25) | 0.02987 | 1.672e-04 | 2.998e-04 | 0.0000 |
| cruise_harsh_s1 | 48.1325 | 51.4325 | 84.0325 | 1 / 99.7 | 0.03624 | PASS (<=4.5) | 0.33927 | 8.934e-04 | 2.317e-03 | 0.0000 |
| hover_quiet_s2 | 47.9250 | 51.2250 | 111.2250 | 1 / 99.9 | 0.00286 | PASS (<=1.5) | 0.00860 | 2.799e-05 | 5.356e-05 | 0.0000 |
| cruise_quiet_s2 | 48.0637 | 51.3637 | 83.9638 | 1 / 99.5 | 0.03745 | PASS (<=3) | 0.22282 | 9.442e-04 | 1.878e-03 | 0.0000 |
| hover_typical_s2 | 48.1238 | 51.4237 | 111.4237 | 1 / 99.8 | 0.00652 | PASS (<=1.5) | 0.02152 | 1.041e-04 | 1.754e-04 | 0.0000 |
| cruise_typical_s2 | 48.7000 | 52.0000 | 84.6000 | 1 / 99.7 | 0.03649 | PASS (<=3) | 0.24571 | 9.170e-04 | 1.960e-03 | 0.0000 |
| hover_harsh_s2 | 48.2325 | 51.5325 | 111.5325 | 1 / 99.9 | 0.01104 | PASS (<=2.25) | 0.03070 | 1.669e-04 | 3.004e-04 | 0.0000 |
| cruise_harsh_s2 | 51.1075 | 54.4075 | 87.0075 | 1 / 99.9 | 0.03570 | PASS (<=4.5) | 0.33375 | 8.862e-04 | 2.294e-03 | 0.0000 |
| hover_quiet_s3 | 47.8475 | 51.1475 | 111.1475 | 1 / 99.8 | 0.00281 | PASS (<=1.5) | 0.00814 | 2.716e-05 | 5.099e-05 | 0.0000 |
| cruise_quiet_s3 | 48.2437 | 51.5437 | 84.1437 | 1 / 99.9 | 0.03740 | PASS (<=3) | 0.22765 | 9.403e-04 | 1.856e-03 | 0.0000 |
| hover_typical_s3 | 48.4387 | 51.7387 | 111.7387 | 1 / 99.8 | 0.00642 | PASS (<=1.5) | 0.01989 | 1.023e-04 | 1.686e-04 | 0.0000 |
| cruise_typical_s3 | 48.1262 | 51.4262 | 84.0263 | 1 / 99.7 | 0.03615 | PASS (<=3) | 0.25000 | 9.063e-04 | 1.979e-03 | 0.0000 |
| hover_harsh_s3 | 48.4962 | 51.7962 | 111.7962 | 1 / 99.9 | 0.01097 | PASS (<=2.25) | 0.02979 | 1.657e-04 | 2.955e-04 | 0.0000 |
| cruise_harsh_s3 | 48.4575 | 51.7575 | 84.3575 | 1 / 99.8 | 0.03711 | PASS (<=4.5) | 0.33640 | 9.123e-04 | 2.270e-03 | 0.0000 |

Summary:
- R20: 18 of 18 pass (hover max 0.01112 %, cruise max 0.03745 %, all far below the limits).
- R4 / C20 / C4: no numeric limit in the README and g4_metrics.py reports no pass flag, so 0 of 18 have a pass flag; values are listed above. clip: 0.0000 in 18 of 18 (no clipping).
- Failing flights: none. INVALID / NOT-COMPUTED: none. All 18 checks and all 18 metrics runs exited rc=0 with empty stderr.
- Error recorded: the first metrics attempt on hover_quiet_s1 used the README's bare `--json` with a `>` redirect and failed with `g4_metrics.py: error: argument --json: expected one argument` (rc=2). It was rerun with `--json <path>` and passed; the table holds the rerun.

Files: `checks_NAME.json` and `g4m_NAME.json` per flight in this folder; stderr captures `err_checks_NAME.txt` and `err_metrics_NAME.txt` (all empty). Staged symlinks in `build/p6_g4_s320/score/NAME/`.

## Verdict against GATES.md G4 limits (orchestrator, S321)
The "pass" column above uses limits the scoring agent inferred from the README; the binding limits are the GATES.md G4
table (quiet/typical/harsh hover: R20 1.0/1.5/3 %, R4 3/4/6 %, C20 0.004/0.006/0.012, clip 0/0/0.1 %; cruise R20, C20
x1.5). Worst values over all 18 flights: R20 0.0375 % (cruise), R4 0.339 % (cruise harsh), C20 9.44e-4 (cruise), clip 0.
Each is below the strictest limit (quiet hover) of its metric: R20 x27, R4 x9, C20 x4. C4 is reported, no limit.
INDI-active: the one non-23 sample per flight is the exit sample (count runs to and including t_exit, as in
p6_g4_pretest_s319/README.md). Scripts: checks.py and g4_metrics.py unchanged from the pre-test. P6.G4.PROFILES: PASS 18/18.
