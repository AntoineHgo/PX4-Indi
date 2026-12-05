#!/usr/bin/env bash
# S336: one G5.2 flight at rate gain K, seed S.  usage: fly_g52.sh K SEED   (repo root not required)
K=$1; S=$2
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
RES=indi_flight/results/p6_k_resp_s336
B=build/p6_k_resp_s336
W=$R/$B/work
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
name=s336_g52_K${K}_s$S
cd "$R" || exit 1
mkdir -p "$W" "$R/$B/stale"
[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
export TUNE="MC_INDI_K_R=$K,MC_INDI_K_P=$K"
tmo=700
echo "$(date +%T) fly $name TUNE=$TUNE"
timeout -k 20 $((tmo + 90)) "$R/indi_flight/bench/run_wt_control.sh" -n "s336g52_K${K}_s$S" -t "$tmo" -e PX4_INDI_BUILD=$BIN -e "TUNE=$TUNE" -- \
	python3 "$RES/drive_shaped.py" 4 "$name" "$S" g52 indi > "$R/$B/run_$name.out" 2>&1
echo "rc=$?"; tail -2 "$R/$B/run_$name.out" | cut -c1-200
ls -S "$W/$name"/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1
