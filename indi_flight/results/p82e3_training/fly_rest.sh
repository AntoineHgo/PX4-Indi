#!/bin/bash
# flies the remaining 5 training flights sequentially (lem_s1 already flown by the same command)
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
for spec in "offb_vel_step vstep_s1 1" "hover hover_s1 1" "o1_lemniscate lem_s2 2" "offb_vel_step vstep_s2 2" "hover hover_s2 2"; do
  set -- $spec
  indi_flight/bench/run_wt_control.sh -n p82e3_$2 -t 420 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p82e3_training/drive.py $1 $2 $3 indi > build/p82e3_training/$2.out 2>&1
  tail -1 build/p82e3_training/$2.out
done
