#!/bin/bash
# vel step s2, hover s1 (drive.py), then xy break points Tp 20 seeds 1-3 (drive_bp.py, gain set F = 9/9/0.6/2.4)
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
B=/tmp/indi_pr_control/build/px4_sitl_indi
for spec in "offb_vel_step vstep_s2 2" "hover hover_s1 1"; do
  set -- $spec
  indi_flight/bench/run_wt_control.sh -n p82f2_$2 -t 420 -e PX4_INDI_BUILD=$B -- python3 indi_flight/results/p82f2_confirm/drive.py $1 $2 $3 indi > build/p82f2_confirm/$2.out 2>&1
  tail -1 build/p82f2_confirm/$2.out
done
for s in 1 2 3; do for ax in x y; do
  c=bp_${ax}_s${s}
  indi_flight/bench/run_wt_control.sh -n p82f2_$c -t 900 -e PX4_INDI_BUILD=$B -- python3 indi_flight/results/p82f2_confirm/drive_bp.py 4 ../../../build/p82f2_confirm/$c $s $ax 20 1.0 F > build/p82f2_confirm/$c.out 2>&1
  echo $c rc=$?
done; done
