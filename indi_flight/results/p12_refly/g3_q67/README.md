# G3 B150 INDI re-fly on freeze 84a82071 (D-OWNER-Q67)
What: 150 draws (0-149), master seed 20261207, samples build/g3p6/b150_samples, INDI only, --speed 1, 600 s timeout; copy of ../g3/loop.sh and run_wt.sh (changes: sha, OUT, q67b_ prefix, status path).
Command (repo root): setsid nohup indi_flight/results/p12_refly/g3_q67/loop.sh > build/q67_b150_loop.out 2>&1 < /dev/null &
Output dir: build/q67_b150 (console build/q67_b150_loop.out). Resume: rerun, rc-0 draws are skipped.
Status file: indi_flight/results/p12_refly/g3_q67/status.txt ("b150_<i> rc ulg UTC", DONE at end). Binary sha256 688d81b6dcb0e91a7c55ea56fb307fc564cdce4f242c9fc023d279ca405b8e74.
Pre-test: draw 3 flown with loop.sh "3": rc 0, nav_state 23 from 56.99 to 138.67 s, key1 True key2 True; draw 3 stays in status.txt.
