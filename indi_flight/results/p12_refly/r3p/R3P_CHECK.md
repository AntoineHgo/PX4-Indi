# R3P check: which v4 rows (passed on freeze 95a59131) are unaffected by the Q67 fix (84a820713c)

Scope: parts 1 and 2 of the rule (D-OWNER-Q67 item 5). Part 3 (spot re-fly) is not run here. Nothing was flown or built.

## 1. Diff argument
Diff `95a591312a..84a820713c`: gz bridge writes `esc_status.counter = ++counter` (instance 0 only, uint16);
McIndiControl copies it to `MeasuredRotor::Input.esc_counter`; MeasuredRotor::ingest changes one line.
- Old: `failed = has_sample && error_count != last`. New: `failed = has_sample && error_delta != 0 && counter_delta <= error_delta`.
- error_delta == 0 gives `failed == false` in both. error_delta != 0 and counter static (0) gives `failed == true` in both. So with no
  esc_errorcount rise (and on any rise with a static counter) the new code is bit-identical in behaviour. The new baseline
  `motor.esc_counter` is written at the same place as `motor.error_count` and is only read in that expression. A decreasing/wrapping
  error count gives a huge uint32 error_delta, so `counter_delta <= error_delta` holds and the result is "failed" as before.
- Readers of esc_status `counter` in the whole tree (grep of src/, non-driver readers):
  - mc_indi_control (McIndiControl.cpp:325): the new reader, only used inside the rule above.
  - mavlink ESC_INFO stream (streams/ESC_INFO.hpp:91,139): copies the sum of instance counters into the outgoing MAVLink ESC_INFO.counter.
    Telemetry output only, no control path; scheduling does not depend on it. The value changes (was 0).
  - logger: logs the whole topic; esc_status already in logged_topics, field value only.
  - NOT readers: commander escCheck.cpp (uses esc[i].timestamp, online flags, failures, current/rpm; no `counter`), MotorFailureDetector
    (takes `esc[i].timestamp`), EscBattery, VehicleAngularVelocity (dynamic notch), FakeImu, failure_injection (copies the struct), ESC_STATUS
    mavlink stream, sih/simulator_mavlink (their own publishers). Driver writers (dshot, uavcan, voxl_esc, tap_esc, vertiq, cyphal)
    already set counter on real hardware; the PX4 pipeline is therefore used to a non-zero counter.
- Conclusion: the bridge change cannot change a PID row's control or health behaviour (no consumer on the path reads it). Rows are
  unaffected as far as the code path is concerned unless esc_errorcount rises (then part 2 decides).
- Residual (not affecting rows with no rise): counter reset on driver restart and stale baselines after a long disabled run (key-2
  minors, bounded to one sample, and again only on an error rise).

## 2. Logs (scan: indi_flight/bench/esc_errcount_scan.py, self-test passes: `--selftest`)
Instance fed by the driver (multi_id 0), armed intervals from vehicle_status.arming_state == 2. Per-log lines:
scan_g2g4.txt (47 logs), scan_g5.txt (33), scan_step_rp.txt (8), scan_r6.txt (39), all in this directory. 127 logs, all armed > 0 s and with
tens of thousands of esc_status samples each.

| row | logs | logs with increments |
|---|---|---|
| v4.G2.RATE (15 rate cells) | 15 | 0 |
| v4.G2.ACCEL (11) | 11 | 0 |
| v4.G2.STEP_YAW | 3 | 0 |
| v4.G4 (18) | 18 | 0 |
| v4.G2.STEP_RP (NOT PASSED row) | 8 | 0 |
| v4.G5 R1 (33) | 33 | 0 |
| v4.G5 R6: G5.7, G5.8 rc/link, G5.9K, N1N4, N2 F, N2 G, N3, N5 | 36 | 0 |
| v4.G5 R6 N2 L s1, s2, s3 | 3 | 3: motor 0 only, 9936 / 9935 / 9945 increments, first at about 52 s |

Only G5 R6 N2 L has increments, as stated by the owner. No other row shows any.

## 3. Per row verdict and spot cell
Verdict "unaffected" = (1) + (2) hold. The spot cell must still agree (part 3). Loops cannot be rerun as is: loop.sh checks the old
sha (733fdd59) and skips rc-0 cells in the old status.txt, so run a copy with sha 688d81b6 and a fresh status/out dir (same driver
line, binary /tmp/indi_pr_control/build/px4_sitl_indi). Driver lines below are those in each row's loop.sh
(`$D` = indi_flight/results, `@W@`/`@WA@` = run dir), run through the row's run_wt.sh.

| row | verdict | spot cell and driver line |
|---|---|---|
| v4.G2.RATE | unaffected | indi_g2rate_roll_400hz_s1: `python3 $D/p6_g2_rate_s329/drive.py 4 @WA@ 1 roll 10 0.003 400` (150 s) |
| v4.G2.ACCEL | unaffected | indi_g2accel_z_amp1.0_s1: `python3 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 1 z 10 1.0` (200 s) |
| v4.G2.STEP_YAW | unaffected | indi_g2step_yaw_s1: `python3 $D/p6_g2_step_yaw_s343/step_drive.py 4 ../p12_g2g4/indi_g2step_yaw_s1 1 yaw` (420 s) |
| v4.G4 | unaffected | indi_g4_hover_harsh_s1 (harshest profile): `python3 $D/p6_g4_pretest_s319/drive.py hover harsh 1 @W@` (420 s) |
| v4.G2.STEP_RP | unaffected, row stays NOT PASSED (0/6 gated, OS 14.6-23.8 %) | optional: step_roll_j4_s1: `python3 $RES/step_drive.py --jerk 4 4 ../p12_step/step_roll_j4_s1 1 roll`, `RES=indi_flight/results/p91_step_rp_shaped` (420 s) |
| v4.G5 R1 (33) | unaffected | vstep_indi_s1: `python3 indi_flight/results/p84b_campaign/drive.py offb_vel_step ../p12_g5/vstep_indi_s1 1 indi` (420 s) |
| v4.G5 R6 except N2 L | unaffected | n2_F_s1 (shortest, 60 s of flight): `python3 $D/p6_g5_n2_s297/drive.py 4 @W@ 1 F` (cap 300 s) |
| v4.G5 R6 N2 L | AFFECTED (increments in all 3 logs) | re-fly n2_L_s1, n2_L_s2, n2_L_s3: `python3 $D/p6_g5_n2_s297/drive.py 4 @W@ $s L` (300 s each), already in D-OWNER-Q67 item 5 |

Note: the N2 cells use r6/loop.sh `fly N2 n2_${c}_s$s $s 300 60 $D/p6_g5_n2_s297/drive.py 4 @W@ $s $c` (line 71); G5.7 would also need the G7
gate and params filter (line 20), so n2_F is the simpler R6 spot cell.
