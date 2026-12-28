#!/usr/bin/env bash
# Why: G5B R6 re-fly (G5.7, G5.8, G5.9K, N1-N5; 39 flights) on the 95a59131 freeze (binary sha256 733fdd59...).
# Copy of /tmp/p98_r6/chain_r6.sh (outside repo), path/sha changes only; the pre|rest modes are merged: after g57_s1 the G7 defaults gate runs
# (default --repo-root /tmp/indi_pr_control, the new tree) and the set stops (exit 4, no DONE) if it fails.
# Raw: build/p17_refly/r6/work/<cell>/ , build/p17_refly/r6/run_<cell>.out. Status: results/p17_refly/r6_status.txt. Resume: rerun; rc-0 cells skipped.
set -u
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
. indi_flight/results/p17_refly/bin_sha.sh
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
WRAP=indi_flight/results/p17_refly/r6_run_wt.sh
D=indi_flight/results
B=${OUT:-build/p17_refly/r6}
W=$R/$B/work
ST=$R/${STATUS:-indi_flight/results/p17_refly/r6_status.txt}
MODE=run
H=$(sha256sum "$BIN/bin/px4" | cut -d' ' -f1)
[[ $H == "$BIN_SHA"* ]] || { echo "REFUSE sha $H"; exit 2; }
[ -n "${CELLS:-}" ] || true
mkdir -p "$W" "$R/$B/stale"; touch "$ST"
grep -vE '^MC_INDI_(K_R|K_P|K_Y|ACT_TC|POS_TB|ERPM_DLY|POS_DLY) ' "$R/$D/p6_g5_7_s327/params.params" > "$R/$B/g57_params.params"
FIRST=""
fly() { # fly ROW NAME SEED TMO EST DRV ARGS...
	local row=$1 name=$2 seed=$3 tmo=$4 est=$5 drv=$6; shift 6
	[ -n "${CELLS:-}" ] && [[ " $CELLS " != *" $name "* ]] && return 0
	grep -qE "^$row $name rc=0 valid=yes" "$ST" && { echo "skip $name"; LAST_VALID=yes; LAST_ULG=$(readlink -f "$R/$B/$name.ulg"); return 0; }
	local rel; rel=$(realpath -m --relative-to="$(dirname "$R/$drv")" "$W/$name")
	local args=("${@//@W@/$rel}"); args=("${args[@]//@WA@/$W/$name}")
	for c in $(docker ps -q --filter name=px4-indi-p17_r6_); do docker stop "$c" >/dev/null 2>&1; done
	[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
	echo "$(date -u +%T) fly $name"
	timeout -k 20 $((tmo + 90)) "$WRAP" -n "p17_r6_$name" -t "$tmo" -e PX4_INDI_BUILD=$BIN -- \
		python3 "$R/$drv" "${args[@]}" > "$R/$B/run_$name.out" 2>&1
	local rc=$?
	[ -d "$W/$name" ] && /usr/bin/python3 "$R/$D/p85_plan/stamp_runjson.py" "$W/$name" "$BIN/bin/px4" "" "$rc"
	local ulg="" c
	for c in "$W/$name/z.ulg" "$W/$name/flight.ulg"; do [ -s "$c" ] && { ulg=$c; break; }; done
	[ -z "$ulg" ] && ulg=$(ls -S "$W/$name"/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	local flat=""; [ -n "$ulg" ] && { flat=$B/$name.ulg; ln -sfn "$ulg" "$R/$flat"; }
	local valid=no; [ $rc -eq 0 ] && [ -n "$ulg" ] && valid=yes
	echo "$row $name rc=$rc valid=$valid ulg=$flat $(date -u +%FT%TZ)" >> "$ST"
	echo "$(date -u +%T) $name rc=$rc valid=$valid"
	LAST_ULG=$ulg; LAST_VALID=$valid
}
LAST_ULG=""; LAST_VALID=no
# ---- G5.7 mode switch (pre-test = seed 1) ----
for s in 1 2 3; do
	fly G5.7 g57_s$s $s 900 240 indi_flight/bench/run_scenario.py --scenario mode_switch10_indi --stick-mode posctl --controller pid_default \
		--model quad5in --seed $s --speed 4 --sim v2 --params $B/g57_params.params --gps-dly 110 --gnss-delay 110 --out @WA@
	{
		if [ "$s" = 1 ] && [ -z "${CELLS:-}" ]; then
			[ "$LAST_VALID" = yes ] || { echo "PRETEST FAILED flight"; exit 3; }
			if ! grep -q "^G7-GATE rc=0" "$ST"; then
				"$WRAP" -n p17_r6_g7 -t 600 -- "cd $R && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg $LAST_ULG --allow MC_INDI_EN --flown-only" > "$R/$B/g7_first.txt" 2>&1
				rc=$?; echo "G7-GATE rc=$rc $LAST_ULG" >> "$ST"
				[ $rc = 0 ] || { echo "STOP: G7 gate rc=$rc"; exit 4; }
			fi
		fi
	}
done
[ -n "${CELLS:-}" ] || grep -q "^G7-GATE rc=0" "$ST" || { echo "STOP: gate not passed"; exit 4; }
for s in 1 2 3; do
	fly G5.8 rc$s $s 600 120 $D/p6_g5_8_s303/drive.py 4 @W@ $s rc; done
for s in 1 2 3; do
	fly G5.8 linkq$s $s 600 120 $D/p6_g5_8_s303/drive.py 4 @W@ $s link; done
for s in 1 2 3; do
	fly G5.9 g59k_s$s $s 600 120 $D/p6_g5_9_s301/drive.py 4 @W@ $s; done
for s in 1 2 3; do
	fly N1N4 n1n4_hover_seed$s $s 700 120 $D/p6_g5_n1n4_hover_s295/drive.py 4 @W@ $s; done
for c in move fs; do for s in 1 2 3; do
	fly N1N4 n1n4_${c}$s $s 700 120 $D/p6_g5_n1n4_move_fs_s295/drive.py 4 @W@ $s $c; done; done
for c in F L G; do for s in 1 2 3; do
	fly N2 n2_${c}_s$s $s 300 60 $D/p6_g5_n2_s297/drive.py 4 @W@ $s $c; done; done
for c in A B; do for s in 1 2 3; do
	fly N3 n3_${c}_s$s $s 700 120 $D/p6_g5_n3_s297/drive.py 4 @W@ $s $c; done; done
for s in 1 2 3; do
	fly N5 n5_en1_s$s $s 600 120 $D/p6_g5_n5_s301/drive.py 4 @W@ $s 1; done
[ -n "${CELLS:-}" ] || echo "$(date -u +%T) DONE all 39 flights" >> "$ST"
