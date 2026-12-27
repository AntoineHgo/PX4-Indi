# G3 B150 INDI re-fly on freeze 4d47c8d3 (P16.6, D-OWNER-Q71)
What: 150 draws (0-149), master seed 20261207, samples build/g3p6/b150_samples, INDI only, speed 1, 600 s timeout. PID60 reference reused.
Copy of p12_refly/g3_q67 loop.sh and run_wt.sh; changed: binary sha (cdb0d9c4), output and status paths, container prefix p16g3_.
Command (repo root): `setsid nohup indi_flight/results/p16_refly/g3/loop.sh > build/p16_g3_loop.out 2>&1 < /dev/null &`
Resume: same command, rc-0 draws are skipped. Raw: build/p16_refly/g3/ (both keys scored per flight in checks/). Status: status.txt, DONE at end.
If /tmp was wiped, rebuild /tmp/p12_pydeps: a directory with a symlink to the pyulog package (the venv python3 has numpy and scipy).
Criteria: GATES.md section S521 (limits of "G3 verdict, re-fly on freeze 84a82071").

Pre-test (draw 3, 2026-12-27): status `b150_3 0 build/p16_refly/g3/run_003_lhs.ulg.zst`; rc 0; nav_state 23 in 165 vehicle_status samples (counts 2:44, 4:54, 17:14, 18:16, 23:165).
Key1 and key2 JSONs are valid; every pass/fail item matches build/q67_b150/checks/run_003_* (v4). Value-only differences: key1 fault-step starts 1 s later and t_land 129.885 vs 130.948; key2 max_dt_s 0.336 vs 0.00125 (no verdict flip).
Draw 3 is flown again by the batch: the pre-test log has logger dropouts (gap 0.336 s, 5 dropouts at one time of up to 325 ms) and was flown
while unit tests were compiling on the host; v4 has no gap over 4 ms in 119 scored runs, and draw 0 (no build running) has 2.5 ms. The
pre-test output is kept in build/p16_refly/g3_pretest/ and is not counted. Do not build on the host while this batch flies.
