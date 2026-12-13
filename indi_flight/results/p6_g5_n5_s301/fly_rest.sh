#!/usr/bin/env bash
# remaining runs, sequential: run name, seed, MC_INDI_EN
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi; R=indi_flight/results/p6_g5_n5_s301
for spec in "en1_s2 2 1" "en1_s3 3 1" "en0_s1 1 0" "en0_s2 2 0" "en0_s3 3 0"; do
  set -- $spec
  indi_flight/bench/run_wt_control.sh -n n5_$1 -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 $R/drive.py 4 $1 $2 $3 > $R/run_$1.out 2>&1
done
