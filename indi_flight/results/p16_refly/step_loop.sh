#!/usr/bin/env bash
# Why: G2.STEP_RP shaped R5 re-fly (8 cells) on the new INDI freeze (sha256 733fdd59...). Copy of /tmp/p98_r5/{fly_step,loop}.sh, path/sha changes only.
# Order as p98: roll j4 s1, roll j4 s2, roll j4 s3, pitch j4 s1-s3, roll j8 s1, pitch j8 s1. Raw: build/p12_step/<cell>/ and run_<cell>.out.
# Env: CELLS="a b" restricts the set (no DONE then); TMO_CAP caps the docker timeout. Resume: rc-0 cells are skipped.
set -uo pipefail
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
. indi_flight/results/p16_refly/bin_sha.sh
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
RES=indi_flight/results/p91_step_rp_shaped
WRAP=indi_flight/results/p16_refly/step_run_wt.sh
STATUS=${STATUS:-indi_flight/results/p16_refly/step_status.txt}
OUT=${OUT:-build/p16_refly/step}
TMO_CAP=${TMO_CAP:-100000}
[ "$(sha256sum "$BIN/bin/px4" | cut -c1-8)" = "$BIN_SHA" ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"
fly() { # fly AXIS JERK SEED
	local AX=$1 J=$2 S=$3 name=step_$1_j$2_s$3 t=420
	if [ -n "${CELLS:-}" ] && [[ " $CELLS " != *" $name "* ]]; then return; fi
	grep -qE "^$name 0 " "$STATUS" && { echo "skip $name"; return; }
	[ "$t" -gt "$TMO_CAP" ] && t=$TMO_CAP
	[ -e "$OUT/$name" ] && mv "$OUT/$name" "$OUT/$name.stale.$(date +%s)"
	timeout -k 20 $((t + 90)) "$WRAP" -n "p16_st_$name" -t "$t" -e PX4_INDI_BUILD=$BIN -- \
		python3 "$R/$RES/step_drive.py" --jerk "$J" 4 "../p16_refly/step/$name" "$S" "$AX" > "$OUT/run_$name.out" 2>&1
	local rc=$?
	for c in $(docker ps --filter "name=p16_st_$name" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	/usr/bin/python3 "$R/indi_flight/results/p85_plan/stamp_runjson.py" "$R/$OUT/$name" "$BIN/bin/px4" "" "$rc"
	local ulg; ulg=$(ls "$OUT/$name/flight.ulg" 2>/dev/null)
	[ "$rc" = 0 ] && [ -z "$ulg" ] && rc=3
	echo "$name $rc ${ulg:+$R/}$ulg $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
	echo "$name rc=$rc"
}
for spec in "roll 4 1" "roll 4 2" "roll 4 3" "pitch 4 1" "pitch 4 2" "pitch 4 3" "roll 8 1" "pitch 8 1"; do fly $spec; done
[ -z "${CELLS:-}" ] && echo DONE >> "$STATUS"
echo "loop end"
