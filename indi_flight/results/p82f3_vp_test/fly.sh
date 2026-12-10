#!/bin/bash
# usage: fly.sh vstep1 | rest.   Set F+VP = 9/9/0.6/2.88 (XY_VP 2.4 -> 2.88 only).
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
B=/tmp/indi_pr_control/build/px4_sitl_indi
vs() { indi_flight/bench/run_wt_control.sh -n p82f3_vstep_s$1 -t 420 -e PX4_INDI_BUILD=$B -- python3 indi_flight/results/p82f3_vp_test/drive.py offb_vel_step vstep_s$1 $1 indi > build/p82f3_vp_test/vstep_s$1.out 2>&1; tail -1 build/p82f3_vp_test/vstep_s$1.out; }
if [ "$1" = vstep1 ]; then vs 1; exit; fi
vs 2
for ax in x y; do
  c=bp_${ax}_s2
  indi_flight/bench/run_wt_control.sh -n p82f3_$c -t 900 -e PX4_INDI_BUILD=$B -- python3 indi_flight/results/p82f3_vp_test/drive_bp.py 4 ../../../build/p82f3_vp_test/$c 2 $ax 20 1.0 F > build/p82f3_vp_test/$c.out 2>&1
  echo $c rc=$?
done
