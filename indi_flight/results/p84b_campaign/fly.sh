#!/bin/bash
# usage: fly.sh CELL SCENARIO SEED indi|pid [ENV=VAL ...]   e.g. fly.sh wind6_lem o1_lemniscate 1 indi WIND_STEADY=6 WIND_PEAK=7.5
# CELL = cell name; run name CELL_STACK_sSEED; raw build/p84b/<run name>/; metrics results/p84b_campaign/m_<run name>.json
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
CELL=$1; SC=$2; SEED=$3; ST=$4; shift 4
RN=${CELL}_${ST}_s${SEED}; mkdir -p build/p84b
PP=""; [ "$ST" = pid ] && PP="-e PID_PARAMS=indi_flight/bench/params/quad5in_pid_tuned.params"
EV=""; for kv in "$@"; do EV="$EV -e $kv"; done
indi_flight/bench/run_wt_control.sh -n p84b_$RN -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi $EV $PP -- python3 indi_flight/results/p84b_campaign/drive.py $SC $RN $SEED $ST > build/p84b/$RN.out 2>&1
tail -1 build/p84b/$RN.out
[ -f build/p84b/$RN/run.json ] && grep -q '"exit_status": "ok"' build/p84b/$RN/run.json && /usr/bin/python3 indi_flight/results/p84b_campaign/track_metrics.py build/p84b/$RN/flight.ulg build/p84b/$RN/run.json indi_flight/results/p84b_campaign/m_$RN.json | cut -c1-600
