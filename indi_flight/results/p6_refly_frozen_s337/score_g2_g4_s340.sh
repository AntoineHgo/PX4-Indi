#!/usr/bin/env bash
# S340: score G2.RATE (15 cells, key 1 + key 2 + hole list), G2.ACCEL z (4 cells, key 1), G4.PROFILES (18 cells, key 1 + key 2,
# chatter key 1 + key 2) on the frozen re-fly (build/p6_refly_frozen_s337/work). One command, from anywhere:
#   indi_flight/results/p6_refly_frozen_s337/score_g2_g4_s340.sh
# Re-executes itself inside the px4-indi-sim Docker image (pyulog/scipy live there). Existing scorers only, no edits to bench/.
# Per-cell outputs: flat files in this folder named after the cell. Then s340_report.py writes SCORES_G2_G4.md.
set -u
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
R=indi_flight/results/p6_refly_frozen_s337
if [ -z "${S340_INNER:-}" ]; then
	cd "$REPO" || exit 1
	exec indi_flight/bench/run_wt_control.sh -n s340_score -t 3300 -e S340_INNER=1 -- "cd $REPO && bash $R/score_g2_g4_s340.sh"
fi
cd "$REPO" || exit 1
B=indi_flight/bench
W=build/p6_refly_frozen_s337/work
S=build/p6_refly_frozen_s337/score_s340     # staging (gitignored): key 2 CLI infers axis/rate from the dir name <axis>_<rate>_s<seed>
mkdir -p "$S"
: > "$R/s340_rc.txt"

# ---- G2.RATE
for axis in roll pitch yaw; do
	amp=0.003; [ $axis = yaw ] && amp=0.006
	for cell in 800_1 800_2 400_1 400_2 267_1; do
		rate=${cell%_*}; seed=${cell#*_}
		n=g2rate_${axis}_${rate}hz_amp${amp}_s${seed}
		O=$W/$n
		ln -sfn "$REPO/$O" "$S/${axis}_${rate}_s${seed}"
		python3 $B/g2_rate_cell.py $O --axis $axis --rate-hz $rate --out-json $R/$n.key1.json > $R/$n.key1.txt 2> $R/$n.key1.txt.err; echo "rc=$? $n.key1" >> $R/s340_rc.txt
		python3 $B/g2_rate_key2_cli.py $S/${axis}_${rate}_s${seed} --out-json $R/$n.key2.json > $R/$n.key2.txt 2> $R/$n.key2.txt.err; echo "rc=$? $n.key2" >> $R/s340_rc.txt
		python3 $B/hole_report.py --out $R/$n.hole.json $O/z.ulg > $R/$n.hole.txt 2> $R/$n.hole.txt.err; echo "rc=$? $n.hole (1=FAIL whole-log rule, 2=no data)" >> $R/s340_rc.txt
		w=$(python3 -c "import json;print(*json.load(open('$R/$n.key1.json'))['window_s'])" 2>/dev/null)
		if [ -n "$w" ]; then python3 $R/s340_holes.py $O/z.ulg $w $R/$n.holes_in_window.json > $R/$n.holes_in_window.txt 2>&1; else echo "no window_s in key1 json" > $R/$n.holes_in_window.txt; fi
	done
done

# ---- G2.ACCEL z (key 1; no key-2 script exists for the accel cell)
for c in amp1.0_s1 amp1.0_s2 amp1.0_s3 amp2.0_s1; do
	n=g2accel_z_$c; O=$W/$n
	python3 $B/g2_accel_cell.py $O/z.ulg --axis z --Tp 10 --dist-csv $O/disturbance.csv --mass 0.61 --out-json $R/$n.key1.json --out-md $R/$n.key1.md > $R/$n.key1.txt 2> $R/$n.key1.txt.err; echo "rc=$? $n.key1" >> $R/s340_rc.txt
done

# ---- G4.PROFILES
for seed in 1 2 3; do for prof in quiet typical harsh; do for kind in hover cruise; do
	n=g4_${kind}_${prof}_s${seed}; O=$W/$n
	python3 indi_flight/results/p6_g4_pretest_s319/checks.py $O > $R/$n.checks.json 2> $R/$n.checks.json.err; echo "rc=$? $n.checks" >> $R/s340_rc.txt
	read -r T0 T1 < <(python3 - "$R/$n.checks.json" $kind <<'PY'
import json, sys
te = json.load(open(sys.argv[1]))["t_entry"]; t0 = te + 3.3
print(round(t0, 4), round(t0 + (60 if sys.argv[2] == "hover" else 32.6), 4))
PY
)
	echo "$T0 $T1" > $R/$n.t0t1.txt
	python3 $B/g4_metrics.py $O/flight.ulg --t0 $T0 --t1 $T1 --json $R/$n.key1.json > $R/$n.key1.txt 2> $R/$n.key1.txt.err; echo "rc=$? $n.key1" >> $R/s340_rc.txt
	python3 $B/g4_metrics_key2.py $O/flight.ulg --t0 $T0 --t1 $T1 --json $R/$n.key2.json > $R/$n.key2.txt 2> $R/$n.key2.txt.err; echo "rc=$? $n.key2" >> $R/s340_rc.txt
	# chatter: INDI window = first nav_state 23 edge .. next leave-23 edge or last sample (as CHATTER_SCORES.md)
	python3 - $O/flight.ulg $R/$n.chatter_window.txt <<'PY'
import sys, numpy as np
from pyulog import ULog
u = ULog(sys.argv[1], ["vehicle_status"]); d = u.get_dataset("vehicle_status").data
t = (d["timestamp"].astype(np.int64) - u.start_timestamp) * 1e-6; nav = d["nav_state"]
i = np.flatnonzero(nav == 23)[0]; j = np.flatnonzero((np.arange(len(nav)) > i) & (nav != 23))
end = t[j[0]] if j.size else t[-1]
open(sys.argv[2], "w").write("%.3f,%.3f\n" % (t[i], end))
PY
	CW=$(cat $R/$n.chatter_window.txt)
	CR=$S/chatter_$n; mkdir -p $CR; ln -sfn "$REPO/$O/flight.ulg" $CR/flight.ulg; ln -sfn "$REPO/$O/run.json" $CR/run.json
	python3 $B/g4_chatter_skip_key1.py --indi-window $CW --entry-skip-s 3.0 $R/$n.chatter_key1.md $CR > $R/$n.chatter_key1.stdout 2> $R/$n.chatter_key1.err; echo "rc=$? $n.chatter_key1" >> $R/s340_rc.txt
	python3 $B/g4_chatter_skip_key2.py --indi-window $CW --entry-skip-s 3.0 $CR > $R/$n.chatter_key2.json 2> $R/$n.chatter_key2.err; echo "rc=$? $n.chatter_key2" >> $R/s340_rc.txt
done; done; done

python3 $R/s340_report.py
