#!/usr/bin/env bash
# Why: sequential re-fly of G2/G4 (47), G5 R1 (33), G5 R6 (39) and G3 (150) INDI flights on the binary sha256 in bin_sha.sh (D-P17-REFLY-ALL).
# STEP_RP (8) was flown on the same binary in S526 (build/p17_step/freeze). G3 starts whatever the outcome of the other rows (GATES S527).
# Each loop is resumable (rc-0 cells skipped). Log: results/p17_refly/chain_status.txt. Raw: build/p17_refly/{g2g4,g5,r6,g3}/.
set -u
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
D=indi_flight/results/p17_refly
S=$D/chain_status.txt
. "$D/bin_sha.sh"
export BIN_SHA8=$BIN_SHA
touch "$S"
# Mirror each per-flight line here so that one file shows progress
MIRROR=("$D/g2g4_status.txt" "$D/g5_status.txt" "$D/r6_status.txt" "$D/g3/status.txt")
touch "${MIRROR[@]}"
tail -q -n 0 -F "${MIRROR[@]}" >> "$S" 2>/dev/null &
trap 'kill %1 2>/dev/null' EXIT
for loop in g2g4_loop.sh g5_loop.sh r6_loop.sh g3/loop.sh; do
	echo "$(date -u +%FT%TZ) START $loop" >> "$S"
	bash "$D/$loop"
	rc=$?
	echo "$(date -u +%FT%TZ) END $loop rc=$rc" >> "$S"
done
echo "$(date -u +%FT%TZ) CHAIN DONE" >> "$S"
