#!/usr/bin/env bash
# S336: one G2.STEP_RP flight in the INDI mode at rate gain K.  usage: step_fly.sh K AXIS(roll|pitch) SEED
K=$1; AX=${2:-roll}; S=${3:-1}
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
RES=indi_flight/results/p6_k_resp_s336
B=build/p6_k_resp_s336
W=$R/$B/work
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
name=step_${AX}_K${K}_s$S
cd "$R" || exit 1
mkdir -p "$W" "$R/$B/stale"
[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
export TUNE="MC_INDI_K_R=$K,MC_INDI_K_P=$K"
tmo=420
echo "$(date +%T) fly $name TUNE=$TUNE sha=$(sha256sum $BIN/bin/px4 | cut -c1-16)"
timeout -k 20 $((tmo + 90)) "$R/indi_flight/bench/run_wt_control.sh" -n "s336step_${AX}_K${K}_s$S" -t "$tmo" -e PX4_INDI_BUILD=$BIN -e "TUNE=$TUNE" -- \
	python3 "$RES/step_drive.py" 4 "$name" "$S" "$AX" > "$R/$B/run_$name.out" 2>&1
echo "rc=$?"; tail -2 "$R/$B/run_$name.out" | cut -c1-200
ls -l "$W/$name/flight.ulg" 2>/dev/null
