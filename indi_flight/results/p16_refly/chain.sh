#!/usr/bin/env bash
# Why: sequential re-fly of G2/G4 (47), STEP_RP (8), G5 R1 (33) and R6 (39) INDI flights on the binary sha256 in bin_sha.sh (DECISIONS D-R3P-PART3).
# Order is strict: g2g4_loop.sh, step_loop.sh, then g5_loop.sh, then r6_loop.sh. Each loop is resumable (rc-0 cells skipped).
# Log: results/p16_refly/chain_status.txt. Raw: build/p16_refly/{g2g4,step,g5,r6}/.
set -u
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
D=indi_flight/results/p16_refly
S=$D/chain_status.txt
touch "$S"
# Mirror each per-flight line here so that one file shows progress
MIRROR=()
for row in g2g4 step g5 r6; do touch "$D/${row}_status.txt"; MIRROR+=("$D/${row}_status.txt"); done
tail -q -n 0 -F "${MIRROR[@]}" >> "$S" 2>/dev/null &
trap 'kill %1 2>/dev/null' EXIT
for row in g2g4 step g5 r6; do
	echo "$(date -u +%FT%TZ) START ${row}_loop" >> "$S"
	bash "$D/${row}_loop.sh"
	rc=$?
	echo "$(date -u +%FT%TZ) END ${row}_loop rc=$rc" >> "$S"
done
echo "$(date -u +%FT%TZ) CHAIN DONE" >> "$S"
