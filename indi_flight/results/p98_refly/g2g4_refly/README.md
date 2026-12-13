# G2 and G4 re-fly on the new INDI freeze

INDI only (no PID cells), 47 flights, strictly sequential in this order: R2, R4, R3.
Same drivers, scenarios, seeds and params as p85 (results/p85_plan/RUNS.txt lines 14-42, G2-STEP yaw, G4 section).
Binary: /tmp/indi_pr_control_f5/build/px4_sitl_indi/bin/px4, sha256 3d97667b35df322f90d035f8a883692a21dab7b80d2dd072840fabc13ea1435a (loop refuses otherwise).
Runner: results/p98_refly/run_wt_f5.sh. Every run gets run.json["p85"] (binary sha) from results/p85_plan/stamp_runjson.py.

Cells per leaf:
- R2 (11): G2.ACCEL indi_g2accel_z_amp1.0_s{1,2,3}, z_amp2.0_s1, x_amp2.0_s1, {x,y}_amp1.0_s{1,2,3}.
- R4 (18): G2.RATE indi_g2rate_{roll,pitch,yaw}_{800hz_s1,800hz_s2,400hz_s1,400hz_s2,267hz_s1} (15) + G2.STEP indi_g2step_yaw_s{1,2,3} (roll/pitch not flown).
- R3 (18): G4 indi_g4_{hover,cruise}_{quiet,typical,harsh}_s{1,2,3}.

Outputs: build/p98_g2g4/<cell>/ (z.ulg or flight.ulg, run.json) and build/p98_g2g4/<cell>.out. Nothing per-run in results/.
Status: results/p98_refly/g2g4_refly/status.txt, `cell rc ulg UTC`; last line DONE when all cells are flown.

Resume (detached):
  cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && setsid nohup bash indi_flight/results/p98_refly/g2g4_refly/loop.sh > build/p98_g2g4/loop.log 2>&1 < /dev/null &
rc-0 cells are skipped. CELLS="a b" restricts the set (no DONE then). TMO_CAP caps the per-flight docker timeout.

Scoring (not part of the batch; scorers unedited, run on host with /usr/bin/python3): results/p85_g2/SCORES.md (G2 ACCEL, RATE, STEP yaw; its Commands section; use R=build/p98_g2g4) and results/p85_g4/SCORES.md + results/p85_g4/score.sh (G4, set D=build/p98_g2g4/$N).
