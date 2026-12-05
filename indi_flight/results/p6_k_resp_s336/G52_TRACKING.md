# G5.2 velocity-step tracking vs rate gain K (seed 1, INDI mode nav 23)

Binary /tmp/indi_pr_control/build/px4_sitl_indi, bin/px4 sha256 be8d4a6bf287190c811efdbcb497dfcec3ee2083020f0376d09fae9ec06d9c04 (verified before flying).
Flights: `fly_g52.sh K 1` (TUNE "MC_INDI_K_R=K,MC_INDI_K_P=K", driver drive_shaped.py speed 4, task g52, indi, 700 s timeout, same as S334 chain.sh).
Raw: build/p6_k_resp_s336/work/s336_g52_K<k>_s1. Initial params from the logs (params_check.txt): K_R=K_P=K as intended, ACT_TC 0.033 in all three.
Scoring (repo root): key 1 `python3 indi_flight/bench/g52_check.py $W --steps $W/steps.json`; key 2 `python3 indi_flight/bench/g51_g52_key2.py g52 $W --steps $W/steps.json`.
Outputs: score_g52_s1_K<k>_k1.txt / _k2.txt.

| metric (limit) | S334 old (ACT_TC 0.05, K 10) k1 / k2 | K 8.5 k1 / k2 | K 10 k1 / k2 | K 7 k1 / k2 |
|---|---|---|---|---|
| z overshoot (<= 0.3 m) | 0.031 / 0.031 | 0.018 / 0.018 | 0.000 / 0.000 | 0.027 / 0.027 |
| z settle (<= 4 s) | 0.00 / 0.000 | 0.00 / 0.000 | 0.00 / 0.000 | 0.00 / 0.000 |
| x overshoot (<= 0.5 m) | 0.112 / 0.112 | 0.032 / 0.032 | 0.037 / 0.037 | 0.038 / 0.038 |
| x settle (<= 4 s) | 4.20 FAIL / 4.198 FAIL | 0.00 / 0.000 | 0.00 / 0.000 | 0.50 / 0.499 |
| LOC | none | none | none | none |
| verdict | FAIL / FAIL | PASS / PASS | PASS / PASS | PASS / PASS |

All three K pass seed 1 with large margin on settle (<= 0.5 s vs 4 s). Single seed only (seed 1, the one that failed in S334); seeds 2, 3 not flown.
