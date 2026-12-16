#!/usr/bin/env bash
# Why: S493 chain: STEP_RP R5 (8), G5 R1 (33), G5B R6 (39), G3 B150 INDI (150) on freeze 95a59131 (binary sha 733fdd59...). Strictly sequential, one flight at a time.
# Launch: cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi && setsid nohup bash indi_flight/results/p12_refly/chain_s493.sh > build/p12_chain.log 2>&1 < /dev/null &
# Status: indi_flight/results/p12_refly/chain_status.txt (set start/end lines; per-flight lines in <set>/status.txt). Rerun resumes (rc-0 cells skipped).
set -uo pipefail
export PYTHONPATH=/tmp/p12_pydeps   # pyulog symlink dir for the G3 scorers (see g3/loop.sh); create: mkdir -p /tmp/p12_pydeps && ln -sfn /tmp/p96_extra/pyulog /tmp/p12_pydeps/pyulog
[ -e /tmp/p12_pydeps/pyulog/__init__.py ] || { echo "REFUSE: pyulog dir missing" >&2; exit 2; }
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
P=indi_flight/results/p12_refly
CS=$P/chain_status.txt
BIN=/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4
[ "$(sha256sum "$BIN" | cut -c1-8)" = 733fdd59 ] || { echo "REFUSE sha" >&2; exit 2; }
mkdir -p build/p12_step build/p12_g5 build/p12_r6 build/p12_b150
u() { date -u +%Y-%m-%dT%H:%M:%SZ; }
echo "chain start pid=$$ $(u)" >> $CS
for set in step_rp g5 r6 g3; do
	for c in $(docker ps -q --filter name=px4-indi-p12); do docker stop "$c" >/dev/null 2>&1; done
	echo "$set start $(u) status=$P/$set/status.txt" >> $CS
	bash $P/$set/loop.sh > build/p12_chain_$set.log 2>&1
	rc=$?
	n=$(grep -cE ' (rc=)?0( |$)' $P/$set/status.txt 2>/dev/null)
	echo "$set end rc=$rc ok_lines=$n done=$(grep -c '^DONE\| DONE ' $P/$set/status.txt) $(u)" >> $CS
done
echo "chain end $(u)" >> $CS
echo "CHAIN DONE" >> $CS
