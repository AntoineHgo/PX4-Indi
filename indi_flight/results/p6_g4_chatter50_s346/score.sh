#!/usr/bin/env bash
# S346: key-1 chatter score (g4_chatter_skip_key1.py, same call as score_g2_g4_s340.sh) on the 3 probe flights. Window = first nav_state 23 (INDI) / 14 (PID offboard) edge .. next leave edge.
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi; cd $R
if [ -z "${S346_INNER:-}" ]; then exec indi_flight/bench/run_wt_control.sh -n s346_score -t 900 -e S346_INNER=1 -- "cd $R && bash indi_flight/results/p6_g4_chatter50_s346/score.sh"; fi
D=indi_flight/results/p6_g4_chatter50_s346; B=indi_flight/bench; S=build/p6_g4_chatter50_s346/score; mkdir -p $S
for n in indi_sp50 pid_sp50 pid_sp33; do
  nav=23; [ ${n%%_*} = pid ] && nav=14
  python3 - $D/$n/flight.ulg $D/$n.chatter_window.txt $nav <<'PY'
import sys, numpy as np
from pyulog import ULog
u = ULog(sys.argv[1], ["vehicle_status"]); d = u.get_dataset("vehicle_status").data
t = (d["timestamp"].astype(np.int64) - u.start_timestamp) * 1e-6; nav = d["nav_state"]; k = int(sys.argv[3])
i = np.flatnonzero(nav == k)[0]; j = np.flatnonzero((np.arange(len(nav)) > i) & (nav != k))
open(sys.argv[2], "w").write("%.3f,%.3f\n" % (t[i], t[j[0]] if j.size else t[-1]))
PY
  CW=$(cat $D/$n.chatter_window.txt); CR=$S/chatter_$n; mkdir -p $CR
  ln -sfn $R/$D/$n/flight.ulg $CR/flight.ulg; ln -sfn $R/$D/$n/run.json $CR/run.json
  python3 $B/g4_chatter_skip_key1.py --indi-window $CW --entry-skip-s 3.0 $D/$n.chatter_key1.md $CR > $D/$n.chatter_key1.stdout 2> $D/$n.chatter_key1.err; echo "rc=$? $n"
done
