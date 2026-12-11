# P8.5.f verdicts: gate rows re-flown on the new tuning (freeze D-FREEZE-8bd32ce9, binary 7dd93a74)

Directive 2026-12-08 step 5. INDI verdicts decide; PID (tuned, bench/params/quad5in_pid_tuned.params, same binary) is a
reference only (F-5). Both keys on every INDI row. Rows of the paused robustness work (G3, G5.11, G5.10, faults) keep
their P6 verdicts, "not re-flown on the new tuning".

| row | INDI (new freeze) | PID reference | P6 verdict (freeze 0986b4b7) | evidence |
|---|---|---|---|---|
| G2.RATE | PASSED 15/15, worst PM 45.40 deg, GM 9.10 dB, DM 23.7 ms | 10/10 margins (roll/pitch 400/800), worst PM 49.54, GM 7.15, DM 19.9 ms | PASSED | p85_g2, p85_g2_pid |
| G2.ATT / G2.ACCEL xy | PASSED 7/7, worst PM 49.57 deg, GM 8.64 dB | 6/6, worst PM 46.56, GM 15.92 | NOT PASSED (PM 30.5-32.8) | p85_g2, p85_g2_pid |
| G2.ACCEL z | NOT PASSED as written: 3/4, s2 INVALID (xcheck 2.34 vs 1.5 dB; margins PM 60.75 would pass) | 2/3, s3 INVALID (xcheck phase 12.3 vs 10 deg) | NOT PASSED (invalid cells) | p85_g2, p85_g2_pid; D-AUTO-C-P85ACCELZ |
| G2.STEP_RP | NOT PASSED 0/6: overshoot 15.8-17.0 % (limit 5), never settles in 2 %, gap 5.8-6.9 % | not flown (no PID step driver) | NOT PASSED (gap, OS 4-5.5 %) | p85_g2; D-P85-STEPRP-NOAMEND |
| G2.STEP_YAW | PASSED 3/3, settle 1000-1049 of 1350 ms, OS <= 0.11 % | not flown | PASSED | p85_g2 |
| G4.PROFILES | PASSED 18/18 | no PID G4 driver (P6 PID guard line) | PASSED | p85_g4 |
| G4.CHATTER | PASSED with stated limit: hover 9/9 clean, cruise 33.3 Hz harness line (D-OWNER-G4CHATTER) | P6 line 5.0-5.1e-4 | PASSED (stated limit) | p85_g4 |
| G5.2 | PASSED 3/3 (also on the original 6 cm band, worst settle 0.63 s) | 3/3 amended band; original band 1/3 (x settle 6.0 s) | NOT PASSED (x settle 4.06 s) | p85_g5_indi, p85_g5_pid; D-AMEND-G52-XYBAND |
| G5.3M | PASSED 3/3, worst wp 0.127 m | 3/3, 0.193 m | PASSED | p85_g5_indi, p85_g5_pid |
| G5.3H | PASSED 3/3, RMS 0.053 m | 3/3, 0.065 m | PASSED | p85_g5_indi, p85_g5_pid |
| G5.5 | PASSED 24/24, worst H 0.247 m (limit 0.5) | 10/24 (14 fail H, 0.502-0.71 m) | PASSED | p85_g5_indi, p85_g5_pid |

Tally on the new tuning: 9 of 11 rows PASSED, 2 NOT PASSED (G2.ACCEL z invalid cell, G2.STEP_RP overshoot). Moved
from P6: G2.ATT/ACCEL xy and G5.2 now pass. Regressed: STEP_RP overshoot 4-5.5 % -> ~16 % (still NOT PASSED either way).

Notes: PID G2.RATE key 1 marks its cells invalid only on its INDI-only run checks (no indi_control_status, nav 2);
key 2 valid 10/10. PID G2.RATE hole report 8/10 (two 800 Hz cells, controller holes <= 22.5 ms), not investigated
(reference only). INDI z cells Tp 10, PID z cells Tp 20 (the PID driver's period). PID o1 and velocity-step G5.5 cells
re-scored from build/p84b (same binary per p84b README, no p85 stamp).
