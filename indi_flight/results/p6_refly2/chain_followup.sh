#!/usr/bin/env bash
# S380: follow-up of the S337 re-fly (chain.sh). Flies the G2 cells that chain.sh did not cover, on the same frozen binary
# (sha prefix 0986b4b7) and the same runner. Cell definitions copied from their source folders (not edited):
#   G2.ACCEL xy : p6_g2_accel_zs318/drive.py args "4 OUT SEED AXIS 10 AMP" (README of p6_g2_accel_xy_s341)
#   G2.STEP_RP  : p6_g2_step_rp_s343/step_drive.py args "4 NAME SEED AXIS" (step_fly.sh, tmo 420)
#   G2.STEP_YAW : p6_g2_step_yaw_s343/step_drive.py args "4 NAME SEED yaw" (step_fly.sh, tmo 420)
# The step drivers hard-code their output root (build/<src>/NAME); NAME "../../p6_refly2/work/<cell>" resolves to build/p6_refly2/work/<cell>.
# Output: build/p6_refly2/work/<cell>/ (driver folder, as chain.sh) and a flat symlink build/p6_refly2/<cell>.ulg (one file per cell).
# Serial, wall-clock timeout per flight, resumable: a cell is skipped if its flat .ulg exists or status_followup.txt has rc=0 ok=yes.
# usage: chain_followup.sh [REGEX]   only cells whose name matches REGEX (pre-test: '^g2accel_x_amp1\.0_s1$')
# Start detached (repo root):
#   setsid nohup indi_flight/results/p6_refly2/chain_followup.sh > build/p6_refly2/followup_console.log 2>&1 < /dev/null &
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
RES=indi_flight/results/p6_refly2
B=build/p6_refly2
W=$R/$B/work
ST=$R/$RES/status_followup.txt
FILTER=${1:-.}
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
SHA_PREFIX=0986b4b7
RUNNER=$R/indi_flight/bench/run_wt_control.sh
ACC_DRV=indi_flight/results/p6_g2_accel_z_s318/drive.py
STEP_RP_DRV=indi_flight/results/p6_g2_step_rp_s343/step_drive.py
STEP_YAW_DRV=indi_flight/results/p6_g2_step_yaw_s343/step_drive.py

# (1) binary check: refuse unless the sha256 prefix matches
got=$(sha256sum "$BIN/bin/px4" 2>/dev/null | cut -c1-8)
[ "$got" = "$SHA_PREFIX" ] || { echo "REFUSE: $BIN/bin/px4 sha256 prefix '$got' != $SHA_PREFIX"; exit 2; }
echo "binary ok: $got  HEAD $(git -C /tmp/indi_pr_control rev-parse --short=10 HEAD 2>/dev/null)"
mkdir -p "$W" "$R/$B/stale"; touch "$ST"
docker ps -q --filter name=px4-indi-s380_ | xargs -r docker stop >/dev/null 2>&1

# fly ROW NAME SEED TMO CMD...   (CMD = python3 driver args, run from the repo root inside the container)
fly() {
	local row=$1 name=$2 seed=$3 tmo=$4; shift 4
	[[ $name =~ $FILTER ]] || return 0
	local flat="$R/$B/$name.ulg"
	[ -s "$flat" ] && { echo "skip $name (output exists)"; return 0; }
	grep -q "^$row $name seed=.* rc=0 ok=yes " "$ST" && { echo "skip $name (status ok)"; return 0; }
	docker ps -q --filter name=px4-indi-s380_ | xargs -r docker stop >/dev/null 2>&1
	[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
	echo "$(date +%T) fly $name"
	local t0=$(date +%s)
	timeout -k 20 $((tmo + 90)) "$RUNNER" -n "s380_$name" -t "$tmo" -e PX4_INDI_BUILD=$BIN -- \
		"$@" > "$R/$B/run_$name.out" 2>&1
	local rc=$?
	local ulg="" c
	for c in "$W/$name/z.ulg" "$W/$name/flight.ulg"; do [ -s "$c" ] && { ulg=$c; break; }; done
	[ -z "$ulg" ] && ulg=$(ls -S "$W/$name"/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	local out=""
	[ -n "$ulg" ] && { ln -sfn "$ulg" "$flat"; out=$B/$name.ulg; }
	local ok=no; [ $rc -eq 0 ] && [ -n "$ulg" ] && ok=yes
	echo "$row $name seed=$seed rc=$rc ok=$ok ulg=$out wall=$(( $(date +%s) - t0 ))s" >> "$ST"
	echo "$(date +%T) $name rc=$rc ok=$ok"
}

# --- G2.ACCEL xy (drive.py OUT is relative to the driver folder) ---
ACC_OUT=../../../$B/work
for s in 1 2 3; do fly G2.ACCEL g2accel_x_amp1.0_s$s $s 600 python3 $ACC_DRV 4 $ACC_OUT/g2accel_x_amp1.0_s$s $s x 10 1.0; done
fly G2.ACCEL g2accel_x_amp2.0_s1 1 600 python3 $ACC_DRV 4 $ACC_OUT/g2accel_x_amp2.0_s1 1 x 10 2.0
for s in 1 2 3; do fly G2.ACCEL g2accel_y_amp1.0_s$s $s 600 python3 $ACC_DRV 4 $ACC_OUT/g2accel_y_amp1.0_s$s $s y 10 1.0; done

# --- G2.STEP_RP roll / pitch (step_drive.py OUT is /repo/build/p6_g2_step_*_s343/NAME) ---
STEP_OUT=../../$B/work
for ax in roll pitch; do for s in 1 2 3; do
	fly G2.STEP_RP g2step_${ax}_s$s $s 420 python3 $STEP_RP_DRV 4 $STEP_OUT/g2step_${ax}_s$s $s $ax; done; done

# --- G2.STEP_YAW 45 deg ---
for s in 1 2 3; do fly G2.STEP_YAW g2step_yaw_s$s $s 420 python3 $STEP_YAW_DRV 4 $STEP_OUT/g2step_yaw_s$s $s yaw; done

echo "$(date +%T) followup finished" | tee -a "$ST"
