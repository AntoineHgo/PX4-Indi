# p17_refly: every gate row re-flown on the jerk feedforward fix
Firmware pr/indi-control ac424d5c20, binary sha256 47b8d27a (bin_sha.sh). Criteria: GATES.md S527; D-FREEZE-ac424d5c20.
Scripts: copies of ../p16_refly with paths and container prefix changed; G3 (../p16_refly/g3b loop) is the last loop of the chain.
Launch from the repo root: `setsid nohup indi_flight/results/p17_refly/chain.sh > build/p17_refly_chain.out 2>&1 < /dev/null &`
Resume: same command (rc-0 cells are skipped). Raw: build/p17_refly/. Progress: chain_status.txt. Do not build on the host while it flies.
G2.STEP_RP: ../p17_step/ (flown in S526 on this binary).

## Scoring (scripts keyed, no second key needed; after the loop concerned has ended, or `nice` and few cores)
- G2/G4: score_scripts/run_r2r4.sh, `G4OUT=build/p17_refly/score/r3 score_scripts/run_g4.sh`; G5: score_g5_r3f.sh, score_r6_r3f.sh (its Docker line 11 points at
  an old path: run with G5B_INNER=1), score_g5b_n5row_r3f.py, score_stopdist_r3f.sh. Tables: score_scripts/gen.py and build/p16_refly/score/{mk_md,extract}.py (copy,
  change the root). Output names and layout: ../p16_refly/SCORES_*.md.
- G3: `indi_flight/bench/g3p6_final_score.sh --src build/p17_refly/g3 b150 build/p17_refly/g3_score indi_flight/results/p17_refly/g3/SCORE_SUMMARY_INDI.md`.
