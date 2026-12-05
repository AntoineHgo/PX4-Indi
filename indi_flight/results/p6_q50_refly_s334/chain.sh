#!/usr/bin/env bash
# S334 Q50 A: re-fly the INDI flights of the P6 rows on the fixed hover-thrust binary (MC_INDI_THR_HOV 0.137).
# usage: chain.sh [REGEX]   run only jobs whose name matches REGEX (pre-test); no arg = all.
# Resumable: a job with "rc=0" in status.txt is skipped. Serial, one flight at a time, wall-clock timeout per flight.
# Start detached:  setsid nohup indi_flight/results/p6_q50_refly_s334/chain.sh > build/p6_q50_refly_s334/chain.log 2>&1 &
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
RES=indi_flight/results/p6_q50_refly_s334
B=build/p6_q50_refly_s334
W=$R/$B/work
ST=$R/$RES/status.txt
FILTER=${1:-.}
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
mkdir -p "$W" "$R/$B/stale"; touch "$ST"
docker ps -q --filter name=px4-indi- | xargs -r docker stop >/dev/null 2>&1

# fly ROW NAME SEED TMO DRIVER ARGS...   ("@W@" in ARGS = work dir relative to the driver's folder; drivers write next to themselves)
fly() {
	local row=$1 name=$2 seed=$3 tmo=$4 drv=$5; shift 5
	[[ $name =~ $FILTER ]] || return 0
	grep -q "^$row $name .* rc=0 " "$ST" && { echo "skip $name"; return 0; }
	local rel; rel=$(realpath -m --relative-to="$(dirname "$R/$drv")" "$W/$name")
	local args=("${@//@W@/$rel}")
	docker ps -q --filter name="px4-indi-q50_" | xargs -r docker stop >/dev/null 2>&1
	[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
	echo "$(date +%T) fly $name"
	timeout -k 20 $((tmo + 90)) "$R/indi_flight/bench/run_wt_control.sh" -n "q50_$name" -t "$tmo" -e PX4_INDI_BUILD=$BIN -- \
		python3 "$drv" "${args[@]}" > "$R/$B/run_$name.out" 2>&1
	local rc=$?
	local ulg; ulg=$(ls -S "$W/$name"/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	local flat=""
	[ -n "$ulg" ] && { flat=$B/$name.ulg; ln -sfn "$ulg" "$R/$flat"; }
	local ok=no; tail -2 "$R/$B/run_$name.out" | grep -q " OK" && ok=yes
	local hov=na
	[ -n "$ulg" ] && hov=$("$R/indi_flight/bench/run_wt_control.sh" -n "q50_par_$name" -t 120 -- python3 -I -c "
from pyulog import ULog; import sys
u=ULog(sys.argv[1],message_name_filter_list=['vehicle_status'])
p=dict(u.initial_parameters)
for t,n,v in u.changed_parameters:
    p[n]=v
print(round(p.get('MC_INDI_THR_HOV',-1),4))" "$ulg" 2>/dev/null | tail -1)
	echo "$row $name seed=$seed rc=$rc ok=$ok thr_hov=$hov ulg=$flat" >> "$ST"
	echo "$(date +%T) $name rc=$rc ok=$ok thr_hov=$hov"
}

D=indi_flight/results
# G5.2 / G5.3M (driver copy writes into build/p6_q50_refly_s334/work, see README)
for t in g52 g53m; do for s in 1 2 3; do fly G5.2-G5.3M ${t}_indi_s$s $s 700 $RES/drive_shaped.py 4 ${t}_indi_s$s $s $t indi; done; done
# G5.3H
for s in 1 2 3; do fly G5.3H g53h_s$s $s 600 $D/p6_g5_3h_s299/drive.py 1 @W@ $s; done
# G5.5 o1-o7 + offb_vel_step (INDI)
for s in 1 2 3; do for sc in o1_lemniscate o2_circle_z o3_lemniscate_gust o4_lemniscate_payload o5_zsine_com_shift o6_zsine_mass o7_lemniscate_tau2 offb_vel_step; do
	fly G5.5 indi_${sc}_s$s $s 420 $D/p6_g5_5_s311/drive.py $sc @W@ $s indi; done; done
# G5.8 rc and link
for s in 1 2 3; do fly G5.8 rc$s $s 600 $D/p6_g5_8_s303/drive.py 4 @W@ $s rc; done
for s in 1 2 3; do fly G5.8 linkq$s $s 600 $D/p6_g5_8_s303/drive.py 4 @W@ $s link; done
# G5.9K / G5.9R
for s in 1 2 3; do fly G5.9 g59k_s$s $s 600 $D/p6_g5_9_s301/drive.py 4 @W@ $s; done
# G5.11 (yaw half scored; xy half later)
for s in 1 2 3; do fly G5.11 g511_indi$s $s 600 $D/p6_g5_11_s308/drive.py 4 @W@ $s; done
# N1 / N4 hover, moving entry, failsafe exit
for s in 1 2 3; do fly N1N4 n1n4_hover_seed$s $s 700 $D/p6_g5_n1n4_hover_s295/drive.py 4 @W@ $s; done
for c in move fs; do for s in 1 2 3; do fly N1N4 n1n4_${c}$s $s 700 $D/p6_g5_n1n4_move_fs_s295/drive.py 4 @W@ $s $c; done; done
# N3 (cases A and B)
for c in A B; do for s in 1 2 3; do fly N3 n3_${c}_s$s $s 700 $D/p6_g5_n3_s297/drive.py 4 @W@ $s $c; done; done
# N5 (INDI module enabled, EN=1; EN=0 is stock-only and not re-flown)
for s in 1 2 3; do fly N5 n5_en1_s$s $s 600 $D/p6_g5_n5_s301/drive.py 4 @W@ $s 1; done
echo "$(date +%T) chain finished" >> "$ST"
