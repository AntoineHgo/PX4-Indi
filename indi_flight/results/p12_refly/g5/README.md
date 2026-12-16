# G5 R1 re-fly on freeze 95a59131 (p12)
33 INDI flights (G5.2 3, G5.3M 3, G5.3H 3, lem6 3, vstep 3, o2-o7 18), copy of results/p98_refly/g5_refly/g5_loop.sh.
Binary: /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 733fdd59a19531647f7f66ff7bf80ba6c0031a0cfba8020079bc2f9cf4536647 (checked before pre-test and launch). Runner run_wt.sh: copy of the p12 g2g4 wrapper (mounts /tmp/indi_pr_control). Strictly sequential. Resume: rerun loop.sh, rc-0 cells skipped. Chain: ../chain_s493.sh.
Deviations from p98: binary path/sha; raw build/p12_g5/ (drive_shaped.py copy patched to that root); container prefix p12g5_; stamp_runjson.py added (run.json with sha).
Status: g5/status.txt. Pre-test: indi_g52_s1 flown (TMO_CAP=300), rc 0, flight.ulg, run.json sha 733fdd59..., g52_check.py PASS, g51_g52_key2.py VERDICT G52 PASS. The cell stays in status.txt as a valid flight (not re-flown).
Scoring not run.
