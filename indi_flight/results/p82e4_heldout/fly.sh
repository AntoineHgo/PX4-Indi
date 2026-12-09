#!/bin/bash
# usage: fly.sh CELL SCENARIO SEED [GAINS=B|base] [WIND=0|1]   (one flight; raw output build/p82e4_heldout/CELL)
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
indi_flight/bench/run_wt_control.sh -n p82e4_$1 -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -e GAINS=${4:-B} -e WIND=${5:-0} -- python3 indi_flight/results/p82e4_heldout/drive.py $2 $1 $3 indi > build/p82e4_heldout/$1.out 2>&1
tail -1 build/p82e4_heldout/$1.out
