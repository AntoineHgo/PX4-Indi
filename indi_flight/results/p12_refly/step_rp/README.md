# STEP_RP R5 re-fly on freeze 95a59131 (p12)
8 INDI flights, same cells/order as results/p98_refly/step_rp_r5 (driver results/p91_step_rp_shaped/step_drive.py, --jerk J 4 NAME SEED AXIS, 420 s timeout).
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647 (checked before pre-test and launch). Runner run_wt.sh: copy of the p12 g2g4 wrapper (mounts /tmp/indi_pr_control). Strictly sequential. Resume: rerun loop.sh, rc-0 cells skipped. Chain: ../chain_s493.sh.
Deviations from p98: binary path/sha; raw output build/p12_step/<cell>/ (arg ../p12_step/<cell>); container prefix p12st_; stamp_runjson.py writes run.json (sha) per cell (p98 did not).
Status: step_rp/status.txt (cell rc ulg UTC, DONE at end). Pre-test: none for this set (same driver as p98; first cell is the pre-test). Scoring not run (p98 key1 g2_step_rp_accel.py, key2 g2_step_rp_accel_key2.py --shaped).
