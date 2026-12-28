#!/usr/bin/env bash
# S340: score G5.2, G5.3M, G5.3H, G5.5, G5.7, G5.8, G5.9K, G5.11, N1/N4, N2, N3, N5 on the frozen re-fly (build/p6_refly_frozen_s337/work).
#   indi_flight/results/p6_refly2/score_g5b.sh [group ...]   groups: g52 g53m g53h g55 g57 g58 g59k g511 n14 n2 n3 n5 (default all)
# Re-executes itself inside the px4-indi-sim Docker image. Existing scorers only. Flat per-cell outputs <cell>.<tag>.txt in this folder.
set -u
export PYTHONPATH=/tmp/f1_pydeps  # pyulog (user site), numpy, scipy
REPO=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
R=build/p17_refly/score/r6
if false; then  # S494 Docker re-exec not used on r3f (no docker); G5B_INNER path kept off
	cd "$REPO" || exit 1
	exec indi_flight/bench/run_wt_control.sh -n p12r6_score_g5b -t 3300 -e G5B_INNER=1 -- "cd $REPO && bash build/p12_r6/score_r6.sh $*"
fi
cd "$REPO" || exit 1
B=indi_flight/bench
W=build/p17_refly/r6/work
G=${*:-g57 g58 g59k g511 n14 n2 n3 n5}
RC=$R/g5b_rc.txt
run() { # run <outfile> <cmd...>
	local o=$1; shift
	"$@" > "$R/$o" 2> "$R/$o.err"; echo "rc=$? $o" >> $RC
	[ -s "$R/$o.err" ] || rm -f "$R/$o.err"
}
bigulg() { ls -S $W/$1/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1; }
has() { case " $G " in *" $1 "*) return 0;; esac; return 1; }

if has g52; then for s in 1 2 3; do n=g52_indi_s$s; O=$W/$n
	run $n.key1.txt /usr/bin/python3 $B/g52_check.py $O --steps $O/steps.json
	run $n.key2.txt /usr/bin/python3 $B/g51_g52_key2.py g52 $O --steps $O/steps.json
done; fi
if has g53m; then for s in 1 2 3; do n=g53m_indi_s$s; O=$W/$n
	run $n.key1.txt /usr/bin/python3 $B/g53_mission_check.py --waypoints waypoints.json --nav-state 23 $O
	run $n.key2.txt /usr/bin/python3 $B/g53_mission_key2.py --nav-state 23 $O
done; fi
if has g53h; then
	run g53h.key1.txt bash -c "cd $W && /usr/bin/python3 $REPO/$B/g53_hold_check.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3"
	run g53h.key2.txt bash -c "cd $W && /usr/bin/python3 $REPO/$B/g53_hold_key2.py --nav-state 23 g53h_s1 g53h_s2 g53h_s3"
	run g53h.validity.txt bash -c "cd $W && /usr/bin/python3 $REPO/indi_flight/results/p6_g5_3h_s299/validity.py g53h_s1 g53h_s2 g53h_s3"
fi
if has g55; then for sc in o1_lemniscate o2_circle_z o3_lemniscate_gust o4_lemniscate_payload o5_zsine_com_shift o6_zsine_mass o7_lemniscate_tau2 offb_vel_step; do for s in 1 2 3; do
	n=indi_${sc}_s$s
	run $n.g55.txt /usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py $W/$n --nav 23
done; done; fi
if has g57; then for s in 1 2 3; do n=g57_s$s; O=$W/$n
	run $n.key1.txt /usr/bin/python3 $B/g57_check.py $O
	run $n.key2.txt /usr/bin/python3 $B/g55_g57_key2.py g57 $O
done; fi
if has g58; then for n in rc1 rc2 rc3 linkq1 linkq2 linkq3; do O=$W/$n
	v=rc; case $n in linkq*) v=link;; esac
	run $n.key1.txt /usr/bin/python3 indi_flight/results/p6_g5_8_s303/score_g58.py $O
	run $n.key2.txt /usr/bin/python3 indi_flight/results/p6_g5_8_s303/score_g58_key2.py $O --variant $v --json $R/$n.key2.json
done; fi
if has g59k; then for s in 1 2 3; do n=g59k_s$s; O=$W/$n
	run $n.score.txt /usr/bin/python3 indi_flight/results/p6_g5_9_s301/score.py $O
	run $n.check_k.txt /usr/bin/python3 indi_flight/results/p6_g5_9k_s303/check_k.py $O
	run $n.key2.txt /usr/bin/python3 $B/g5_rows_key2.py $O
done; fi
if has g511; then for s in 1 2 3; do n=g511_indi$s; O=$W/$n
	run $n.key1.txt /usr/bin/python3 $B/g511_check.py $O
	run $n.key2.txt /usr/bin/python3 indi_flight/results/g511_fix_s161/key2_g511.py $O
done; fi
if has n14; then for n in n1n4_hover_seed1 n1n4_hover_seed2 n1n4_hover_seed3 n1n4_move1 n1n4_move2 n1n4_move3 n1n4_fs1 n1n4_fs2 n1n4_fs3; do U=$(bigulg $n)
	run $n.edges.txt /usr/bin/python3 $B/n1n4_edges.py --out $R/$n.edges.json $U
	run $n.hole.txt /usr/bin/python3 $B/hole_report.py --out $R/$n.hole.json $U
done; fi
if has n2; then for c in F L G; do for s in 1 2 3; do n=n2_${c}_s$s
	run $n.txt /usr/bin/python3 $B/n2_refused_check.py $(bigulg $n) --t-req $(cat $W/$n/t_req.txt)
done; done; fi
if has n3; then for c in A B; do for s in 1 2 3; do n=n3_${c}_s$s
	run $n.txt /usr/bin/python3 $B/n3_stale_hold.py $(bigulg $n) --out-json $R/$n.json --out-md $R/$n.md
done; done; fi
if has n5; then for s in 1 2 3; do n=n5_en1_s$s; O=$W/$n
	run $n.smoke.txt /usr/bin/python3 $B/auto_smoke_check.py $O --json $R/$n.smoke.json
	run $n.never.txt /usr/bin/python3 indi_flight/results/p6_g5_n5_s301/check_never_entered.py $O
done; fi
echo done >> $RC
