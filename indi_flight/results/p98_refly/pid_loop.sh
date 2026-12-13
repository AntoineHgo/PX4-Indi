#!/usr/bin/env bash
# Why: P9.8.P PID reference, same draws and same frozen binary as b150_loop.sh, stock PID stack (--stack pid). Usage: nohup bash indi_flight/results/p98_refly/pid_loop.sh "0 1 2" > build/g3p6/p98_pid_loop.log 2>&1 &  (waits for the INDI loop's DONE)
set -uo pipefail
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
STATUS=indi_flight/results/p98_refly/status_pid.txt
INDI_STATUS=indi_flight/results/p98_refly/status.txt
# wait for the INDI re-fly to end (last status line DONE, no p98b_ container)
while [ "$(tail -n 1 "$INDI_STATUS" 2>/dev/null)" != "DONE" ] || [ -n "$(docker ps --filter 'name=p98b_' --format '{{.Names}}')" ]; do
	sleep 60
done
for i in ${1:-0 1 2}; do
	start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	timeout 900 indi_flight/results/p98_refly/run_wt_f5.sh -n "p98p_$i" -t 600 \
		-e PX4_INDI_BUILD=/tmp/indi_pr_control_f5/build/px4_sitl_indi -- \
		python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index "$i" --out-dir build/g3p6/p98_pid --speed 1 --stack pid
	rc=$?
	for c in $(docker ps --filter "name=p98p_" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	indi_flight/bench/g3p6_post.sh build/g3p6/p98_pid "$i"
	echo "$i $rc $start $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
done
echo DONE >> "$STATUS"
