#!/bin/bash
# Scores all 12 runs with both keys; raw dirs under build/p6_g5_shaped_ff_s309/work_<task>_<mode>_s<seed>. Output: scores.txt
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi; R=build/p6_g5_shaped_ff_s309; B=indi_flight/bench
for m in indi pid; do for s in 1 2 3; do
  W=$R/work_g52_${m}_s$s
  echo "##### g52 $m s$s key1"; python3 $B/g52_check.py $W --steps $W/steps.json
  echo "##### g52 $m s$s key2"; python3 $B/g51_g52_key2.py g52 $W --steps $W/steps.json
  W=$R/work_g53m_${m}_s$s; NS=23; [ $m = pid ] && NS=14
  echo "##### g53m $m s$s key1"; python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state $NS $W
  echo "##### g53m $m s$s key2"; python3 $B/g53_mission_key2.py --nav-state $NS $W
done; done
