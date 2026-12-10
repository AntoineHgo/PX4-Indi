#!/bin/bash
# usage: fly.sh CELL SCENARIO SEED indi|pid [WIND=0|1]   raw output build/p84a_pretest/CELL
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
PP=""; [ "$4" = pid ] && PP="-e PID_PARAMS=indi_flight/bench/params/quad5in_pid_tuned.params"
indi_flight/bench/run_wt_control.sh -n p84a_$1 -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e WIND=${5:-0} $PP -- python3 indi_flight/results/p84a_pretest/drive.py $2 $1 $3 $4 > build/p84a_pretest/$1.out 2>&1
tail -1 build/p84a_pretest/$1.out
