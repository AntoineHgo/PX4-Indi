#!/usr/bin/env bash
# N1 stopping distance before (s337 frozen re-fly) / after (REFLY2), existing tool n1n4_stop_distance.py. Run inside run_wt_control.sh.
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi
R=indi_flight/results/p6_refly2
for t in p6_refly2 p6_refly_frozen_s337; do for s in 1 2 3; do n=n1n4_move$s
 W=build/$t/work/$n; U=$(ls -S $W/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
 python3 indi_flight/bench/n1n4_stop_distance.py $U > $R/$n.stopdist_$t.txt 2> $R/$n.stopdist_$t.err; echo "$t $n rc=$?"
done; done
