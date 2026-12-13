# S472 re-fly of 4 G2 margin cells (new INDI freeze, binary 3d97667b)

Batch: `CELLS="indi_g2accel_x_amp2.0_s1 indi_g2rate_pitch_800hz_s2 indi_g2rate_roll_800hz_s1 indi_g2rate_roll_400hz_s1" bash loop.sh`
(run in the background with a 30 min cap, since the foreground tool limit is 10 min; same command otherwise).
Old S471 status lines kept with prefix `#S471-superseded`. Old outputs kept as `build/p98_g2g4/<cell>.s471/` and `<cell>.s471.out`.
All four new flights: rc 0, no FAILED in the driver .out, z.ulg present. Pitch s2 driver output ends OK and disturbance.csv has 24002 lines (the S471 failure was an empty csv).

Limits: GM >= 6 dB, PM >= 45 deg, DM >= 2.5 ms, valid on both keys, hole report PASS (hole_report.py, as in SCORES_R4_G2RATE.md). Accel cell: key 2 does not exist (g2_accel_cell.py only).

Raw outputs: `r2/accel_<cell>_s472.{json,md,stdout,err}` (accel) and `r4/rate_k1_<cell>_s472.json`, `rate_k2_<cell>_s472.json`, `rate_holes_<cell>_s472.json` (+ `.stdout`) for the rate cells.

## Per-cell results

GM = min(classic, plateau) dB as in the scorers. "S471" = old value from SCORES_R2_G2ACCEL.md / SCORES_R4_G2RATE.md on the same cell.

| cell | valid k1/k2 | GM dB k1 / k2 | PM deg k1 / k2 | DM ms k1 / k2 | hole report | verdict | S471 (GM / PM / DM ms; holes) |
|---|---|---|---|---|---|---|---|
| indi_g2accel_x_amp2.0_s1 | True / n.a. | 8.19 (classic 8.77) / n.a. | 48.40 / n.a. | 369.1 / n.a. | n.a. (accel cell) | PASS (scorer; per-bin xcheck breach, see below) | INVALID (setpoint_hold); 8.20 / 48.20 / 369.2 |
| indi_g2rate_roll_800hz_s1 | True / True | 10.51 / 10.45 | 45.21 / 45.20 | 24.2 / 24.3 | FAIL: sensor_gyro 50 holes (max 7.5 ms); sim-info ground truth (10851-10928 holes) | MARGINS PASS, HOLES FAIL (not clean) | 10.70 / 10.66 (k1 45.33, k2 45.30) / 24.1; holes FAIL (sensor_gyro 11, vehicle_angular_velocity 14, actuator_motors 17, max 15 ms) |
| indi_g2rate_roll_400hz_s1 | True / True | 9.19 / 9.20 | 44.87 / 44.89 | 26.4 / 26.5 | FAIL: indi_control_status 38 holes (max 394 ms); sim-info ground truth | FAIL (PM < 45 on both keys) | 9.17 / 9.18 (k1 45.19, k2 45.21) / 26.4; holes FAIL (vehicle_local_position_setpoint 0 holes, max 24 ms) |
| indi_g2rate_pitch_800hz_s2 | True / True | 10.48 / 10.43 | 45.24 / 45.24 | 24.3 / 24.3 | FAIL: sensor_gyro 88 holes (max 7.5 ms); sim-info ground truth | MARGINS PASS, HOLES FAIL (not clean) | INVALID (flight failed, empty disturbance.csv); not scored |

Notes per cell:
- **accel x_amp2.0_s1**: valid, PM 48.40, GM 8.19 (plateau) and DM 369.1 ms pass. Per-bin cross-check breaches at 0.20, 2.55 and 2.90 Hz (worst 0.25 dB / 12.4 deg). The 0.20 and 2.90 Hz bins match the R2 xy class explained in EXPLAIN_R2_XCHECK.md (F5 velocity integral absent from scorer model F). The 2.55 Hz bin is new in this cell and has no explanation yet; it needs an ANOMALIES.md line before the cell counts.
- **roll_800hz_s1**: margins PASS on both keys (PM 45.2, GM 10.5 dB, DM 24.2 ms), but the hole report still fails on sensor_gyro, a gate topic (50 holes, max 7.5 ms). The S471 gate-topic holes on vehicle_angular_velocity and actuator_motors no longer appear. Under the G2 hole precedent this cell is not clean and needs an owner decision or another re-fly.
- **roll_400hz_s1**: PM 44.87 (k1) and 44.89 (k2) are below the 45 deg limit on both keys (S471 was 45.19), so this is a margin FAIL, not a hole question. The new flight has a 394 ms indi_control_status hole inside the INDI window, which the S471 flight did not have. The PM drop could be related but is not verified.
- **pitch_800hz_s2**: flight OK this time. Margins PASS on both keys. Hole report FAILs on sensor_gyro (88 holes, max 7.5 ms), a gate topic, same class as roll_800 s1.

## Verdict

- accel x_amp2.0_s1: PASS by scorer (valid), with a new 2.55 Hz xcheck breach to explain. R2 row closes once that is written up.
- roll_800hz_s1: margins PASS, hole FAIL (sensor_gyro). Not clean.
- roll_400hz_s1: FAIL (PM 44.87/44.89 < 45 on both keys), holes also FAIL.
- pitch_800hz_s2: margins PASS, hole FAIL (sensor_gyro). Not clean.

Rate row R4 is not closed: roll_400 fails margins, and roll_800 and pitch_800 fail the hole report on sensor_gyro.

## Unverified / notes

- Concurrent run: a second batch (`run_wt_f5.sh -n r3g4`, G4 hover/cruise, pid 96457, started 17:38:13) was running in parallel with this batch (started 17:38:16) from docker container `px4-indi-r3g4`. This was not started by this task. Port sharing was not checked. Any effect on the four flights is unverified.
- The loop did not write DONE (CELLS set), as designed.
- Rate key-1 for roll_400 returned exit code 1 because the scorer's pass is False. The JSON is complete and was used.
- sensor_gyro hole counts are new in these flights (S471 roll_800 had 11). Their cause is not diagnosed.
- Nothing committed. loop.sh and scorers unedited.
