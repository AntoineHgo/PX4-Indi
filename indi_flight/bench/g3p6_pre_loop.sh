#!/usr/bin/env bash
# Why: run the 18 remaining G3 pre-test draws (skip 8 = x_saturation, outside the box; 19 already flown) one at a time.
# Usage: nohup bash indi_flight/bench/g3p6_pre_loop.sh > build/g3p6/pre_loop.log 2>&1 &
set -uo pipefail
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$REPO" || exit 1
SAMPLES=build/g3p6/pre_samples
OUT=build/g3p6/pre
STATUS=indi_flight/results/p6_g3_pre/status.txt
mkdir -p "$OUT" "$(dirname "$STATUS")"
: > "$STATUS"
for i in 0 1 2 3 4 5 6 7 9 10 11 12 13 14 15 16 17 18; do
	start=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	timeout 900 indi_flight/bench/run_wt_control.sh -n "g3p6_$i" -t 600 \
		-e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- \
		python3 indi_flight/bench/g3p6_run.py --samples "$SAMPLES" --index "$i" --out-dir "$OUT" --speed 1
	rc=$?
	end=$(date -u +%Y-%m-%dT%H:%M:%SZ)
	# Stop any leftover container from this run (docker run --rm normally removes it).
	for c in $(docker ps --filter "name=g3p6_" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	echo "$i $rc $start $end" >> "$STATUS"
done
echo DONE >> "$STATUS"
