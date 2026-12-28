# p17_refly: every gate row re-flown on the jerk feedforward fix
Firmware pr/indi-control ac424d5c20, binary sha256 47b8d27a (bin_sha.sh). Criteria: GATES.md S527; D-FREEZE-ac424d5c20.
Scripts: copies of ../p16_refly with paths and container prefix changed; G3 (../p16_refly/g3b loop) is the last loop of the chain.
Launch from the repo root: `setsid nohup indi_flight/results/p17_refly/chain.sh > build/p17_refly_chain.out 2>&1 < /dev/null &`
Resume: same command (rc-0 cells are skipped). Raw: build/p17_refly/. Progress: chain_status.txt. Do not build on the host while it flies.
G2.STEP_RP: ../p17_step/ (flown in S526 on this binary).
