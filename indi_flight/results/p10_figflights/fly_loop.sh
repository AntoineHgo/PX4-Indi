#!/usr/bin/env bash
# Why: figure-only flights (directive 2026-12-14) on the final freeze binary 3d97667b, INDI frozen defaults vs stock PID (MC_INDI_EN=0,
# PID_PARAMS=none = MPC limits pinned to INDI's, no tuned params file). Cells M1, M1b, M2, M3 of report/v3/FIG_PLAN_S478.md. Gate-neutral.
# Raw: build/p10_figflights/<cell>_<stack>_s<N>/ (+ .out). Status: results/p10_figflights/status.txt. Resume: rerun; existing ulg are skipped.
# Env: ONLY="lem6_pid_s1 wind6_indi_s1" restricts the set (pre-test); TMO caps the flight timeout.
set -uo pipefail
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
BIN=/tmp/indi_pr_control_f5/build/px4_sitl_indi
WRAP=indi_flight/results/p98_refly/run_wt_f5.sh
DRV=indi_flight/results/p84b_campaign/drive.py
STATUS=indi_flight/results/p10_figflights/status.txt
OUT=build/p10_figflights
SHA=$(sha256sum "$BIN/bin/px4" | cut -c1-8)
[ "$SHA" = 3d97667b ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"

fly() { # cell scenario stack seed [ENV=VAL ...]
	local cell=$1 sc=$2 st=$3 s=$4; shift 4
	local rn=${cell}_${st}_s$s
	if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $rn "* ]]; then return; fi
	local u="$R/$OUT/$rn/flight.ulg"
	[ -f "$u" ] && { echo "skip $rn"; return; }
	local ev=(-e PX4_INDI_BUILD=$BIN) kv
	for kv in "$@"; do ev+=(-e "$kv"); done
	[ "$st" = pid ] && ev+=(-e PID_PARAMS=none)
	timeout -k 20 510 "$WRAP" -n "p10ff_$rn" -t 420 "${ev[@]}" -- python3 $DRV $sc ../p10_figflights/$rn $s $st > "$OUT/$rn.out" 2>&1
	local rc=$?
	for c in $(docker ps --filter "name=p10ff_$rn" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	[ "$rc" = 0 ] && [ ! -f "$u" ] && rc=3
	echo "$cell $st $s $rc $u $SHA" >> "$STATUS"
	echo "$rn rc=$rc"
}

for s in 1 2 3 4 5; do
	[ $s -ge 4 ] && fly lem6 o1_lemniscate indi $s
	fly lem6 o1_lemniscate pid $s
	[ $s -le 3 ] && fly vstep offb_vel_step pid $s
	for st in indi pid; do
		fly wind6 o1_lemniscate $st $s WIND_STEADY=6 WIND_PEAK=7.5
		fly gust_hover18 gust_x $st $s WIND_STEADY=3 WIND_PEAK=18
	done
done
[ -z "${ONLY:-}" ] && echo DONE >> "$STATUS"
echo "loop end"
