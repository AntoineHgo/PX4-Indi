#!/usr/bin/env bash
# S320 P6.G4.PROFILES batch: 18 INDI flights = 3 noise profiles x {hover, cruise} x seeds 1-3.
# Same binary, driver and runner as the S319 pre-test (results/p6_g4_pretest_s319/README.md); only profile and seed change.
# One flight at a time, each under the runner's wall-clock timeout (-t 420). Every flight runs in Docker via bench/run_wt_control.sh.
# Outputs (flat, no folder per run): build/p6_g4_s320/<name>.ulg, <name>.run.json, <name>.driver.log, <name>.px4.log
# Status: results/p6_g4_s320/batch_status.txt, one line per finished flight.
# Resume: rerun the script; flights whose <name>.run.json has exit_status "ok" are skipped.
# LIMIT=N stops after N attempted flights (used for the foreground first flight).
set -u

REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
RUNNER=$REPO/indi_flight/bench/run_wt_control.sh
DRIVER=indi_flight/results/p6_g4_pretest_s319/drive.py
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
OUTDIR=$REPO/build/p6_g4_s320
WORK=$OUTDIR/_work
STATUS=$REPO/indi_flight/results/p6_g4_s320/batch_status.txt
TIMEOUT_S=420
LIMIT=${LIMIT:-1000}

mkdir -p "$OUTDIR" "$WORK" "$(dirname "$STATUS")"
cd "$REPO" || exit 1

stop_strays() {
	# Stop any leftover sim containers before a flight (the runner uses --rm, a crash can leave one behind).
	docker ps -aq --filter "name=px4-indi-" | xargs -r docker rm -f >/dev/null 2>&1
}

already_ok() {
	[ -f "$OUTDIR/$1.run.json" ] && grep -q '"exit_status": "ok"' "$OUTDIR/$1.run.json"
}

attempted=0
for seed in 1 2 3; do
	for prof in quiet typical harsh; do
		for kind in hover cruise; do
			name="${kind}_${prof}_s${seed}"
			if already_ok "$name"; then
				echo "$(date -Is) skip $name already ok"
				continue
			fi
			if [ "$attempted" -ge "$LIMIT" ]; then
				echo "LIMIT $LIMIT reached, stopping before $name" >&2
				exit 0
			fi
			attempted=$((attempted + 1))

			stop_strays
			t0=$(date +%s)
			# NAME is relative to the driver folder: ../../../ is the repo root, so the driver writes to $WORK/$name.
			"$RUNNER" -n "g4_${name}" -t "$TIMEOUT_S" -e PX4_INDI_BUILD="$BIN" -- \
				python3 "$DRIVER" "$kind" "$prof" "$seed" "../../../build/p6_g4_s320/_work/$name"
			rc=$?
			wall=$(( $(date +%s) - t0 ))
			stop_strays

			W=$WORK/$name
			[ -f "$W/flight.ulg" ] && mv "$W/flight.ulg" "$OUTDIR/$name.ulg"
			[ -f "$W/run.json" ] && mv "$W/run.json" "$OUTDIR/$name.run.json"
			[ -f "$W/driver.log" ] && mv "$W/driver.log" "$OUTDIR/$name.driver.log"
			[ -f "$W/px4.log" ] && mv "$W/px4.log" "$OUTDIR/$name.px4.log"
			rm -rf "$W"

			st=$(grep -o '"exit_status": "[a-z]*"' "$OUTDIR/$name.run.json" 2>/dev/null | cut -d'"' -f4)
			[ -n "$st" ] || st=nofile
			echo "$(date -Is) $name $st rc=$rc wall=${wall}s $OUTDIR/$name.ulg" >> "$STATUS"
		done
	done
done
echo "$(date -Is) batch done attempted=$attempted"
