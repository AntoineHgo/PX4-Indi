#!/usr/bin/env bash
# S337: ONE re-fly of every P6 INDI row on the frozen binary (pr/indi-control 56a25bc633, K_R=K_P 8.5, ACT_TC 0.033, W_MAX 2700).
# Modelled on results/p6_q50_refly_s334/chain.sh. Serial, wall-clock timeout per flight, resumable (rc=0 ok=yes lines in status.txt are skipped).
# usage: chain.sh [REGEX]   only runs whose name matches REGEX (the defaults gate always applies); no arg = all.
#        DRY=1 chain.sh     list the runs, timeouts and estimated wall time; no docker, no files written.
# Start detached (repo root):
#   mkdir -p build/p6_refly_frozen_s337 && setsid nohup indi_flight/results/p6_refly_frozen_s337/chain.sh > build/p6_refly_frozen_s337/chain.log 2>&1 < /dev/null &
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
RES=indi_flight/results/p6_refly2
B=build/p6_refly2
W=$R/$B/work
ST=$R/$RES/status.txt
FILTER=${1:-.}
DRY=${DRY:-0}
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
SHA_PREFIX=0986b4b7
RUNNER=$R/indi_flight/bench/run_wt_control.sh
D=indi_flight/results
SHAPED_SRC=$D/p6_k_resp_s336/drive_shaped.py   # writes to build/p6_k_resp_s336/work/NAME; a patched copy is generated below, repo file untouched
SHAPED=$B/drive_shaped.py

# (1) binary check: refuse unless the sha256 prefix matches
got=$(sha256sum "$BIN/bin/px4" 2>/dev/null | cut -c1-8)
[ "$got" = "$SHA_PREFIX" ] || { echo "REFUSE: $BIN/bin/px4 sha256 prefix '$got' != $SHA_PREFIX"; exit 2; }
echo "binary ok: $got  HEAD $(git -C /tmp/indi_pr_control rev-parse --short=10 HEAD 2>/dev/null)"

N=0; EST=0; SEEN=" "
if [ "$DRY" != 1 ]; then
	mkdir -p "$W" "$R/$B/stale"; touch "$ST"
	sed "s#build/p6_k_resp_s336/work/#$B/work/#" "$R/$SHAPED_SRC" > "$R/$SHAPED"
	# G5.7 params file without the old K/ACT_TC overrides (S153 set: K 20, ACT_TC 0.033 would hide the shipped K 8.5) and without the S327 MC_INDI_POS_TB 1.0 (shipped 0.3, S340); generated copy, repo file untouched
	grep -vE '^MC_INDI_(K_R|K_P|K_Y|ACT_TC|POS_TB) ' "$R/$D/p6_g5_7_s327/params.params" > "$R/$B/g57_params.params"
	docker ps -q --filter name=px4-indi- | xargs -r docker stop >/dev/null 2>&1
fi

# fly ROW NAME SEED TMO EST_S DRIVER ARGS...
# placeholders in ARGS: @W@ = run dir relative to the driver's folder (drivers write next to themselves), @WA@ = run dir absolute.
fly() {
	local row=$1 name=$2 seed=$3 tmo=$4 est=$5 drv=$6; shift 6
	[[ $name =~ $FILTER ]] || return 0
	[[ $SEEN == *" $name "* ]] && return 0; SEEN+="$name "
	N=$((N + 1)); EST=$((EST + est))
	if [ "$DRY" = 1 ]; then printf '%3d %-12s %-40s seed=%s tmo=%ss est=%ss  %s %s\n' "$N" "$row" "$name" "$seed" "$tmo" "$est" "$drv" "$*"; return 0; fi
	local done_line; done_line=$(grep -m1 "^$row $name seed=.* rc=0 ok=yes " "$ST")
	[ -n "$done_line" ] && { echo "skip $name"; LAST_ULG="$R/${done_line##*ulg=}"; LAST_OK=yes; return 0; }
	local rel; rel=$(realpath -m --relative-to="$(dirname "$R/$drv")" "$W/$name")
	local args=("${@//@W@/$rel}"); args=("${args[@]//@WA@/$W/$name}")
	docker ps -q --filter name="px4-indi-s337_" | xargs -r docker stop >/dev/null 2>&1
	[ -e "$W/$name" ] && mv "$W/$name" "$R/$B/stale/$name.$(date +%s)"
	echo "$(date +%T) fly $name"
	timeout -k 20 $((tmo + 90)) "$RUNNER" -n "s337_$name" -t "$tmo" -e PX4_INDI_BUILD=$BIN -- \
		python3 "$drv" "${args[@]}" > "$R/$B/run_$name.out" 2>&1
	local rc=$?
	local ulg="" c
	for c in "$W/$name/z.ulg" "$W/$name/flight.ulg"; do [ -s "$c" ] && { ulg=$c; break; }; done
	[ -z "$ulg" ] && ulg=$(ls -S "$W/$name"/rootfs/fs/log/*/*.ulg 2>/dev/null | head -1)
	local flat=""
	[ -n "$ulg" ] && { flat=$B/$name.ulg; ln -sfn "$ulg" "$R/$flat"; }
	local ok=no; [ $rc -eq 0 ] && [ -n "$ulg" ] && ok=yes
	echo "$row $name seed=$seed rc=$rc ok=$ok ulg=$flat" >> "$ST"
	echo "$(date +%T) $name rc=$rc ok=$ok"
	LAST_ULG=$ulg; LAST_OK=$ok
}

# (2) defaults gate: flown MC_INDI_* initial params of the first log vs shipped (airframe/yaml), only MC_INDI_EN may differ.
g7_gate() {
	[ "$DRY" = 1 ] && { echo "     (gate) g7_defaults_diff.py --flown-ulg <first log> --allow MC_INDI_EN --flown-only, chain stops on mismatch"; return 0; }
	[ -f "$R/$B/g7_gate.ok" ] && return 0
	[ "$LAST_OK" = yes ] || { echo "STOP: first flight failed, no log for the defaults gate"; exit 3; }
	"$RUNNER" -n s337_g7 -t 600 -- "cd $R && python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg $LAST_ULG --allow MC_INDI_EN --flown-only" > "$R/$B/g7_first.txt" 2>&1
	local rc=$?
	if [ $rc -ne 0 ]; then echo "STOP: defaults gate rc=$rc (mismatch or tool error), see $B/g7_first.txt"; echo "G7-GATE rc=$rc STOP" >> "$ST"; exit 4; fi
	echo "G7-GATE rc=0 $LAST_ULG" >> "$ST"; touch "$R/$B/g7_gate.ok"; echo "defaults gate passed"
}

LAST_ULG=""; LAST_OK=no
# --- first run = gate run (cheapest flight, G2.RATE roll 800 Hz seed 1) ---
RATE_DRV=$D/p6_g2_rate_s329/drive.py          # args: speed OUT seed AXIS TP AMP RATE (as p6_g2_rate_s330/batch.sh)
fly G2.RATE g2rate_roll_800hz_amp0.003_s1 1 150 50 $RATE_DRV 4 @WA@ 1 roll 10 0.003 800
if [[ g2rate_roll_800hz_amp0.003_s1 =~ $FILTER ]] || [ -f "$R/$B/g7_gate.ok" ] || [ "$DRY" = 1 ]; then g7_gate; else
	# filtered run that excludes the gate flight: still require a passed gate
	[ -f "$R/$B/g7_gate.ok" ] || { echo "STOP: no g7_gate.ok; run the gate flight first (chain.sh g2rate_roll_800hz_amp0.003_s1)"; exit 5; }; fi

# G2.RATE roll/pitch (amp 0.003 as S330): 800/400 Hz seeds 1-2, 267 Hz seed 1; yaw at 2x amp 0.006 (see README)
for ax in roll pitch; do for rate in 800 400; do for s in 1 2; do
	fly G2.RATE g2rate_${ax}_${rate}hz_amp0.003_s$s $s 150 50 $RATE_DRV 4 @WA@ $s $ax 10 0.003 $rate; done; done
	fly G2.RATE g2rate_${ax}_267hz_amp0.003_s1 1 150 50 $RATE_DRV 4 @WA@ 1 $ax 10 0.003 267; done
for rate in 800 400; do for s in 1 2; do
	fly G2.RATE.YAW g2rate_yaw_${rate}hz_amp0.006_s$s $s 150 50 $RATE_DRV 4 @WA@ $s yaw 10 0.006 $rate; done; done
fly G2.RATE.YAW g2rate_yaw_267hz_amp0.006_s1 1 150 50 $RATE_DRV 4 @WA@ 1 yaw 10 0.006 267

# G2.ACCEL z: 3 seeds amp 1.0 as S318, plus seed 1 amp 2.0 (the 4th cell of the S335 rescore)
for s in 1 2 3; do fly G2.ACCEL g2accel_z_amp1.0_s$s $s 200 60 $D/p6_g2_accel_z_s318/drive.py 4 @W@ $s z 10 1.0; done
fly G2.ACCEL g2accel_z_amp2.0_s1 1 200 60 $D/p6_g2_accel_z_s318/drive.py 4 @W@ 1 z 10 2.0

# G4.PROFILES: 3 noise profiles x hover/cruise x 3 seeds
for s in 1 2 3; do for p in quiet typical harsh; do for k in hover cruise; do
	fly G4 g4_${k}_${p}_s$s $s 420 150 $D/p6_g4_pretest_s319/drive.py $k $p $s @W@; done; done; done

# G5.2 / G5.3M (shaped-setpoint driver, patched copy in build/), G5.3H
for t in g52 g53m; do for s in 1 2 3; do fly G5.2-G5.3M ${t}_indi_s$s $s 700 50 $SHAPED 4 ${t}_indi_s$s $s $t indi; done; done
for s in 1 2 3; do fly G5.3H g53h_s$s $s 600 115 $D/p6_g5_3h_s299/drive.py 1 @W@ $s; done
# G5.5 o1-o7 + offb_vel_step
for s in 1 2 3; do for sc in o1_lemniscate o2_circle_z o3_lemniscate_gust o4_lemniscate_payload o5_zsine_com_shift o6_zsine_mass o7_lemniscate_tau2 offb_vel_step; do
	fly G5.5 indi_${sc}_s$s $s 420 125 $D/p6_g5_5_s311/drive.py $sc @W@ $s indi; done; done
# G5.7 mode-switch 10 edges (seeds 1-3; pretest_s0 not repeated)
for s in 1 2 3; do fly G5.7 g57_s$s $s 900 240 indi_flight/bench/run_scenario.py --scenario mode_switch10_indi --stick-mode posctl --controller pid_default \
	--model quad5in --seed $s --speed 4 --sim v2 --params $B/g57_params.params --gps-dly 110 --gnss-delay 110 --out @WA@; done
# G5.8 rc and link, G5.9K, G5.11
for s in 1 2 3; do fly G5.8 rc$s $s 600 120 $D/p6_g5_8_s303/drive.py 4 @W@ $s rc; done
for s in 1 2 3; do fly G5.8 linkq$s $s 600 120 $D/p6_g5_8_s303/drive.py 4 @W@ $s link; done
for s in 1 2 3; do fly G5.9 g59k_s$s $s 600 120 $D/p6_g5_9_s301/drive.py 4 @W@ $s; done
for s in 1 2 3; do fly G5.11 g511_indi$s $s 600 120 $D/p6_g5_11_s308/drive.py 4 @W@ $s; done
# N1/N4, N2, N3, N5
for s in 1 2 3; do fly N1N4 n1n4_hover_seed$s $s 700 120 $D/p6_g5_n1n4_hover_s295/drive.py 4 @W@ $s; done
for c in move fs; do for s in 1 2 3; do fly N1N4 n1n4_${c}$s $s 700 120 $D/p6_g5_n1n4_move_fs_s295/drive.py 4 @W@ $s $c; done; done
for c in F L G; do for s in 1 2 3; do fly N2 n2_${c}_s$s $s 300 60 $D/p6_g5_n2_s297/drive.py 4 @W@ $s $c; done; done
for c in A B; do for s in 1 2 3; do fly N3 n3_${c}_s$s $s 700 120 $D/p6_g5_n3_s297/drive.py 4 @W@ $s $c; done; done
for s in 1 2 3; do fly N5 n5_en1_s$s $s 600 120 $D/p6_g5_n5_s301/drive.py 4 @W@ $s 1; done

if [ "$DRY" = 1 ]; then echo "runs: $N   estimated wall: $((EST / 60)) min incl. ~10 s/run startup: $(( (EST + 10 * N) / 60 )) min"; exit 0; fi
# final evidence set: defaults check on every flown log in one container
"$RUNNER" -n s337_g7all -t 3600 -- "cd $R && for u in $B/*.ulg; do python3 -I indi_flight/bench/g7_defaults_diff.py --flown-ulg \$u --allow MC_INDI_EN --flown-only >/dev/null 2>&1 && echo \"OK \$u\" || echo \"MISMATCH \$u\"; done" > "$R/$B/g7_all.txt" 2>&1
echo "$(date +%T) chain finished; g7_all mismatches: $(grep -c MISMATCH "$R/$B/g7_all.txt")" | tee -a "$ST"
