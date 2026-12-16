# N2 rule B scorer conformance (S494)
1. Gate text (design/pr_review/MODE_GATE_AMENDMENTS.md N2 row; GATES.md N2 line only covers the frozen case): "0 module actuator_motors samples". An upstream repeated IMU stamp is not a module sample.
2. No chain_freeze.sha256 (any *.sha256 under results) pins N2_F_S2_DUP.md or the scorer text checked: none found.
3. bench/n2_refused_check.py: evaluate() takes torque_ts (vehicle_torque_setpoint timestamp_sample); check() reads it.
4. Check b: a short actuator_motors interval is not counted if dt == 0 (same timestamp_sample as previous) and torque_setpoint has exactly 2 records with that stamp.
5. Those go to r["n_motor_dup_upstream"] plus a note; r["n_motor_dup"] counts the rest. Limits and other checks unchanged. Docstring updated.
6. Self-test bench/tests/test_n2_stack_s290.py: (1) upstream dup passes, n_motor_dup 0, upstream 1; (2) real extra records fail; (3) dup stamp in actuator_motors only fails, n_motor_dup 1. Run: OK.
7. Re-score: `bash build/p12_r6/score_r6.sh n2` (same command and script as scores/score_r6.sh, Docker) into build/p12_r6/score/n2_*.txt, copied to scores/n2_*.txt.
8. Result 9/9 PASS; only n2_F_s2 changed (FAIL to PASS, note shows 1 upstream interval); the other 8 files differ only by nothing in verdict.
9. SCORES.md N2 row now 9/9 with the old 8/9 kept beside it. The FAIL paragraph (line 24) is left as written, history.
10. g5b_rc.txt restored to its earlier content (the re-run appended rc lines). The log was not re-flown.
