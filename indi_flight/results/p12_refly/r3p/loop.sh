#!/usr/bin/env bash
# Why: R3P spot cells on freeze binary sha 688d81b6; merges the driver lines of p12_refly/{g2g4,g5,r6}/loop.sh (same drivers, args, caps).
# Raw: build/r3p_688d/<cell>/ and <cell>.out. Status: r3p/status.txt (`cell rc ulg UTC`, one line per flight).
# Env: CELLS="a b" selects cells (required). No skip logic: every call flies.
set -uo pipefail
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
D=indi_flight/results
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
WRAP=indi_flight/results/p12_refly/r3p/run_wt.sh
STATUS=indi_flight/results/p12_refly/r3p/status.txt
OUT=build/r3p_688d
[ "$(sha256sum "$BIN/bin/px4" | cut -c1-8)" = 688d81b6 ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"
f() { # f NAME TMO DRIVER ARGS...
	local n=$1 t=$2 d=$3; shift 3
	if [ -z "${CELLS:-}" ] || [[ " $CELLS " != *" $n "* ]]; then return; fi
	local rel; rel=$(realpath -m --relative-to="$(dirname "$R/$d")" "$R/$OUT/$n")
	local a=("${@//@W@/$rel}"); a=("${a[@]//@WA@/$R/$OUT/$n}")
	timeout -k 20 $((t + 90)) "$WRAP" -n "r3p_$n" -t "$t" -e PX4_INDI_BUILD=$BIN -- python3 "$R/$d" "${a[@]}" > "$OUT/$n.out" 2>&1
	local rc=$?
	for c in $(docker ps --filter "name=r3p_$n" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	/usr/bin/python3 "$R/$D/p85_plan/stamp_runjson.py" "$R/$OUT/$n" "$BIN/bin/px4" "" "$rc"
	local u; u=$(ls "$OUT/$n/z.ulg" "$OUT/$n/flight.ulg" 2>/dev/null | head -1)
	[ -z "$u" ] && u=$(ls -S "$OUT"/$n/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	[ "$rc" = 0 ] && [ -z "$u" ] && rc=3
	echo "$n $rc ${u:+$R/}$u $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
	echo "$n rc=$rc"
}
f indi_g2rate_roll_400hz_s1 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 1 roll 10 0.003 400
f indi_g2accel_z_amp1.0_s1 200 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 1 z 10 1.0
f indi_g2step_yaw_s1 420 $D/p6_g2_step_yaw_s343/step_drive.py 4 ../r3p_688d/indi_g2step_yaw_s1 1 yaw
f indi_g4_hover_harsh_s1 420 $D/p6_g4_pretest_s319/drive.py hover harsh 1 @W@
f vstep_indi_s1 420 indi_flight/results/p84b_campaign/drive.py offb_vel_step ../r3p_688d/vstep_indi_s1 1 indi
for s in 1 2 3; do
	f n2_L_s$s 300 $D/p6_g5_n2_s297/drive.py 4 @W@ $s L
done
f n2_F_s1 300 $D/p6_g5_n2_s297/drive.py 4 @W@ 1 F
echo "loop end"
