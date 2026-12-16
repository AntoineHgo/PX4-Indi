# G2/G4 re-fly on INDI freeze 95a59131 (p12)

47 INDI flights (R2 11, R4 18, R3 18), strictly sequential, same cells/seeds/order as results/p98_refly/g2g4_refly.
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647 (checked before pre-test and launch).
Copies of p98 scripts with only path/sha changes. Deviations: runner volume mount -> /tmp/indi_pr_control; step-yaw output ../p12_g2g4 (not p98).
Raw: build/p12_g2g4/<cell>/ and <cell>.out. Status: indi_flight/results/p12_refly/g2g4/status.txt (`cell rc ulg UTC`, DONE at end).
Pre-test: CELLS=indi_g2accel_z_amp1.0_s1 TMO_CAP=120 loop.sh -> rc 0, z.ulg present, run.json binary_sha256 = 733fdd59... PASS.
Batch launch: cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && setsid nohup bash indi_flight/results/p12_refly/g2g4/loop.sh > build/p12_g2g4/loop.log 2>&1 < /dev/null &
Loop pid: 3136621 (launched 2026-12-16 03:03 local).
Resume: rerun the same launch command; rc-0 cells in status.txt are skipped.
Scoring: not run. Scorers are the p85 ones with R=build/p12_g2g4 (not done here).
