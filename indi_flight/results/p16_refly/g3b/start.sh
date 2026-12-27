#!/usr/bin/env bash
# Why: one command for the flights on the binary with simulator fix 7e34cc404b: the 3 N2 rpm-loss cells (G5), then the G3 batch.
# Usage (repo root): BIN_SHA8=<first 8 of sha256> setsid nohup indi_flight/results/p16_refly/g3b/start.sh > build/p16_g3b_loop.out 2>&1 < /dev/null &
set -u
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
export BIN_SHA8
D=indi_flight/results/p16_refly
BIN_SHA=${BIN_SHA8:?set BIN_SHA8} OUT=build/p16_refly/r6b STATUS=$D/g3b/n2L_status.txt CELLS="n2_L_s1 n2_L_s2 n2_L_s3" bash $D/r6_loop.sh
exec $D/g3b/loop.sh
