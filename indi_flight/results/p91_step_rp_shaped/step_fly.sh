#!/usr/bin/env bash
# P9.1: one G2.STEP_RP flight on the frozen binary, shipped 4040 defaults (no TUNE), as p6_g2_step_rp_s343/step_fly.sh but with the P9.1 driver
# (step_drive.py next to this script) and an optional jerk.  usage: step_fly.sh AXIS(roll|pitch) SEED [JERK m/s^3]
# No JERK = raw step, run name step_<axis>_s<seed> exactly as before; JERK = shaped step, run name step_<axis>_j<JERK>_s<seed>.
# Output: build/p91_step_rp_shaped/<name>/{flight.ulg,steps.json,driver.log}; score with indi_flight/bench/g2_step_rp_accel.py (auto-detects shaped from steps.json).
AX=${1:-roll}; S=${2:-1}; J=${3:-}
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
RES=indi_flight/results/p91_step_rp_shaped
B=build/p91_step_rp_shaped
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
if [ -n "$J" ]; then name=step_${AX}_j${J}_s$S; JARGS="--jerk $J"; else name=step_${AX}_s$S; JARGS=""; fi
cd "$R" || exit 1
mkdir -p "$R/$B"
SHA=$(sha256sum $BIN/bin/px4 | cut -c1-64)
[ "${SHA:0:8}" = "7dd93a74" ] || { echo "SHA MISMATCH $SHA"; exit 3; }
[ -e "$R/$B/$name" ] && { echo "$name exists"; exit 4; }
tmo=420
echo "$(date +%T) fly $name sha=$SHA ${JARGS:+($JARGS)}"
# the driver writes to build/p6_g2_step_rp_s343/<NAME>; NAME ../p91_step_rp_shaped/<name> lands in $B
timeout -k 20 $((tmo + 90)) "$R/indi_flight/bench/run_wt_control.sh" -n "p91step_${AX}${J:+_j$J}_s$S" -t "$tmo" -e PX4_INDI_BUILD=$BIN -- \
	python3 "$RES/step_drive.py" $JARGS 4 "../p91_step_rp_shaped/$name" "$S" "$AX" > "$R/$B/run_$name.out" 2>&1
echo "rc=$?"; tail -2 "$R/$B/run_$name.out" | cut -c1-200
ls -l "$R/$B/$name/flight.ulg" 2>/dev/null
