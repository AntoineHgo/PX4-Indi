#!/usr/bin/env bash
# S494 G5 scoring recipe (p6_refly2/score_g5b.sh, g52/g53m/g53h/g55 + prestep) with only the raw root changed.
# Run from anywhere: bash indi_flight/results/p12_refly/r3f/score_scripts/score_g5_r3f.sh
# Changes vs S494 (build/p12_g5): W -> build/p17_refly/g5, outputs -> build/p17_refly/score/g5, Docker wrapper not used.
set -u
export PYTHONPATH=/tmp/f1_pydeps  # pyulog (user site), numpy, scipy
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
R=build/p17_refly/score/g5
B=indi_flight/bench
W=build/p17_refly/g5
cd "$REPO" || exit 1
mkdir -p "$R"
RC=$R/g5_rc.txt
: > "$RC"
run() { # run <outfile> <cmd...>
	local o=$1; shift
	"$@" > "$R/$o" 2> "$R/$o.err"; echo "rc=$? $o" >> $RC
	[ -s "$R/$o.err" ] || rm -f "$R/$o.err"
}
for s in 1 2 3; do n=g52_indi_s$s; O=$W/indi_g52_s$s
	run $n.key1.txt /usr/bin/python3 $B/g52_check.py $O --steps $O/steps.json
	run $n.key2.txt /usr/bin/python3 $B/g51_g52_key2.py g52 $O --steps $O/steps.json
done
run g52_prestep_hover.txt /usr/bin/python3 indi_flight/results/p85_g5_indi/prestep_hover.py $W/indi_g52_s1 $W/indi_g52_s2 $W/indi_g52_s3
for s in 1 2 3; do n=g53m_indi_s$s; O=$W/indi_g53m_s$s
	run $n.key1.txt /usr/bin/python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $O
	run $n.key2.txt /usr/bin/python3 $B/g53_mission_key2.py --nav-state 23 $O
done
run g53h.key1.txt bash -c "cd $W && /usr/bin/python3 $REPO/$B/g53_hold_check.py --nav-state 23 indi_g53h_s1 indi_g53h_s2 indi_g53h_s3"
run g53h.key2.txt bash -c "cd $W && /usr/bin/python3 $REPO/$B/g53_hold_key2.py --nav-state 23 indi_g53h_s1 indi_g53h_s2 indi_g53h_s3"
run g53h.validity.txt bash -c "cd $W && /usr/bin/python3 $REPO/indi_flight/results/p6_g5_3h_s299/validity.py indi_g53h_s1 indi_g53h_s2 indi_g53h_s3"
for sc in o2_circle_z o3_lemniscate_gust o4_lemniscate_payload o5_zsine_com_shift o6_zsine_mass o7_lemniscate_tau2; do for s in 1 2 3; do
	n=indi_g55_${sc}_s$s
	run $n.g55.txt /usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/$n --nav 23
done; done
for n in lem6_indi_s1 lem6_indi_s2 lem6_indi_s3 vstep_indi_s1 vstep_indi_s2 vstep_indi_s3; do
	run $n.g55.txt /usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/$n --nav 23
done
echo done >> $RC
