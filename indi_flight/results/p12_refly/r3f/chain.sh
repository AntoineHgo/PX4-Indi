#!/usr/bin/env bash
# Why: sequential re-fly of G2/G4 (47), G5 R1 (33) and R6 (39) INDI flights on binary sha256 688d81b6 (DECISIONS D-R3P-PART3).
# Order is strict: g2g4_loop.sh, then g5_loop.sh, then r6_loop.sh. Each loop is resumable (rc-0 cells skipped).
# Log: results/p12_refly/r3f/chain_status.txt. Raw: build/r3f_688d/{g2g4,g5,r6}/.
set -u
R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
cd "$R" || exit 1
D=indi_flight/results/p12_refly/r3f
S=$D/chain_status.txt
touch "$S"
for row in g2g4 g5 r6; do
	echo "$(date -u +%FT%TZ) START ${row}_loop" >> "$S"
	bash "$D/${row}_loop.sh"
	rc=$?
	echo "$(date -u +%FT%TZ) END ${row}_loop rc=$rc" >> "$S"
done
echo "$(date -u +%FT%TZ) CHAIN DONE" >> "$S"
