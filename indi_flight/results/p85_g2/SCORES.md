# P8.5.b G2 INDI scores on freeze 8bd32ce9

Scored 2026-12-11 by the P8.5.b scoring agent. No scorer or limit edited. Host python /usr/bin/python3 (numpy, pyulog; no scipy needed by any scorer used). Raw logs build/p85/<run>.ulg and build/p85/<run>/ (not in git). Per-cell scorer outputs are flat files in this folder.

## Binary sha check (run.json['p85'])
35 INDI runs checked: binary_sha256 starts 7dd93a74 and stack=indi in 35/35; deviations: none. runner_rc values: ['0']. Full-hash of 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 seen in the sampled run.json; the 8bd32ce9 firmware-freeze to binary mapping is NOT independently verified here (only the binary sha stamp).

## G2.RATE (roll, pitch, yaw; 800/400 Hz s1-2, 267 Hz s1)
Limits: PM >= 45 deg, GM >= 6 dB (min of classic/plateau/reduction), DM >= 2.5 ms. Valid required. Key 1 = g2_rate_cell.py, key 2 = g2_rate_key2_cli.py (independent). Hole report = hole_report.py standalone (scorer reports it, does not score it per g2_rate_cell.py hole_summary docstring; GATES.md line 25 says it must exist before a cell counts, so it is shown separately).

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins | hole report |
|---|---|---|---|---|---|---|---|---|---|
| pitch_267hz_s1 | 45.67 | 9.72 | 29.3 | 45.71 | 9.76 | 29.4 | True/True | PASS | PASS |
| pitch_400hz_s1 | 45.61 | 9.10 | 26.5 | 45.63 | 9.12 | 26.5 | True/True | PASS | FAIL (controller 1 hole(s), max 284 ms) |
| pitch_400hz_s2 | 45.65 | 9.12 | 26.5 | 45.66 | 9.14 | 26.6 | True/True | PASS | FAIL (controller 1 hole(s), max 545 ms) |
| pitch_800hz_s1 | 45.40 | 10.89 | 23.7 | 45.40 | 10.89 | 23.7 | True/True | PASS | PASS |
| pitch_800hz_s2 | 45.48 | 10.88 | 23.8 | 45.49 | 10.88 | 23.8 | True/True | PASS | PASS |
| roll_267hz_s1 | 45.63 | 9.72 | 29.2 | 45.67 | 9.77 | 29.3 | True/True | PASS | FAIL (controller 1 hole(s), max 748 ms) |
| roll_400hz_s1 | 45.64 | 9.12 | 26.5 | 45.65 | 9.13 | 26.6 | True/True | PASS | PASS |
| roll_400hz_s2 | 45.58 | 9.12 | 26.4 | 45.60 | 9.13 | 26.4 | True/True | PASS | FAIL (controller 1 hole(s), max 424 ms) |
| roll_800hz_s1 | 45.51 | 10.86 | 23.8 | 45.51 | 10.86 | 23.8 | True/True | PASS | PASS |
| roll_800hz_s2 | 45.52 | 10.94 | 23.8 | 45.52 | 10.94 | 23.8 | True/True | PASS | PASS |
| yaw_267hz_s1 | 52.30 | 11.72 | 31.8 | 52.34 | 11.77 | 31.8 | True/True | PASS | FAIL (controller 1 hole(s), max 724 ms) |
| yaw_400hz_s1 | 51.32 | 11.29 | 28.4 | 51.35 | 11.31 | 28.4 | True/True | PASS | FAIL (controller 1 hole(s), max 364 ms) |
| yaw_400hz_s2 | 51.52 | 11.37 | 28.6 | 51.55 | 11.41 | 28.6 | True/True | PASS | PASS |
| yaw_800hz_s1 | 49.92 | 10.69 | 24.9 | 49.92 | 10.68 | 24.9 | True/True | PASS | FAIL (controller 9 hole(s), max 281 ms) |
| yaw_800hz_s2 | 49.97 | 10.67 | 24.9 | 49.97 | 10.68 | 24.9 | True/True | PASS | PASS |

Tally G2.RATE margins, both keys: 15/15 PASS. Worst over both keys: PM 45.40, GM 9.10, DM 23.7 ms. Key disagreement: none on verdict (PM within 0.1 deg, GM within 0.1 dB). Hole report: 8/15 PASS; failures are single controller holes (indi_control_status, INDI window) of 281-748 ms (one cell 9 holes) in the other 7 cells. Unverified whether these holes are real controller gaps or a logging gap; not investigated.

## G2.ATT / G2.ACCEL xy and G2.ACCEL z
Scorer g2_accel_cell.py (one scorer; the second key of this row is the code review, not a second scorer, per PLAN_P85). Limits PM >= 45 deg, GM >= 6 dB (min of classic/plateau), DM >= 2.5 ms, valid. xy Tp 20, z Tp 10, --mass 0.61 (as P6 and p82f2_confirm). Cross-check (xcheck) tolerance 1.5 dB / 10 deg on bins <= 3 Hz; a breach makes the cell INVALID.

| cell | valid | PM deg | GM dB (min classic/plateau) | DM ms | xcheck mag dB / phase deg | verdict | flags |
|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 52.13 | 8.77 | 374.3 | 0.86 / 8.0 | PASS | - |
| x_amp1.0_s2 | True | 51.20 | 8.76 | 367.2 | 0.68 / 8.0 | PASS | - |
| x_amp1.0_s3 | True | 49.57 | 8.64 | 349.7 | 0.89 / 9.6 | PASS | - |
| x_amp2.0_s1 | True | 52.86 | 8.97 | 400.3 | 0.27 / 9.4 | PASS | - |
| y_amp1.0_s1 | True | 50.72 | 8.74 | 356.5 | 1.25 / 7.9 | PASS | - |
| y_amp1.0_s2 | True | 50.56 | 8.77 | 353.0 | 0.44 / 7.8 | PASS | - |
| y_amp1.0_s3 | True | 49.95 | 8.78 | 351.5 | 1.43 / 7.9 | PASS | - |
| z_amp1.0_s1 | True | 60.78 | 16.16 | 247.8 | 0.97 / 6.5 | PASS | - |
| z_amp1.0_s2 | False | 60.75 | 16.17 | 238.5 | 2.34 / 9.9 | INVALID | cross-check -c/a vs F breached: worst 2.34 dB / 9.9 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold |
| z_amp1.0_s3 | True | 59.51 | 16.19 | 241.8 | 0.61 / 6.4 | PASS | 1 line(s) with coherence < 0.9 within one decade of a crossover dropped (0.30 Hz); margins on the kept lines |
| z_amp2.0_s1 | True | 61.55 | 16.21 | 254.0 | 0.32 / 6.7 | PASS | 2 line(s) with coherence < 0.9 within one decade of a crossover dropped (0.20 Hz, 0.30 Hz); margins on the kept lines |

Tally G2.ACCEL z: 3/4 PASS (z amp1.0 s2 INVALID on the xcheck magnitude 2.34 dB > 1.5 dB; its margins PM 60.75, GM 16.17, DM 238.5 ms would pass if the xcheck were waived; not waived, record as INVALID, needs an owner decision or re-fly). G2.ATT/ACCEL xy: 7/7 PASS, worst PM 49.57 (x amp1 s3), worst GM 8.64 (x amp1 s3), worst DM 349.7 ms. z worst PM 59.51, GM 16.16.

## G2.STEP_RP (roll, pitch, amplitude from Q55 acceleration step; limits overshoot <= 5 %, 2 % settle <= 450 ms)
Key 1 = g2_step_rp_accel.py --json-dir (the scorer the P6 evidence used, p6_g2_step_rp_s343/README.md; the plan text names g2_step_metrics.py, which needs vehicle_attitude_setpoint that the INDI mode does not publish, so it was not used for roll/pitch). Key 2 = g2_step_rp_accel_key2.py (independent). a_sp 2.6277 m/s2.

| cell | k1 OS % (filt) | k1 settle | k1 gap % | k2 OS % | k2 settle | k2 gap % | verdict |
|---|---|---|---|---|---|---|---|
| roll s1 | 16.98 | never | 6.93 | 16.98 | never | 6.92 | FAIL / FAIL |
| roll s2 | 16.42 | never | 5.84 | 16.42 | never | 5.84 | FAIL / FAIL |
| roll s3 | 16.50 | never | 6.31 | 16.50 | never | 6.31 | FAIL / FAIL |
| pitch s1 | 16.53 | never | 6.70 | 16.53 | never | 6.70 | FAIL / FAIL |
| pitch s2 | 15.79 | never | 6.65 | 15.79 | never | 6.65 | FAIL / FAIL |
| pitch s3 | 16.45 | never | 6.80 | 16.45 | never | 6.80 | FAIL / FAIL |

Tally G2.STEP_RP: 0/6 PASS, both keys FAIL on every cell: overshoot 15.8-17.0 % (limit 5), never settles inside +-2 % (limit 450 ms), steady gap 5.8-6.9 %. Keys agree. (P6 on the previous freeze: overshoot 4-5.5 %, gap ~9 %, also FAIL.)

## G2.STEP_YAW (45 deg step; limits overshoot <= 5 %, 2 % settle <= 1350 ms)
Key 1 = g2_step_metrics.py --sp-source trajectory_setpoint, key 2 = t127_step_metrics_key.py --sp-source trajectory_setpoint (est_g2 rows decide, as in P6).

| cell | k1 OS % | k1 settle ms | k2 est_g2 OS % | k2 settle ms | gt_g2 OS % / settle | verdict |
|---|---|---|---|---|---|---|
| yaw s1 | 0.02 | 1000.00 | 0.02 | 1000.0 | 0.00 / nan | PASS |
| yaw s2 | 0.00 | 1048.75 | 0.00 | 1048.8 | 0.00 / nan | PASS |
| yaw s3 | 0.11 | 1031.25 | 0.11 | 1031.2 | 0.00 / nan | PASS |

Tally G2.STEP_YAW: 3/3 PASS both keys (settle 1000-1049 ms of 1350, overshoot <= 0.11 %). gt_g2 settle is NaN (truth never inside 2 % band in-window; the P6 evidence also decided on est_g2, truth settle there 1119-2914 ms); noted, not a gate input per P6 precedent.

## Commands (cwd repo root; R=build/p85, O=indi_flight/results/p85_g2, B=indi_flight/bench)
```
g2_rate_cell.py    $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k1_<run>.json
g2_rate_key2_cli.py $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k2_<run>.json
hole_report.py     $R/<run>/z.ulg --out $O/rate_holes_<run>.json   (first try with the run dir failed: it wants flight.ulg, the rate dirs hold z.ulg)
g2_accel_cell.py   $R/<run>/z.ulg --axis <x|y|z> --Tp <20|20|10> --dist-csv $R/<run>/disturbance.csv --mass 0.61 --out-json $O/accel_<run>.json --out-md $O/accel_<run>.md
g2_step_rp_accel.py --json-dir $O $R/indi_g2step_{roll,pitch}_s{1,2,3}      (> step_rp_k1_table.txt)
g2_step_rp_accel_key2.py $R/indi_g2step_<a>_s<n>/flight.ulg                 (> step_rp_k2_<a>_s<n>.txt)
g2_step_metrics.py --sp-source trajectory_setpoint $O/step_yaw_k1.json $R/indi_g2step_yaw_s{1,2,3}
t127_step_metrics_key.py --sp-source trajectory_setpoint $R/indi_g2step_yaw_s<n> $O/step_yaw_k2_s<n>.md
```
All scorers run with /usr/bin/python3 on the host, no docker.

## Unverified / notes
- xy accel runs were flown with gain_set F overrides in run.json (MC_INDI_ROLL_P/PITCH_P 9.0, XY_P 0.6, XY_VP 2.4), z runs with none; whether those match the 8bd32ce9 freeze defaults was not checked here.
- g2_rate_cell k1 stdout JSON has no 'verdict' field in the --out-json; PASS taken from its 'pass' and 'valid' fields (all True).
- Standalone hole_report failures (7/15 rate cells) are not folded into the margin verdict; flagged for the owner.
- Key 2 for G2.ACCEL does not exist as a scorer.
