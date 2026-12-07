#!/usr/bin/env bash
# Why: post-flight step of the P6 G3 loops (owner 2026-12-07): per draw, (1) prune the runner scratch, (2) score both G3 keys,
# (3) zstd-compress the ULG once both scores exist. Deletion is NOT done here: bench/g3p6_prune_ulg.sh, after the G3 verdict.
# Usage: indi_flight/bench/g3p6_post.sh OUT_DIR INDEX [INDEX ...]   (from the repo root; e.g. build/g3p6/b150 69 70)
# Outputs (outside git): OUT_DIR/checks/run_III_TAG.key1.{json,txt}, .key2.{json,txt}; OUT_DIR/run_III_TAG.ulg.zst.
# Scorer flags come from the run json: --wind if "disturbance" is set, --sag if "thrust_sag" is set (as PID_REF.md "on" draws).
# Existing score JSONs are kept (not re-scored). A scorer that writes no JSON leaves the plain .ulg in place.
# Reading a compressed log later: zstd -d -k run_III_TAG.ulg.zst (or zstdcat ... > /tmp/x.ulg).
set -uo pipefail
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
export PYTHONPATH=${PYTHONPATH:-/tmp/indi_pr_pydeps}
OUT=${1:?OUT_DIR}; shift
K2STAGE=$(mktemp -d)
trap 'rm -rf "$K2STAGE"' EXIT
mkdir -p "$OUT/checks"

valid_json() { python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$1" 2>/dev/null; }

for i in "$@"; do
	for w in "$OUT"/_work_run_$(printf %03d "$i")_*; do
		[ -d "$w" ] || continue
		name=${w##*/_work_}
		ulg=$OUT/$name.ulg rj=$OUT/$name.json
		# (1) drop _work_*/rootfs (~194 MB): its .ulg duplicates $ulg; kept unless the copy is byte-identical
		if [ -d "$w/rootfs" ]; then
			src=$(find "$w/rootfs" -name '*.ulg' -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2-)
			if [ -n "$src" ] && [ -s "$ulg" ] && cmp -s "$src" "$ulg"; then
				rm -rf "$w/rootfs"
			else
				echo "g3p6_post $name: kept $w/rootfs (no identical $ulg)"
			fi
		fi
		if [ ! -s "$ulg" ] || ! valid_json "$rj"; then
			echo "g3p6_post $name: no ulg or run json, not scored"
			continue
		fi
		flags=$(python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); print(" ".join(f for f, k in (("--wind", "disturbance"), ("--sag", "thrust_sag")) if j.get(k)))' "$rj")
		k1=$OUT/checks/$name.key1 k2=$OUT/checks/$name.key2
		# (2) key 1 (g3_checks.py; rc 1 = aggregate fail, not an error) and key 2 (g3_checks_key2.py, run dir = flight.ulg + run.json)
		if ! valid_json "$k1.json"; then
			rm -f "$k1.json"
			# shellcheck disable=SC2086
			python3 indi_flight/bench/g3_checks.py "$ulg" --run-json "$rj" $flags --json "$k1.json" >"$k1.txt" 2>&1
		fi
		if ! valid_json "$k2.json"; then
			rm -f "$k2.json"
			mkdir -p "$K2STAGE/$name"
			ln -sf "$PWD/$ulg" "$K2STAGE/$name/flight.ulg"
			ln -sf "$PWD/$rj" "$K2STAGE/$name/run.json"
			# shellcheck disable=SC2086
			python3 indi_flight/bench/g3_checks_key2.py $flags --out "$K2STAGE/out" "$K2STAGE/$name" >"$k2.txt" 2>&1 &&
				mv "$K2STAGE/out/$name.json" "$k2.json"
		fi
		# (3) compress only when both scores exist; test the archive before removing the plain log
		if valid_json "$k1.json" && valid_json "$k2.json"; then
			if zstd -q -f -10 "$ulg" -o "$ulg.zst" && zstd -q -t "$ulg.zst"; then
				rm -f "$ulg"
			else
				rm -f "$ulg.zst"
				echo "g3p6_post $name: zstd failed, plain ulg kept"
			fi
			python3 -c 'import json,sys; a,b=(json.load(open(f)) for f in sys.argv[1:3]); print("g3p6_post", sys.argv[3], "flags[%s]" % sys.argv[4], "key1", a.get("pass"), "key2", "INVALID" if b.get("invalid") else b.get("pass"))' \
				"$k1.json" "$k2.json" "$name" "$flags"
		else
			echo "g3p6_post $name: scorer output missing (see $k1.txt / $k2.txt), plain ulg kept"
		fi
	done
done
