#!/usr/bin/env bash
# P8.5.c G4 scoring, run inside docker from repo root:
#   indi_project/docker/run.sh -n p85g4 -t 3000 -- bash indi_flight/results/p85_g4/score.sh
set -u
O=${G4OUT:-build/p85/g4score}; mkdir -p $O
for prof in quiet typical harsh; do for s in 1 2 3; do for sc in hover cruise; do
  N=indi_g4_${sc}_${prof}_s$s; D=build/p17_refly/g2g4/$N
  [ -s $O/chat2_$N.out ] && grep -q gc_landed $O/chat2_$N.out && continue  # resume
  python3 indi_flight/results/p6_g4_pretest_s319/checks.py $D > $O/checks_$N.json 2> $O/checks_$N.err
  read TE TX < <(python3 -c "import json;r=json.load(open('$O/checks_$N.json'));print(r['t_entry'],r['t_exit'])")
  T0=$(python3 -c "print($TE+3.3)")
  if [ $sc = hover ]; then T1=$(python3 -c "print($T0+60)"); else T1=$(python3 -c "print($T0+32.6)"); fi
  grep -q "^$N " $O/windows.txt 2>/dev/null || echo "$N $TE $TX $T0 $T1" >> $O/windows.txt
  python3 indi_flight/bench/g4_metrics.py $D/flight.ulg --t0 $T0 --t1 $T1 --json $O/g4m_$N.json > $O/g4m_$N.out 2>&1
  python3 indi_flight/bench/g4_metrics_key2.py $D/flight.ulg --t0 $T0 --t1 $T1 --json $O/g4m2_$N.json > $O/g4m2_$N.out 2>&1
  python3 indi_flight/bench/g4_chatter_skip_key1.py --indi-window $TE,$TX --entry-skip-s 3.0 $O/chat1_$N.md $D > $O/chat1_$N.out 2>&1
  python3 indi_flight/bench/g4_chatter_skip_key2.py --indi-window $TE,$TX --entry-skip-s 3.0 $D > $O/chat2_$N.out 2>&1
done; done; done
echo done
