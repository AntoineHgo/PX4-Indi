# G3 B150 INDI re-fly with visible telemetry faults (P16.6, D-P16-ESCTYPE)
Same as ../g3/ (150 draws, master seed 20261207, INDI only, speed 1, PID reference reused), on the binary with simulator fix 7e34cc404b.
Command (repo root), N2 rpm-loss cells of G5 first, then the batch:
`BIN_SHA8=<sha> setsid nohup indi_flight/results/p16_refly/g3b/start.sh > build/p16_g3b_loop.out 2>&1 < /dev/null &`
Resume: same command, rc-0 draws are skipped. Raw: build/p16_refly/g3b/. Pre-test and binary sha: PRETEST.md.
If /tmp was wiped, rebuild /tmp/p12_pydeps: a directory with a symlink to the pyulog package. Do not build on the host while it flies.
Criteria: GATES.md S521 and "G3 on freeze 4d47c8d3, first batch".
