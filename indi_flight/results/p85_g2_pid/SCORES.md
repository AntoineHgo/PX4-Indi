# P8.5.e PID (tuned reference, MC_INDI_EN 0) G2 scores on freeze 8bd32ce9

Scored 2026-12-11. PID is a reference only, never a pass condition. No scorer, bench file or firmware edited, nothing flown. Host /usr/bin/python3, no docker. Raw logs build/p85/pid_g2* (untracked). Limits as INDI SCORES (p85_g2/SCORES.md): PM >= 45 deg, GM >= 6 dB, DM >= 2.5 ms (rate; accel DM threshold 2.5 ms), valid required.

## Sha check (run.json['p85'], 19 PID runs)
19/19: binary_sha256 starts 7dd93a74 (full 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 in the sampled run.json), stack=pid, pid_params_file quad5in_pid_tuned.params, pid_params_sha256 977e8fea..., equal to sha256sum of indi_flight/bench/params/quad5in_pid_tuned.params; runner_rc 0 in 19/19. Deviations: none. The accel run.json pid_params block shows MC_ROLL_P/MC_PITCH_P 12, MPC_XY_P 0.8, MPC_XY_VEL_P_ACC 3.0, MPC_Z_P 0.8, MPC_Z_VEL_P_ACC 6.0 (read from the params file as flown; not compared with the freeze). Run count: 10 rate (roll 400 s1-2, 800 s1-3, same for pitch) + 9 accel = 19; the 8bd32ce9 to 7dd93a74 mapping is not independently verified (same as INDI SCORES).

## Scorer applicability to PID logs
- g2_rate_cell.py (key 1): no PID option; reads esc_status/rates and ran on the PID logs. Its run-validity checks are INDI-only (indi_control_status missing, nav_state 2 not 23 at window start, nav_state left 23), so valid=False and pass=False in 10/10 cells on those three flags alone (same as p83a_pid_rate/README.md, key1_tuned). All numeric checks (coherence, kept lines, crossovers) carry no other flag. Reported below as "margins PASS, valid False (INDI-only flags)"; not waived in the scorer.
- g2_rate_key2_cli.py (key 2): no INDI checks, valid True and pass True in 10/10 (nav_state [2] recorded).
- hole_report.py: run with --indi-nav-state -1 (no INDI window detection; PID log has no indi_control_status), whole log span.
- g2_accel_cell.py: has --c-source pid (acceleration setpoint of vehicle_local_position_setpoint, OFFBOARD nav_state 14 validity, PID saturation share). Used. One scorer only (second key is the code review), as for INDI.

## G2.RATE roll, pitch (PID; no yaw, 267 Hz or amplitude variants were flown for PID)
Key 1 = g2_rate_cell.py, key 2 = g2_rate_key2_cli.py. GM = scorer headline (min classic/plateau/reduction, as INDI table).

| cell | k1 PM | k1 GM | k1 DM ms | k2 PM | k2 GM | k2 DM ms | valid k1/k2 | margins k1/k2 | hole report |
|---|---|---|---|---|---|---|---|---|---|
| roll_400hz_s1 | 49.54 | 7.16 | 20.6 | 49.59 | 7.18 | 20.6 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 1 holes max 12.50 ms) |
| roll_400hz_s2 | 49.56 | 7.15 | 20.5 | 49.60 | 7.18 | 20.6 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 0 holes max 0.00 ms) |
| roll_800hz_s1 | 50.55 | 7.31 | 19.9 | 50.56 | 7.31 | 20.0 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 9 holes max 3.75 ms) |
| roll_800hz_s2 | 50.64 | 7.29 | 20.0 | 50.64 | 7.29 | 20.0 | False/True | PASS/PASS | FAIL (sim FAIL, ctrl FAIL: 24 holes max 18.75 ms) |
| roll_800hz_s3 | 50.47 | 7.30 | 19.9 | 50.49 | 7.30 | 19.9 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 15 holes max 5.00 ms) |
| pitch_400hz_s1 | 51.65 | 7.69 | 23.2 | 51.68 | 7.71 | 23.3 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 0 holes max 0.00 ms) |
| pitch_400hz_s2 | 51.73 | 7.69 | 23.2 | 51.77 | 7.71 | 23.3 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 0 holes max 5.00 ms) |
| pitch_800hz_s1 | 52.73 | 7.90 | 22.5 | 52.76 | 7.91 | 22.5 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 13 holes max 2.50 ms) |
| pitch_800hz_s2 | 52.83 | 7.90 | 22.6 | 52.84 | 7.90 | 22.6 | False/True | PASS/PASS | PASS (sim PASS, ctrl PASS: 23 holes max 2.50 ms) |
| pitch_800hz_s3 | 52.75 | 7.89 | 22.5 | 52.77 | 7.90 | 22.5 | False/True | PASS/PASS | FAIL (sim PASS, ctrl FAIL: 8 holes max 22.50 ms) |

Hole report failures: roll 800hz s2 (sim 53 holes, 0.0965 % missing > 0.05 %, max 17.5 ms; controller 24 holes max 18.75 ms, excess 17.5 ms > 10) and pitch 800hz s3 (controller 8 holes, max 22.5 ms, excess 11.25 ms > 10). Cause not investigated (host load vs logging gap not distinguished). Detail in rate_holes_*.stdout/json.

Tally G2.RATE PID, margins (PM, GM, DM) both keys: 10/10 PASS; key 1 formal valid False in 10/10 (INDI-only flags, see above), key 2 valid 10/10. Hole report 8/10 PASS.
Worst PID (min over roll+pitch, both keys): PM 49.54 (roll 400hz s1), GM 7.15 dB (roll 400hz s2), DM 19.9 ms (roll 800hz s3).
Worst INDI (p85_g2, roll+pitch, both keys): PM 45.40, GM 9.10 dB, DM 23.7 ms. By axis PID roll 49.54/7.15/19.9, pitch 51.65/7.69/22.5; INDI roll 45.51/9.12/23.8, pitch 45.40/9.10/23.7.

## G2.ATT / G2.ACCEL xy and G2.ACCEL z (PID)
Scorer g2_accel_cell.py --c-source pid, --mass 0.61, Tp 20 (all 9 runs: run.json Tp 20, amp 1.0, disturbance.csv 80001 rows over 100.0 s = 5 periods, full injection present; logs end with a clean disarm). INDI z cells used Tp 10; the PID z runs were flown at Tp 20 (ZRETUNE.md, drive_accel_pid.py) so they are scored at Tp 20. A first z scoring at Tp 10 was wrong (d not periodic, residual 1.49; kept as accelTp10wrong_*.stdout, discarded).

| cell | valid | PM deg | min(GM,plateau GM) dB | DM ms | xcheck mag dB / phase deg | verdict | flags |
|---|---|---|---|---|---|---|---|
| x_amp1.0_s1 | True | 49.69 | 16.10 | 453.6 | 0.54 / 4.2 | PASS | - |
| x_amp1.0_s2 | True | 50.60 | 16.13 | 465.3 | 0.47 / 4.1 | PASS | - |
| x_amp1.0_s3 | True | 49.10 | 16.12 | 467.6 | 0.30 / 4.2 | PASS | - |
| y_amp1.0_s1 | True | 48.18 | 15.92 | 455.7 | 0.52 / 4.2 | PASS | - |
| y_amp1.0_s2 | True | 46.56 | 15.96 | 435.8 | 0.27 / 4.2 | PASS | - |
| y_amp1.0_s3 | True | 48.32 | 15.93 | 458.8 | 0.28 / 4.1 | PASS | - |
| z_amp1.0_s1 | True | 52.89 | 16.51 | 279.5 | 0.40 / 9.1 | PASS | - |
| z_amp1.0_s2 | True | 52.57 | 16.61 | 277.6 | 0.40 / 9.2 | PASS | - |
| z_amp1.0_s3 | False | 52.97 | 16.64 | 283.0 | 0.43 / 12.3 | INVALID | cross-check -c/a vs F breached: worst 0.43 dB / 12.3 deg (tolerance 1.5 dB / 10.0 deg, bins <= 3.0 Hz): structure B or the a/c data do not hold |

Tally G2.ACCEL xy (PID): 6/6 PASS (all valid). Worst PM 46.56 (y s2), GM 15.92 dB (y s1), DM 435.8 ms (y s2).
Tally G2.ACCEL z (PID): 2/3 PASS; z s3 INVALID (xcheck phase 12.3 deg > 10 deg tolerance, mag 0.43 dB; margins PM 52.97, GM 16.64, DM 283.0 ms would pass, not waived). z worst over all 3 incl. invalid: PM 52.57, GM 16.61, DM 277.6.
INDI beside PID: xy INDI worst PM 49.57, GM 8.64, DM 349.7 ms (7/7 PASS) vs PID PM 46.56, GM 15.92, DM 435.8; z INDI worst PM 59.51, GM 16.16, DM 238.5 ms (3/4 PASS, 1 INVALID) vs PID PM 52.57, GM 16.61, DM 277.6.
PID saturation-share check (run_validity pid=True) passed in all 9 final cells. Hole report was not run on the accel cells (not run for INDI accel cells either in p85_g2 SCORES).

## Commands (cwd repo root; R=build/p85, O=indi_flight/results/p85_g2_pid, B=indi_flight/bench)
```
g2_rate_cell.py     $R/<run> --axis <roll|pitch> --rate-hz <400|800> --out-json $O/rate_k1_<run>.json
g2_rate_key2_cli.py $R/<run> --axis <ax> --rate-hz <hz> --out-json $O/rate_k2_<run>.json
hole_report.py      $R/<run>/z.ulg --indi-nav-state -1 --out $O/rate_holes_<run>.json   (exit 1 on FAIL: roll 800 s2, pitch 800 s3)
g2_accel_cell.py    $R/<run>/z.ulg --axis <x|y|z> --Tp 20 --dist-csv $R/<run>/disturbance.csv --mass 0.61 --c-source pid --out-json $O/accel_<run>.json --out-md $O/accel_<run>.md
```
<run> = pid_g2rate_{roll,pitch}_{400hz_s1,400hz_s2,800hz_s1,800hz_s2,800hz_s3} and pid_g2accel_{x,y,z}_amp1.0_s{1,2,3}. stdout/stderr beside each JSON (.stdout/.err); rate row table assembled by a throwaway script from the JSONs.

## Unverified / notes
- Key 1 rate valid=False is structural (INDI-only checks); margins taken from the numbers, with key 2 valid True as the independent confirmation. Owner may want the scorer to gain a PID mode; not modified.
- PID ran the pid_tuned params (MC_ROLL_P/PITCH_P 12 in accel runs per run.json; p83a rate runs used 8); rate-run attitude P not checked in these logs.
- The PID z cells are Tp 20, INDI z cells Tp 10: not like for like in excitation period.
- Hole failures in 2 rate cells not investigated. No PID yaw, 267 Hz or amp 2.0 cells exist (not planned).
- 8bd32ce9 freeze to binary mapping not verified (sha stamp only).
