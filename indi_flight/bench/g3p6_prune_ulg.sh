#!/usr/bin/env bash
# Why: free disk after a P6 G3 campaign (owner 2026-12-07). Run only once the G3 verdict for that campaign is final.
# Deletes OUT_DIR/run_III_TAG.ulg.zst of draws that PASS on both keys (key1 pass true, key2 pass true, not INVALID).
# Kept: any failed, INVALID or unscored draw, and every plain .ulg (not yet scored by bench/g3p6_post.sh).
# Usage: indi_flight/bench/g3p6_prune_ulg.sh OUT_DIR            dry run: lists what would be deleted / kept
#        indi_flight/bench/g3p6_prune_ulg.sh OUT_DIR --apply    deletes
set -uo pipefail
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
OUT=${1:?OUT_DIR}
APPLY=${2:-}
[ -z "$APPLY" ] || [ "$APPLY" = "--apply" ] || { echo "unknown option $APPLY" >&2; exit 2; }
del=0 keep=0 bytes=0
for z in "$OUT"/run_*.ulg.zst; do
	[ -e "$z" ] || continue
	name=$(basename "$z" .ulg.zst)
	verdict=$(python3 -c '
import json, sys
try:
    a, b = (json.load(open(f)) for f in sys.argv[1:3])
except Exception as e:
    print("keep unscored"); sys.exit()
print("delete" if a.get("pass") is True and b.get("pass") is True and not b.get("invalid") else
      "keep key1=%s key2=%s" % (a.get("pass"), "INVALID" if b.get("invalid") else b.get("pass")))' "$OUT/checks/$name.key1.json" "$OUT/checks/$name.key2.json")
	if [ "$verdict" = delete ]; then
		del=$((del + 1)) bytes=$((bytes + $(stat -c %s "$z")))
		if [ "$APPLY" = --apply ]; then rm -f "$z"; echo "deleted $name"; else echo "would delete $name"; fi
	else
		keep=$((keep + 1))
		echo "$verdict $name"
	fi
done
echo "summary: ${APPLY:-dry run}: delete $del ($((bytes / 1048576)) MB), keep $keep"
