# p16_refly: G2, STEP_RP, G4, G5 re-fly on the PR #4 fix head
Firmware pr/indi-control 4d47c8d3b3 (tests-only commit after the flown build at 2b6258fd9d), binary sha256 cdb0d9c4 (bin_sha.sh).
Criteria: GATES.md section S521. Set-up: copy of p12_refly/r3f with the sha, paths and container prefix changed, plus: STATUS/OUT overrides,
CELLS filter in r6_loop.sh, resume fix in r6_loop.sh (a skipped flight counts as valid), step_loop in the chain, progress mirror.
Launch from the repo root: `setsid nohup indi_flight/results/p16_refly/chain.sh > build/p16_refly_chain.out 2>&1 < /dev/null &`
Resume: same command (rc-0 cells are skipped). Raw: build/p16_refly/. Progress: chain_status.txt.
Order: 47 G2/G4 + 8 STEP_RP + 33 R1 + 39 R6 flights, INDI only, sequential.
Scoring: r3f/score_scripts still point at build/r3f_688d; copy and change the root as r3f/README.md "Scoring" describes.
