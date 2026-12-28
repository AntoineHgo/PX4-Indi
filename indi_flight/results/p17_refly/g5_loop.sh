#!/usr/bin/env bash
# Why: G5 R1 position-mode re-fly on the 95a59131 freeze (binary sha256 733fdd59...): G5.2 3, G5.3M 3, G5.3H 3, G5.5 24 = 33 flights.
# Cell commands: results/p85_plan/RUNS.txt (G5.2, G5.3M, G5.3H, o2-o7), results/p84b_campaign/CAMPAIGN.txt (lem6 = o1, vstep).
# Raw: build/p17_refly/g5/<cell>/ and build/p17_refly/g5/<cell>.out. Resume: rerun this script; rc-0 cells in status.txt are skipped.
# Env: CELLS="a b" restricts the set (no DONE written then); TMO_CAP caps the per-flight docker timeout (pre-test).
set -uo pipefail
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
. indi_flight/results/p17_refly/bin_sha.sh
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
WRAP=indi_flight/results/p17_refly/g5_run_wt.sh
STATUS=${STATUS:-indi_flight/results/p17_refly/g5_status.txt}
OUT=${OUT:-build/p17_refly/g5}
TMO_CAP=${TMO_CAP:-100000}
[ "$(sha256sum "$BIN/bin/px4" | cut -c1-8)" = "$BIN_SHA" ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"
sed 's#build/p85/#build/p17_refly/g5/#' build/p85/drive_shaped.py > "$OUT/drive_shaped.py"

run_cell() { # $1 cell name, $2 flight timeout s, rest = driver command (relative to repo root)
	local n=$1 t=$2; shift 2
	if [ -n "${CELLS:-}" ] && [[ " $CELLS " != *" $n "* ]]; then return; fi
	if grep -qE "^$n 0 " "$STATUS"; then echo "skip $n"; return; fi
	[ "$t" -gt "$TMO_CAP" ] && t=$TMO_CAP
	timeout -k 20 $((t + 90)) "$WRAP" -n "p17_g5_$n" -t "$t" -e PX4_INDI_BUILD=$BIN -- "$@" > "$OUT/$n.out" 2>&1
	local rc=$?
	for c in $(docker ps --filter "name=p17_g5_$n" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	/usr/bin/python3 "$R/indi_flight/results/p85_plan/stamp_runjson.py" "$R/$OUT/$n" "$BIN/bin/px4" "" "$rc"
	local u="$OUT/$n/flight.ulg"
	[ "$rc" = 0 ] && [ ! -f "$u" ] && rc=3
	echo "$n $rc $R/$u $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
	echo "$n rc=$rc"
}

for s in 1 2 3; do
	run_cell indi_g52_s$s 700 python3 $OUT/drive_shaped.py 4 indi_g52_s$s $s g52 indi
	run_cell indi_g53m_s$s 700 python3 $OUT/drive_shaped.py 4 indi_g53m_s$s $s g53m indi
	run_cell indi_g53h_s$s 600 python3 indi_flight/results/p85_plan/drive_g53h.py 1 ../../../$OUT/indi_g53h_s$s $s indi
	run_cell lem6_indi_s$s 420 python3 indi_flight/results/p84b_campaign/drive.py o1_lemniscate ../p17_refly/g5/lem6_indi_s$s $s indi
	run_cell vstep_indi_s$s 420 python3 indi_flight/results/p84b_campaign/drive.py offb_vel_step ../p17_refly/g5/vstep_indi_s$s $s indi
	for sc in o2_circle_z o3_lemniscate_gust o4_lemniscate_payload o5_zsine_com_shift o6_zsine_mass o7_lemniscate_tau2; do
		run_cell indi_g55_${sc}_s$s 420 python3 indi_flight/results/p6_g5_5_s311/drive.py $sc ../../../$OUT/indi_g55_${sc}_s$s $s indi
	done
done

[ -z "${CELLS:-}" ] && echo DONE >> "$STATUS"
echo "loop end"
