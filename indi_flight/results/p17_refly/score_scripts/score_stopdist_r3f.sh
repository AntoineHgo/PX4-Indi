#!/usr/bin/env bash
# N1 stop distance on r3f N1 move logs (same tool as S494 n1_stop_distance.txt; only the raw root changed).
set -u
export PYTHONPATH=/tmp/f1_pydeps
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
R=$REPO/build/p17_refly/score/r6
cd "$REPO" || exit 1
for s in 1 2 3; do n=n1n4_move$s; U=$(ls -S build/p17_refly/r6/work/$n/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	/usr/bin/python3 indi_flight/bench/n1n4_stop_distance.py "$U" > $R/n1_stop_distance_$n.txt 2> $R/n1_stop_distance_$n.err; echo "rc=$? $n" >> $R/n1_stop_distance_rc.txt
done
