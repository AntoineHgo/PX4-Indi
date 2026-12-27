# G3 B150 INDI re-fly on freeze 4d47c8d3 (P16.6, D-OWNER-Q71)
What: 150 draws (0-149), master seed 20261207, samples build/g3p6/b150_samples, INDI only, speed 1, 600 s timeout. PID60 reference reused.
Copy of p12_refly/g3_q67 loop.sh and run_wt.sh; changed: binary sha (cdb0d9c4), output and status paths, container prefix p16g3_.
Command (repo root): `setsid nohup indi_flight/results/p16_refly/g3/loop.sh > build/p16_g3_loop.out 2>&1 < /dev/null &`
Resume: same command, rc-0 draws are skipped. Raw: build/p16_refly/g3/ (both keys scored per flight in checks/). Status: status.txt, DONE at end.
If /tmp was wiped, rebuild /tmp/p12_pydeps: a directory with a symlink to the pyulog package (the venv python3 has numpy and scipy).
Criteria: GATES.md section S521 (limits of "G3 verdict, re-fly on freeze 84a82071").
