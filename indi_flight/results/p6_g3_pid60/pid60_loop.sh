#!/usr/bin/env bash
# Why: PID60 reference (S390): first 60 draws of the B150 sample set flown with the stock PID stack (g3p6_run.py --stack pid). Reference only (F-5).
# Usage: nohup bash indi_flight/results/p6_g3_pid60/pid60_loop.sh "0 1 2" > build/g3p6/pid60_loop.log 2>&1 &
set -uo pipefail
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
STATUS=indi_flight/results/p6_g3_pid60/status.txt
for i in ${1:-0}; do
	start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	timeout 900 indi_flight/bench/run_wt_control.sh -n "g3pid60_$i" -t 600 \
		-e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
		python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index "$i" --out-dir build/g3p6/pid60 --speed 1 --stack pid
	rc=$?
	for c in $(docker ps --filter "name=g3pid60_" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	# post-flight: prune scratch, score both G3 keys, compress the ULG (deletion: bench/g3p6_prune_ulg.sh after the verdict)
	indi_flight/bench/g3p6_post.sh build/g3p6/pid60 "$i"
	echo "$i $rc $start $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
done
echo DONE >> "$STATUS"
