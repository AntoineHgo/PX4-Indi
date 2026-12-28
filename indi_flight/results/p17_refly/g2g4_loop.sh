#!/usr/bin/env bash
# Why: G2 (ACCEL z/x/xy, RATE, STEP yaw) and G4 re-fly on the new INDI freeze (binary sha256 733fdd59...): R2 11 + R4 18 + R3 18 = 47 flights, INDI only.
# Cell commands: results/p85_plan/RUNS.txt lines 14-42 (R2, R4 rate), 43+ (yaw step), 53+ (G4). Order R2, R4, R3, strictly sequential.
# Raw: build/p17_refly/g2g4/<cell>/ and build/p17_refly/g2g4/<cell>.out. Resume: rerun this script; rc-0 cells in status.txt are skipped.
# Env: CELLS="a b" restricts the set (no DONE written then); TMO_CAP caps the per-flight docker timeout (pre-test).
set -uo pipefail
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
. indi_flight/results/p17_refly/bin_sha.sh
D=indi_flight/results
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
WRAP=indi_flight/results/p17_refly/g2g4_run_wt.sh
STATUS=${STATUS:-indi_flight/results/p17_refly/g2g4_status.txt}
OUT=${OUT:-build/p17_refly/g2g4}
TMO_CAP=${TMO_CAP:-100000}
[ "$(sha256sum "$BIN/bin/px4" | cut -c1-8)" = "$BIN_SHA" ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"

f() { # f NAME TMO DRIVER ARGS... ; placeholders @W@ (run dir relative to driver folder), @WA@ (absolute)
	local n=$1 t=$2 d=$3; shift 3
	if [ -n "${CELLS:-}" ] && [[ " $CELLS " != *" $n "* ]]; then return; fi
	if grep -qE "^$n 0 " "$STATUS"; then echo "skip $n"; return; fi
	[ "$t" -gt "$TMO_CAP" ] && t=$TMO_CAP
	local rel; rel=$(realpath -m --relative-to="$(dirname "$R/$d")" "$R/$OUT/$n")
	local a=("${@//@W@/$rel}"); a=("${a[@]//@WA@/$R/$OUT/$n}")
	timeout -k 20 $((t + 90)) "$WRAP" -n "p17_g2g4_$n" -t "$t" -e PX4_INDI_BUILD=$BIN -- python3 "$R/$d" "${a[@]}" > "$OUT/$n.out" 2>&1
	local rc=$?
	for c in $(docker ps --filter "name=p17_g2g4_$n" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	/usr/bin/python3 "$R/$D/p85_plan/stamp_runjson.py" "$R/$OUT/$n" "$BIN/bin/px4" "" "$rc"
	local u; u=$(ls "$OUT/$n/z.ulg" "$OUT/$n/flight.ulg" 2>/dev/null | head -1)
	[ -z "$u" ] && u=$(ls -S "$OUT"/$n/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	[ "$rc" = 0 ] && [ -z "$u" ] && rc=3
	echo "$n $rc ${u:+$R/}$u $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
	echo "$n rc=$rc"
}

# ---- R2: G2.ACCEL z + x amp 2.0 (5) and xy amp 1.0 (6) ----
f indi_g2accel_z_amp1.0_s1 200 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 1 z 10 1.0
f indi_g2accel_z_amp1.0_s2 200 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 2 z 10 1.0
f indi_g2accel_z_amp1.0_s3 200 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 3 z 10 1.0
f indi_g2accel_z_amp2.0_s1 200 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 1 z 10 2.0
f indi_g2accel_x_amp2.0_s1 900 $D/p82f2_confirm/drive_bp.py 4 @W@ 1 x 20 2.0 F
for ax in x y; do for s in 1 2 3; do
	f indi_g2accel_${ax}_amp1.0_s$s 900 $D/p82f2_confirm/drive_bp.py 4 @W@ $s $ax 20 1.0 F
done; done
# ---- R4: G2.RATE (15) + G2.STEP yaw (3) ----
for ax in roll pitch yaw; do
	amp=0.003; [ $ax = yaw ] && amp=0.006
	f indi_g2rate_${ax}_800hz_s1 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 1 $ax 10 $amp 800
	f indi_g2rate_${ax}_800hz_s2 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 2 $ax 10 $amp 800
	f indi_g2rate_${ax}_400hz_s1 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 1 $ax 10 $amp 400
	f indi_g2rate_${ax}_400hz_s2 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 2 $ax 10 $amp 400
	f indi_g2rate_${ax}_267hz_s1 150 $D/p6_g2_rate_s329/drive.py 4 @WA@ 1 $ax 10 $amp 267
done
# step driver hard-codes build/p6_g2_step_yaw_s343/ as root: NAME ../p17_refly/g2g4/<cell> lands in build/p17_refly/g2g4/
for s in 1 2 3; do
	f indi_g2step_yaw_s$s 420 $D/p6_g2_step_yaw_s343/step_drive.py 4 ../p17_refly/g2g4/indi_g2step_yaw_s$s $s yaw
done
# ---- R3: G4, 3 profiles x hover/cruise x 3 seeds (18) ----
for s in 1 2 3; do for p in quiet typical harsh; do for m in hover cruise; do
	f indi_g4_${m}_${p}_s$s 420 $D/p6_g4_pretest_s319/drive.py $m $p $s @W@
done; done; done

[ -z "${CELLS:-}" ] && echo DONE >> "$STATUS"
echo "loop end"
