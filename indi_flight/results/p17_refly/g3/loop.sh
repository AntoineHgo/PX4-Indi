#!/usr/bin/env bash
# Why: G3 B150 INDI re-fly on the ac424d5c20 freeze (binary sha256 47b8d27a...), D-FREEZE-ac424d5c20: 150 draws, master seed 20261207, INDI only (PID reference reused).
# Copy of results/p12_refly/g3_q67/loop.sh, path/sha changes only. Samples reused: build/g3p6/b150_samples (draws 0-149). Raw: build/p17_refly/g3/.
# Usage: loop.sh ["i j k"]  (default 0..149). Resume: rc-0 draws in status.txt are skipped. DONE written only for the default full set.
# Env: TMO_CAP caps the docker timeout (pre-test).
set -uo pipefail
export PYTHONPATH=/tmp/p12_pydeps   # dir holding a symlink to /tmp/p96_extra/pyulog: the scorers need pyulog (venv python3 has scipy/numpy, no pyulog; /usr/bin/python3 has no scipy)
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
R=$PWD
BIN=/tmp/indi_pr_control/build/px4_sitl_indi
STATUS=indi_flight/results/p17_refly/g3/status.txt
OUT=build/p17_refly/g3
TMO_CAP=${TMO_CAP:-600}
[ "$(sha256sum "$BIN/bin/px4" | cut -c1-8)" = "${BIN_SHA8:?set BIN_SHA8}" ] || { echo "REFUSE: binary sha mismatch" >&2; exit 2; }
mkdir -p "$OUT" && touch "$STATUS"
LIST=${1:-$(seq -s ' ' 0 149)}
for i in $LIST; do
	grep -qE "^b150_$i 0 " "$STATUS" && { echo "skip $i"; continue; }
	timeout -k 20 $((TMO_CAP + 300)) indi_flight/results/p17_refly/g3/run_wt.sh -n "p17g3_$i" -t "$TMO_CAP" \
		-e PX4_INDI_BUILD=$BIN -- \
		python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/b150_samples --index "$i" --out-dir $OUT --speed 1
	rc=$?
	for c in $(docker ps --filter "name=p17g3_" --format '{{.Names}}'); do docker stop "$c" >/dev/null 2>&1; done
	# post-flight: prune scratch, score both G3 keys, compress the ULG (as p98)
	indi_flight/bench/g3p6_post.sh $OUT "$i"
	u=$(ls "$OUT"/run_$(printf %03d "$i")_*.ulg "$OUT"/run_$(printf %03d "$i")_*.ulg.zst 2>/dev/null | head -1)
	[ "$rc" = 0 ] && [ -z "$u" ] && rc=3
	echo "b150_$i $rc ${u:+$R/}$u $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$STATUS"
	echo "b150_$i rc=$rc"
done
[ -z "${1:-}" ] && echo DONE >> "$STATUS"
echo "loop end"
