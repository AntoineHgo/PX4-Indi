#!/usr/bin/env bash
# Why: P9.6.RS serial re-score of old B150 + PID60 logs under new (T1-T3) and --pre-q62 rules. Resume: see results/p96_g3_amend/RS_README.md.
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
export PYTHONPATH=/tmp/f1_pydeps:/tmp/p96_extra
F=${FORCE_FLAG---force}
ST=build/g3p6/rs_status.txt; R=indi_flight/results/p96_g3_amend
S=indi_flight/bench/g3p6_final_score.sh
step() { echo "$(date +%T) START $*" >>$ST; nice -n 19 $S $F "$@"; echo "$(date +%T) END rc=$? $*" >>$ST; }
step b150  build/g3p6/rs_new $R/RS_B150_NEW.md
step pid60 build/g3p6/rs_new $R/RS_PID60_NEW.md
step --pre-q62 b150  build/g3p6/rs_pre $R/RS_B150_PRE.md
step --pre-q62 pid60 build/g3p6/rs_pre $R/RS_PID60_PRE.md
echo "$(date +%T) ALL DONE" >>$ST
