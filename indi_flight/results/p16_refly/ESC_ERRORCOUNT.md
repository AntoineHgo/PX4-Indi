# ESC error count in the P16 chain (G2, STEP_RP, G4, G5 R1, R6)
Question: which scored flights could the defect in g3/SCORES_INDI.md "READ FIRST" have affected (flown binary 4d47c8d3)?
Script: `indi_flight/bench/esc_errorcount_scan.py`. Table: `ESC_ERRORCOUNT.csv`. esc_status instance 0, whole log.

## Result
- 127/127 flights scanned, none skipped. Other .ulg copies in the cell folders are byte-identical to the scored log.
- esc_connectiontype is 0 in all 127.
- Error count rises in 3 flights only: r6/n2_L_s1 9928, n2_L_s2 9936, n2_L_s3 9936 (sum over motors).
- The other 124 show no rise, so this defect cannot have changed them.

## Rows meant to inject a telemetry fault (drivers, and SIM_GZ_ERPM_{LOSS,DRP,FRZ} read back from all 127 logs)
| rows | injection | error count rise |
|---|---|---|
| R6 N2 F_s1-s3 | SIM_GZ_ERPM_FRZ=1 (motor 0), p6_g5_n2_s297/drive.py | 0, as expected |
| R6 N2 L_s1-s3 | SIM_GZ_ERPM_LOSS=1 (motor 0), same driver | 9928-9936, as expected |
No other G5 or R6 row sets one of these non-zero. SIM_GZ_ERPM_DRP is set to 0 by the G5/R6 drivers and is non-zero in no log.

## Consequence for N2 L (scored PASS 3/3 in SCORES_R6.md)
- From code, not measured: with type 0 the module ignores the error-count rise (McIndiControl.cpp:335, MeasuredRotor.cpp:90).
  The held rpm has a fresh time, so entry was most likely refused by the frozen-rpm detector, as in N2 F.
- So N2 L does not show that the lost-frame path refuses entry. These three rows are the ones to re-fly on a fixed binary.
- Not confirmed from the logs: they carry no indi_control_status, so the frozen/stale masks cannot be read.
- /tmp/indi_pr_control HEAD is 7e34cc404b "report DShot as the connection type of simulated eRPM telemetry" (not flown here).
